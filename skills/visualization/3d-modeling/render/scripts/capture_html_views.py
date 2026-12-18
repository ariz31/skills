#!/usr/bin/env python3
"""Capture explicit cameras from a trusted local Three.js viewer with Chromium."""
import argparse
import base64
from contextlib import contextmanager
import functools
import hashlib
import http.server
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
import threading
import time
from urllib.parse import quote, unquote, urlsplit
from urllib.request import ProxyHandler, build_opener
import zlib


HUD_CSS = "[data-render-hud], #hud, .render-hud { visibility: hidden !important; }"
MAX_PIXELS = 4096 * 4096
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
BIM_QA_VIEWS = ("exterior_hero", "roof_tank", "mepf_risers_brackets",
                "structural_rebar_xray", "rear_lintels_openings")
BIM_METRICS = ("draw_calls", "triangles", "visible_meshes")


class CaptureError(Exception):
    """A capture requirement was not met."""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require_bim_metrics(metrics, cap, *, empty=False):
    """Check actual per-frame counts, never treat booleans as integers."""
    if (not isinstance(metrics, dict) or
            any(type(metrics.get(key)) is not int or not 0 <= metrics[key] <= 2**53-1
                for key in BIM_METRICS)):
        raise CaptureError("Missing or malformed BIM runtime metrics")
    if metrics["draw_calls"] > cap:
        raise CaptureError("BIM runtime draw-call limit exceeded")
    if empty:
        if metrics["visible_meshes"] != 0:
            raise CaptureError("BIM visibility leaked after none")
    elif any(metrics[key] == 0 for key in BIM_METRICS):
        raise CaptureError("No visible rendered BIM geometry")
    return {key: metrics[key] for key in BIM_METRICS}


def verify_bim_report(path, html_sha256):
    """Accept only matching, fully passing BIM v1 runtime evidence."""
    raw = path.read_bytes()
    report = json.loads(raw)
    if (not isinstance(report, dict) or type(report.get("schema_version")) is not int or
            report["schema_version"] != 1 or report.get("status") != "PASS"):
        raise CaptureError("BIM runtime evidence must be a schema v1 PASS report")
    if report.get("html_sha256") != html_sha256:
        raise CaptureError("BIM runtime evidence does not match frozen HTML SHA-256")
    if report.get("browser_errors") != [] or report.get("violations") != []:
        raise CaptureError("BIM runtime evidence contains errors or violations")
    cap = report.get("max_draw_calls")
    if type(cap) is not int or not 1 <= cap <= 850:
        raise CaptureError("BIM draw-call limit must be within 1–850")
    if type(report.get("vis_after_none")) is not int or report["vis_after_none"] != 0:
        raise CaptureError("BIM runtime evidence requires vis_after_none === 0")
    require_bim_metrics(report.get("none_metrics"), cap, empty=True)
    viewport = report.get("viewport")
    if (not isinstance(viewport, list) or len(viewport) != 2 or
            any(type(value) is not int or not 64 <= value <= 4096 for value in viewport)):
        raise CaptureError("BIM evidence viewport is invalid")
    views = report.get("views")
    if (not isinstance(views, list) or len(views) != len(BIM_QA_VIEWS) or
            any(not isinstance(view, dict) for view in views) or
            [view.get("view") for view in views] != list(BIM_QA_VIEWS)):
        raise CaptureError("BIM runtime evidence lacks the five canonical views in order")
    for view in views:
        require_bim_metrics(view.get("metrics"), cap)
        require_bim_metrics(view.get("metrics_after_capture"), cap)
        filename = view["view"] + ".png"
        if view.get("file") != filename:
            raise CaptureError("BIM runtime evidence has an invalid screenshot filename")
        shot_path = path.parent / filename
        if shot_path.is_symlink() or not shot_path.is_file():
            raise CaptureError("Missing or symlinked BIM runtime screenshot")
        data = shot_path.read_bytes()
        if (len(data) < 33 or not data.startswith(PNG_MAGIC) or data[12:16] != b"IHDR" or
                list(struct.unpack_from(">II", data, 16)) != viewport or
                digest(data) != view.get("sha256")):
            raise CaptureError(f"BIM runtime screenshot evidence mismatch: {filename}")
    return {"report_sha256": digest(raw), "html_sha256": html_sha256,
            "max_draw_calls": cap, "vis_after_none": 0}


def load_views(path):
    views = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(views, list) or not 1 <= len(views) <= 20:
        raise CaptureError("views JSON must contain an array of 1–20 views")
    seen = set()
    for view in views:
        if not isinstance(view, dict) or set(view) != {"name", "position", "target"}:
            raise CaptureError("Each view needs exactly name, position and target")
        name = view["name"]
        if (not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", name)
                or name.casefold() in seen or re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])", name)):
            raise CaptureError("View names must be unique, safe filename stems")
        seen.add(name.casefold())
        for key in ("position", "target"):
            vector = view[key]
            if (not isinstance(vector, list) or len(vector) != 3 or
                    any(type(value) not in (int, float) or abs(value) > 1e12 or not math.isfinite(value)
                        for value in vector)):
                raise CaptureError(f"{name}: {key} must contain three finite coordinates")
        if view["position"] == view["target"]:
            raise CaptureError(f"{name}: camera position and target must differ")
    return views


def _paeth(a, b, c):
    p = a+b-c
    return min((a, b, c), key=lambda n: abs(p-n))


def analyze_png_blank(data):
    """Validate and inspect 8-bit, non-interlaced RGB(A) Chromium screenshots."""
    if not data.startswith(PNG_MAGIC):
        raise CaptureError("Not a PNG")
    offset, chunks, shape, ended = 8, [], None, False
    while offset + 12 <= len(data):
        length, kind = struct.unpack_from(">I4s", data, offset)
        if offset + 12 + length > len(data):
            raise CaptureError("Truncated PNG chunk")
        payload = data[offset+8:offset+8+length]
        crc = struct.unpack_from(">I", data, offset+8+length)[0]
        if crc != zlib.crc32(payload, zlib.crc32(kind)):
            raise CaptureError("PNG checksum mismatch")
        offset += length+12
        if shape is None and kind != b"IHDR":
            raise CaptureError("PNG missing initial IHDR")
        if kind == b"IHDR":
            if shape is not None or length != 13:
                raise CaptureError("Invalid PNG header")
            w, h, depth, color, comp, filtr, interlace = struct.unpack(">IIBBBBB", payload)
            if not (w > 0 and h > 0 and w*h <= MAX_PIXELS and depth == 8 and
                    color in (2, 6) and (comp, filtr, interlace) == (0, 0, 0)):
                raise CaptureError("Unsupported screenshot PNG encoding or dimensions")
            shape = (w, h, 3 if color == 2 else 4)
        elif kind == b"IDAT":
            chunks.append(payload)
        elif kind == b"IEND":
            if length or offset != len(data):
                raise CaptureError("Invalid PNG ending")
            ended = True
            break
    if not ended or not chunks or shape is None:
        raise CaptureError("Incomplete PNG")
    w, h, n = shape
    stride = w*n
    expected = h*(stride+1)
    inflater = zlib.decompressobj()
    raw = inflater.decompress(b"".join(chunks), expected+1)
    if not inflater.eof or inflater.unused_data or len(raw) != expected:
        raise CaptureError("Invalid PNG scanline data")
    prior = bytearray(stride)
    sample = None
    different = visible = 0
    for y in range(h):
        start = y*(stride+1)
        method = raw[start]
        row = bytearray(raw[start+1:start+1+stride])
        if method > 4:
            raise CaptureError("Unknown PNG row filter")
        if method == 2:
            row = bytearray((v+b)&255 for v,b in zip(row, prior))
        elif method:
            for i in range(stride):
                a = row[i-n] if i >= n else 0
                b = prior[i]
                c = prior[i-n] if i >= n else 0
                value = a if method == 1 else (a+b)//2 if method == 3 else _paeth(a,b,c)
                row[i] = (row[i] + value) & 255
        prior = row
        for i in range(0, stride, n):
            if n == 4 and row[i+3] <= 5:
                continue
            rgb = row[i:i+3]
            visible += 1
            if sample is None:
                sample = rgb
            elif any(abs(a-b) > 5 for a,b in zip(rgb, sample)):
                different += 1
    return visible < max(1, w*h//1000) or different < max(1, w*h//1000)


def capture_error(event):
    method = event.get("method")
    params = event.get("params", {})
    if method == "Runtime.exceptionThrown":
        detail = params.get("exceptionDetails", {})
        return detail.get("exception", {}).get("description") or detail.get("text") or "Uncaught browser exception"
    if method == "Runtime.consoleAPICalled" and params.get("type") in ("error", "assert"):
        return " ".join(str(arg.get("value", arg.get("description",""))) for arg in params.get("args", [])) or "Browser console error"
    if method == "Log.entryAdded":
        entry = params.get("entry", {})
        if entry.get("level") == "error" or re.search(
                r"webgl.*(?:context lost|context creation failed)", entry.get("text", ""), re.I):
            return entry.get("text", "Browser log error")
    if method == "Network.responseReceived" and params.get("response", {}).get("status", 0) >= 400:
        response = params["response"]
        return f"HTTP {response['status']} for {response['url']}"
    if method == "Network.loadingFailed" and not params.get("canceled"):
        return params.get("errorText", "Browser resource failed")
    return None


class CDP:
    def __init__(self, socket, origin, timeout):
        self.socket = socket
        self.origin = origin
        self.timeout = timeout
        self.sequence = 0
        self.errors = []

    def send(self, method, params):
        self.sequence += 1
        self.socket.send(json.dumps({"id": self.sequence, "method": method, "params": params}))
        return self.sequence

    def ask(self, method, **params):
        cid = self.send(method, params)
        deadline = time.monotonic() + self.timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise CaptureError(f"{method} timed out")
            msg = json.loads(self.socket.recv(timeout=remaining))
            if msg.get("id") == cid:
                if "error" in msg:
                    raise CaptureError(f"{method}: {msg['error']}")
                return msg.get("result", {})
            if msg.get("method") == "Fetch.requestPaused":
                p = msg["params"]
                url = p["request"]["url"]
                if url.startswith(self.origin + "/"):
                    self.send("Fetch.continueRequest", {"requestId": p["requestId"]})
                else:
                    self.errors.append(f"External request blocked: {url}")
                    self.send("Fetch.failRequest", {"requestId": p["requestId"], "errorReason": "BlockedByClient"})
            else:
                error = capture_error(msg)
                if error:
                    self.errors.append(error)

    def evaluate(self, expression):
        result = self.ask("Runtime.evaluate", expression=expression, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in result:
            raise CaptureError("Camera/readiness bridge failed: " + str(result["exceptionDetails"]))
        return result["result"].get("value")

    def require_clean(self):
        if self.errors:
            raise CaptureError("Browser errors: " + "; ".join(dict.fromkeys(self.errors))[:3000])


def camera_expression(view):
    return """(async () => {
  const b = window.__renderCapture;
  const view = %s;
  if (!b || b.ready !== true || !b.camera?.position?.set || typeof b.render !== "function")
    throw new Error("Missing ready camera/render bridge");
  if (window.__captureWebGLLost) throw new Error("WebGL context lost");
  const style = document.createElement("style");
  style.textContent = %s;
  document.head.append(style);
  const c = b.camera;
  c.position.set(...view.position);
  if (b.controls) {
    b.controls.autoRotate = false;
    b.controls.enableDamping = false;
    b.controls.target.set(...view.target);
    b.controls.update();
  } else {
    c.lookAt(...view.target);
  }
  c.updateMatrixWorld(true);
  await document.fonts.ready;
  await new Promise(requestAnimationFrame);
  await b.render();
  await new Promise(requestAnimationFrame);
  const same = (actual, expected) => actual.every((x,i) =>
    Math.abs(x - expected[i]) <= 1e-6 * Math.max(1, Math.abs(expected[i])));
  if (!same([c.position.x,c.position.y,c.position.z],view.position))
    throw new Error("Camera drifted from requested position");
  if (b.controls && !same([b.controls.target.x,b.controls.target.y,b.controls.target.z],view.target))
    throw new Error("Orbit target drifted from requested target");
  if (window.__captureWebGLLost) throw new Error("WebGL context lost");
  return true;
})()""" % (json.dumps(view, allow_nan=False), json.dumps(HUD_CSS))


BIM_METRICS_EXPRESSION = """(async () => {
  const h = window.__BIM_QA__;
  if (!h || typeof h.setView !== "function") throw Error("Missing BIM QA bridge");
  const m = typeof h.getMetrics === "function" ? await h.getMetrics() : {};
  if (!m || typeof m !== "object" || Array.isArray(m)) throw Error("Invalid BIM metrics hook");
  const live = {};
  const info = window.__BIM_RENDERER__?.info?.render;
  if (info) { live.draw_calls = info.calls; live.triangles = info.triangles; }
  const scene = window.__BIM_SCENE__;
  if (scene && typeof scene.traverseVisible === "function") {
    live.visible_meshes = 0;
    scene.traverseVisible(o => { if (o.isMesh && (!o.isInstancedMesh || o.count > 0)) live.visible_meshes++; });
  }
  const result = {};
  for (const key of ["draw_calls","triangles","visible_meshes"]) {
    if (key in m && key in live && m[key] !== live[key])
      throw Error("BIM metric disagrees with live globals: "+key);
    const v = key in live ? live[key] : m[key];
    if (!Number.isSafeInteger(v) || v < 0) throw Error("Missing/invalid BIM metric: "+key);
    result[key] = v;
  }
  return result;
})()"""


class LocalFiles(http.server.SimpleHTTPRequestHandler):
    def allowed_file(self):
        root = Path(self.directory)
        target = (root / unquote(urlsplit(self.path).path).lstrip("/")).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            if self.path == "/favicon.ico":
                self.send_response(204)
                self.end_headers()
            else:
                self.send_error(404)
            return False
        return True

    def do_GET(self):
        if self.allowed_file():
            super().do_GET()

    def do_HEAD(self):
        if self.allowed_file():
            super().do_HEAD()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self' data: blob:; "
                         "script-src 'self' 'unsafe-inline' blob:; style-src 'self' 'unsafe-inline'; "
                         "connect-src 'self'; frame-src 'none'; worker-src 'none'; "
                         "object-src 'none'; base-uri 'none'; form-action 'none'")
        super().end_headers()

    def log_message(self, *args):
        pass


@contextmanager
def local_viewer(root):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0),
                                             functools.partial(LocalFiles, directory=str(root)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def capture(binary, connect, root, html, views, output, args):
    source_hash = digest(html.read_bytes())
    bim_path = getattr(args, "bim_qa", None)
    evidence = verify_bim_report(bim_path, source_hash) if bim_path else None
    with tempfile.TemporaryDirectory(prefix="render-chromium-") as profile, local_viewer(root) as origin:
        with tempfile.TemporaryFile() as log:
            browser = subprocess.Popen([binary, "--headless", "--disable-background-networking",
                                        "--disable-extensions", "--no-first-run", "--no-proxy-server",
                                        "--remote-debugging-port=0", "--remote-debugging-address=127.0.0.1",
                                        f"--user-data-dir={profile}", "about:blank"],
                                       stdout=log, stderr=log)
            try:
                deadline = time.monotonic() + args.timeout
                port_file = Path(profile, "DevToolsActivePort")
                while not port_file.is_file():
                    if browser.poll() is not None:
                        log.seek(0)
                        raise CaptureError("Chromium failed to start: " + log.read(1200).decode(errors="replace"))
                    if time.monotonic() >= deadline:
                        raise CaptureError("Cannot locate Chromium DevTools endpoint")
                    time.sleep(.05)
                port = int(port_file.read_text().splitlines()[0])
                with build_opener(ProxyHandler({})).open(f"http://127.0.0.1:{port}/json/list", timeout=args.timeout) as response:
                    tabs = json.load(response)
                target = next((tab["id"] for tab in tabs if tab["type"] == "page"), None)
                if target is None or not re.fullmatch(r"[0-9a-fA-F]+", target):
                    raise CaptureError("No usable Chromium page target")
                with connect(f"ws://127.0.0.1:{port}/devtools/page/{target}", open_timeout=args.timeout,
                             max_size=128*1024*1024) as socket:
                    cdp = CDP(socket, origin, args.timeout)
                    for domain in ("Runtime", "Log", "Network", "Page", "Fetch"):
                        cdp.ask(domain+".enable")
                    cdp.ask("Emulation.setDeviceMetricsOverride", width=args.width, height=args.height,
                            deviceScaleFactor=1, mobile=False)
                    cdp.ask("Page.addScriptToEvaluateOnNewDocument", source=(
                        "addEventListener('webglcontextlost', () => { window.__captureWebGLLost = true; "
                        "console.error('WebGL context lost'); }, true);"))
                    nav = cdp.ask("Page.navigate", url=origin + "/" + quote(html.relative_to(root).as_posix()))
                    if nav.get("errorText"):
                        raise CaptureError(nav["errorText"])
                    deadline = time.monotonic() + args.timeout
                    while not cdp.evaluate("window.__renderCapture?.ready === true"):
                        cdp.require_clean()
                        if time.monotonic() >= deadline:
                            raise CaptureError("Viewer did not expose a ready window.__renderCapture bridge")
                        time.sleep(.05)
                    shots = []
                    # Stage outside the asset root; publish only after all checks pass.
                    with tempfile.TemporaryDirectory(prefix="render-shots-") as staging:
                        staged = Path(staging)
                        baseline_visible = None
                        for view in views:
                            cdp.evaluate(camera_expression(view))
                            before = None
                            if evidence:
                                before = require_bim_metrics(cdp.evaluate(BIM_METRICS_EXPRESSION),
                                                             evidence["max_draw_calls"])
                                if baseline_visible is None:
                                    baseline_visible = before["visible_meshes"]
                                elif before["visible_meshes"] != baseline_visible:
                                    raise CaptureError("BIM layer visibility changed between capture views")
                            result = cdp.ask("Page.captureScreenshot", format="png", fromSurface=True)
                            data = base64.b64decode(result["data"], validate=True)
                            cdp.evaluate("true")  # Drain browser events through the capture.
                            after = None
                            if evidence:
                                after = require_bim_metrics(cdp.evaluate(BIM_METRICS_EXPRESSION),
                                                            evidence["max_draw_calls"])
                                if after["visible_meshes"] != before["visible_meshes"]:
                                    raise CaptureError("BIM layer visibility changed during capture")
                            cdp.require_clean()
                            if analyze_png_blank(data):
                                raise CaptureError(f"{view['name']}: blank or near-uniform frame")
                            filename = view["name"]+".png"
                            (staged/filename).write_bytes(data)
                            shot = {**view, "file": filename, "sha256": digest(data)}
                            if evidence:
                                shot.update(bim_metrics=before, bim_metrics_after_capture=after)
                            shots.append(shot)
                        if digest(html.read_bytes()) != source_hash:
                            raise CaptureError("Frozen source HTML changed during capture")
                        if evidence and verify_bim_report(bim_path, source_hash) != evidence:
                            raise CaptureError("BIM runtime evidence changed during capture")
                        manifest = {"viewport": [args.width, args.height], "source_html_sha256": source_hash,
                                    "browser_errors": [], "shots": shots}
                        if evidence:
                            manifest["bim_qa"] = evidence
                        (staged/"capture.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
                        output.mkdir()
                        try:
                            for file in staged.iterdir():
                                shutil.copyfile(file, output/file.name)
                        except OSError:
                            shutil.rmtree(output)
                            raise
            finally:
                browser.terminate()
                try:
                    browser.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    browser.kill()
                    browser.wait()


def runtime_dependencies(chromium):
    binary = shutil.which(chromium) if chromium else next(
        (binary for name in ("chromium", "chromium-browser", "google-chrome", "chrome")
         if (binary := shutil.which(name))), None)
    missing = []
    if not binary:
        missing.append("Chromium executable (or pass --chromium)")
    try:
        from websockets.sync.client import connect
    except ImportError:
        connect = None
        missing.append("websockets with synchronous client (>=11)")
    if missing:
        raise CaptureError("Install " + " and ".join(missing))
    return os.path.abspath(binary), connect


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="Check installed dependencies, not live WebGL")
    parser.add_argument("--html", type=Path, help="Trusted local HTML entry point")
    parser.add_argument("--asset-root", type=Path, help="Narrow directory containing HTML and vendored assets")
    parser.add_argument("--output-dir", type=Path, help="New directory for verified capture files")
    parser.add_argument("--views-json", type=Path, help="Explicit named camera positions and targets")
    parser.add_argument("--bim-qa", type=Path,
                        help="Frozen BIM viewer: passing qa_metrics.json with matching HTML and screenshot hashes")
    parser.add_argument("--chromium", help="Specify Chromium executable")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=900)
    parser.add_argument("--timeout", type=float, default=20)
    args = parser.parse_args(argv)
    try:
        if args.check_only:
            binary, _ = runtime_dependencies(args.chromium)
            probe = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=5)
            if probe.returncode != 0:
                raise CaptureError(f"Chromium executable is unusable: {probe.stderr.strip()[:500]}")
            print(f"Capture dependencies found: {probe.stdout.strip() or binary}; browser/WebGL not tested")
            return 0
        if not (args.html and args.views_json and args.output_dir):
            parser.error("--html, --views-json and --output-dir are required")
        if (not 64 <= args.width <= 4096 or not 64 <= args.height <= 4096 or not 1 <= args.timeout <= 120):
            raise CaptureError("Viewport dimensions must be 64–4096 and timeout 1–120 seconds")
        html = args.html.resolve(strict=True)
        root = args.asset_root.resolve(strict=True) if args.asset_root else html.parent
        if not html.is_file() or html.suffix.lower() not in (".html", ".htm") or not html.is_relative_to(root):
            raise CaptureError("Choose an HTML file within the selected asset root")
        output = args.output_dir.absolute()
        if os.path.lexists(output) or not output.parent.is_dir():
            raise CaptureError("Choose a new output directory with an existing parent")
        views = load_views(args.views_json)
        if args.bim_qa:
            args.bim_qa = args.bim_qa.resolve(strict=True)
            verify_bim_report(args.bim_qa, digest(html.read_bytes()))
        binary, connect = runtime_dependencies(args.chromium)
        capture(binary, connect, root, html, views, output, args)
        print(f"Captured {len(views)} viewport(s); visually review before synthesis")
        return 0
    except (CaptureError, OSError, ValueError, TypeError, KeyError, IndexError, struct.error, zlib.error) as exc:
        parser.exit(1, f"Capture blocked: {exc}\n")
    except Exception as exc:
        parser.exit(1, f"Capture runtime unavailable or failed ({type(exc).__name__}): {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
