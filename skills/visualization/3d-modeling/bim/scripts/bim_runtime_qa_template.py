#!/usr/bin/env python3
"""Audit a trusted local BIM viewer using Playwright Chromium and record runtime evidence.

Requires the viewer's __BIM_QA__ bridge; static source checks are not substitutes.
The script does not modify the viewer or certify its geometry or engineering.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import struct
import shutil
import zlib
from pathlib import Path
import re
import threading
from urllib.parse import quote, unquote, urlsplit


VIEWS = ("exterior_hero", "roof_tank", "mepf_risers_brackets",
         "structural_rebar_xray", "rear_lintels_openings")
METRIC_KEYS = ("draw_calls", "triangles", "visible_meshes")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


class QAError(Exception):
    """The viewer or evidence did not satisfy the runtime contract."""


class RuntimeUnavailable(Exception):
    """A runtime dependency is not usable."""


# A hook can return live renderer metrics or omit fields available from globals.
# traverseVisible excludes children of hidden parents; instanced meshes count as
# one visible mesh. Empty instanced batches do not count. Compare supplied hook
# values against live globals when possible, to catch stale/cached counters.
METRICS_JS = """async timeout => {
    const h = window.__BIM_QA__;
    if (!h || typeof h.setView !== 'function') throw Error('Missing __BIM_QA__.setView');
    await window.__bimAuditBound(() => new Promise(requestAnimationFrame), timeout);
    await window.__bimAuditBound(() => new Promise(requestAnimationFrame), timeout);
    if (window.__bimAuditContextLost) throw Error('WebGL context lost');
    const m = typeof h.getMetrics === 'function' ? await window.__bimAuditBound(() => h.getMetrics(), timeout) : {};
    if (!m || typeof m !== 'object' || Array.isArray(m)) throw Error('Invalid getMetrics result');
    const live = {};
    const info = window.__BIM_RENDERER__?.info?.render;
    if (info) {
        live.draw_calls = info.calls;
        live.triangles = info.triangles;
    }
    const scene = window.__BIM_SCENE__;
    if (scene && typeof scene.traverseVisible === 'function') {
        let count = 0;
        scene.traverseVisible(o => {
            if (o.isMesh && (!o.isInstancedMesh || o.count > 0)) count++;
        });
        live.visible_meshes = count;
    }
    const result = {};
    for (const k of ['draw_calls','triangles','visible_meshes']) {
        if (k in m && k in live && m[k] !== live[k]) throw Error('Metric disagrees with live globals: '+k);
        const v = k in live ? live[k] : m[k];
        if (!Number.isSafeInteger(v) || v < 0) throw Error('Missing/invalid metric: '+k);
        result[k] = v;
    }
    return result;
}"""

VIEW_JS = """async ([key, timeout]) => {
    await window.__bimAuditBound(() => window.__BIM_QA__.setView(key), timeout);
    await window.__bimAuditBound(() => new Promise(requestAnimationFrame), timeout);
    await window.__bimAuditBound(() => new Promise(requestAnimationFrame), timeout);
}"""

NONE_JS = """async timeout => {
    const h = window.__BIM_QA__;
    if (typeof h.setLayer === 'function') await window.__bimAuditBound(() => h.setLayer('none'), timeout);
    else if (typeof h.setLayers === 'function') await window.__bimAuditBound(() => h.setLayers([]), timeout);
    else throw Error('Missing __BIM_QA__.setLayer("none") or setLayers([])');
    await window.__bimAuditBound(() => new Promise(requestAnimationFrame), timeout);
    await window.__bimAuditBound(() => new Promise(requestAnimationFrame), timeout);
}"""

READY_JS = """() => {
    const q = window.__BIM_QA__;
    return !!q && q.ready !== false && typeof q.setView === 'function' &&
        (typeof q.getMetrics === 'function' || (window.__BIM_SCENE__ && window.__BIM_RENDERER__));
}"""

INIT_JS = """window.__bimAuditContextLost = false;
window.__bimAuditBound = async (fn, timeout) => {
    let id;
    try {
        return await Promise.race([Promise.resolve().then(fn), new Promise((_, reject) => {
            id = setTimeout(() => reject(Error('BIM QA hook timed out')), timeout);
        })]);
    } finally { clearTimeout(id); }
};
document.addEventListener('webglcontextlost', () => {
    window.__bimAuditContextLost = true;
}, true);"""


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def validate_metrics(metrics):
    if not isinstance(metrics, dict) or any(
        type(metrics.get(k)) is not int or metrics[k] < 0 or metrics[k] > 2**53 - 1
        for k in METRIC_KEYS
    ):
        raise QAError("Metrics must contain nonnegative safe integers: " + ", ".join(METRIC_KEYS))
    return {key: metrics[key] for key in METRIC_KEYS}


def pinned_cdn(url):
    """Limit opt-in network requests to immutable-version CDN package paths."""
    p = urlsplit(url)
    return (p.scheme == "https" and p.netloc in ("cdn.jsdelivr.net", "unpkg.com")
            and not p.query and not p.fragment and bool(re.fullmatch(
                r"(?:/npm)?/(?:@[a-zA-Z0-9_.-]+/)?[a-zA-Z0-9_.-]+@\d+\.\d+\.\d+"
                r"(?:-[\da-zA-Z.-]+)?/[^?#]+", p.path))
            and all(part not in ("..", ".") for part in unquote(p.path).split("/")))


def console_failure(message):
    return message.type in ("error", "assert") or bool(re.search(
        r"webgl.*(?:context lost|context creation failed)", message.text, re.I))


class LocalFiles(SimpleHTTPRequestHandler):
    # The browser only sees files inside the viewer's parent, with no symlink
    # escapes or directory listings. Serve the exact trusted HTML bytes.
    def send_head(self):
        try:
            path = Path(self.translate_path(self.path)).resolve(strict=True)
            root = Path(self.directory).resolve()
            allowed = path.is_relative_to(root) and path.is_file()
        except (OSError, RuntimeError, ValueError):
            allowed = False
        if not allowed:
            self.send_error(404)
            return None
        return super().send_head()

    def log_message(self, *_args):
        pass


@contextmanager
def serve_html(html):
    def handler(*args, **kwargs):
        return LocalFiles(*args, directory=str(html.parent), **kwargs)

    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = "http://127.0.0.1:" + str(server.server_port)
    try:
        yield origin, origin + "/" + quote(html.name)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def validate_png(shot, width, height):
    """Validate Chromium-produced PNG framing, chunk checksums and dimensions."""
    if not shot.startswith(PNG_MAGIC):
        raise QAError("Invalid screenshot PNG signature")
    offset, header, saw_data = len(PNG_MAGIC), False, False
    while offset + 12 <= len(shot):
        length, kind = struct.unpack_from(">I4s", shot, offset)
        end = offset + 12 + length
        if end > len(shot):
            raise QAError("Truncated screenshot PNG")
        payload = shot[offset+8:offset+8+length]
        if zlib.crc32(payload, zlib.crc32(kind)) != struct.unpack_from(">I", shot, end-4)[0]:
            raise QAError("Screenshot PNG checksum mismatch")
        if not header:
            if kind != b"IHDR" or length != 13 or struct.unpack_from(">II", payload) != (width, height):
                raise QAError("Screenshot PNG viewport mismatch")
            header = True
        elif kind == b"IDAT":
            saw_data = True
        elif kind == b"IEND":
            if saw_data and length == 0 and end == len(shot):
                return
            raise QAError("Invalid screenshot PNG ending")
        offset = end
    raise QAError("Screenshot PNG is incomplete")


def run_page(page, url, output, args, report, browser_errors):
    """Drive and sample the real viewer; a clean runtime must cover all views."""
    page.goto(url, wait_until="load", timeout=args.timeout_ms)
    page.wait_for_function(READY_JS, timeout=args.timeout_ms)
    for key in VIEWS:
        page.evaluate(VIEW_JS, [key, args.timeout_ms])
        metrics = validate_metrics(page.evaluate(METRICS_JS, args.timeout_ms))
        shot = page.screenshot(type="png", timeout=args.timeout_ms)
        validate_png(shot, args.width, args.height)
        filename = key + ".png"
        # Observe state after the screenshot too; do not allow camera changes
        # while the snapshot is being produced to hide a failing frame.
        after = validate_metrics(page.evaluate(METRICS_JS, args.timeout_ms))
        (output / filename).write_bytes(shot)
        report["views"].append({"view": key, "metrics": metrics,
                                "metrics_after_capture": after, "file": filename,
                                "sha256": sha256(shot)})
        if any(m["draw_calls"] > args.max_draw_calls for m in (metrics, after)):
            report["violations"].append(f"{key}: draw calls exceed {args.max_draw_calls}")
        if any(m["visible_meshes"] == 0 or m["draw_calls"] == 0 or m["triangles"] == 0
               for m in (metrics, after)):
            report["violations"].append(f"{key}: no visible rendered BIM geometry")
    page.evaluate(NONE_JS, args.timeout_ms)
    none = validate_metrics(page.evaluate(METRICS_JS, args.timeout_ms))
    report["none_metrics"] = none
    report["vis_after_none"] = none["visible_meshes"]
    if none["visible_meshes"] != 0:
        report["violations"].append(f"Visibility leak: vis_after_none={none['visible_meshes']}, expected 0")
    if none["draw_calls"] > args.max_draw_calls:
        report["violations"].append(f"none: draw calls exceed {args.max_draw_calls}")
    page.evaluate("() => {if (window.__bimAuditContextLost) throw Error('WebGL context lost')}")
    if browser_errors:
        report["violations"].append("Console, page, or resource errors were observed")


def run_browser(html, output, args, report):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeUnavailable("Playwright is not installed") from exc
    try:
        manager = sync_playwright()
        playwright = manager.start()
    except Exception as exc:
        raise RuntimeUnavailable(f"Playwright could not start: {exc}") from exc
    try:
        launch = {"headless": True, "timeout": args.timeout_ms,
                  "args": ["--disable-background-networking"]}
        try:
            browser = playwright.chromium.launch(**launch)
        except Exception as exc:
            # Hosts may provide system Chromium instead of the Playwright bundle.
            system = next((p for name in ("chromium", "chromium-browser", "google-chrome")
                           if (p := shutil.which(name))), None)
            if not system:
                raise RuntimeUnavailable(f"Chromium could not launch: {exc}") from exc
            try:
                browser = playwright.chromium.launch(executable_path=system, **launch)
            except Exception as system_exc:
                raise RuntimeUnavailable(
                    f"Bundled and system Chromium could not launch: {system_exc}"
                ) from system_exc
        try:
            report["browser"] = browser.version
            context = browser.new_context(viewport={"width": args.width, "height": args.height},
                                          device_scale_factor=1, service_workers="block")
            try:
                with serve_html(html) as (origin, url):
                    errors = report["browser_errors"]

                    def route_request(route):
                        requested = route.request.url
                        if requested.startswith(origin + "/") or (
                                args.allow_pinned_cdn and pinned_cdn(requested)):
                            route.continue_()
                        else:
                            errors.append(f"Blocked external request: {requested}")
                            route.abort()

                    context.route("**/*", route_request)
                    if hasattr(context, "route_web_socket"):
                        def block_web_socket(socket):
                            errors.append(f"Blocked non-deterministic WebSocket: {socket.url}")
                            socket.close()
                        context.route_web_socket("**/*", block_web_socket)
                    context.add_init_script(INIT_JS)
                    page = context.new_page()
                    page.set_default_timeout(args.timeout_ms)
                    page.on("pageerror", lambda error: errors.append(f"Page: {error}"))
                    page.on("console", lambda message: errors.append(f"Console: {message.text}")
                            if console_failure(message) else None)
                    page.on("requestfailed", lambda request: errors.append(
                        f"Resource failure: {request.url}: {request.failure}"))
                    page.on("response", lambda response: errors.append(
                        f"HTTP {response.status}: {response.url}") if response.status >= 400 else None)
                    run_page(page, url, output, args, report, errors)
            finally:
                context.close()
        finally:
            browser.close()
    finally:
        playwright.stop()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, required=True, help="Trusted local viewer HTML")
    parser.add_argument("--out-dir", type=Path, required=True, help="New/empty evidence directory")
    parser.add_argument("--max-draw-calls", type=int, default=850)
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=900)
    parser.add_argument("--timeout-ms", type=int, default=20000)
    parser.add_argument("--allow-pinned-cdn", action="store_true",
                        help="Opt in to immutable HTTPS jsDelivr/unpkg resources; default is local only")
    parser.add_argument("--json", action="store_true", help="Print the evidence JSON")
    parser.add_argument("--strict", action="store_true", help="Nonzero exit for FAIL or RUNTIME_UNAVAILABLE")
    args = parser.parse_args(argv)
    # The default 850 hard gate cannot be loosened by CLI configuration.
    if not 1 <= args.max_draw_calls <= 850:
        parser.error("--max-draw-calls must be in 1..850")
    if not (64 <= args.width <= 4096 and 64 <= args.height <= 4096 and
            100 <= args.timeout_ms <= 120000):
        parser.error("Viewport must be 64..4096 and timeout 100..120000 ms")
    try:
        html = args.html.resolve(strict=True)
        if not html.is_file() or html.suffix.lower() not in (".html", ".htm"):
            raise QAError("--html must identify a regular HTML file")
        data = html.read_bytes()
        output = args.out_dir.absolute()
        if output.is_symlink() or (output.exists() and
                                  (not output.is_dir() or any(output.iterdir()))):
            raise QAError("--out-dir must be new or empty (not a symlink)")
        output.mkdir(parents=True, exist_ok=True)
    except (OSError, RuntimeError, ValueError, QAError) as exc:
        parser.exit(1, f"Runtime audit blocked: {exc}\n")
    report = {"schema_version": 1, "status": "FAIL", "html": html.name,
              "html_sha256": sha256(data), "viewport": [args.width, args.height],
              "max_draw_calls": args.max_draw_calls, "browser": None,
              "views": [], "none_metrics": None, "vis_after_none": None,
              "browser_errors": [], "violations": []}
    try:
        run_browser(html, output, args, report)
        if html.read_bytes() != data:
            report["violations"].append("Viewer bytes changed during runtime verification")
        if report["browser_errors"] and not report["violations"]:
            report["violations"].append("Console, page, or resource errors were observed")
        if (not report["violations"] and len(report["views"]) == len(VIEWS) and
                report["vis_after_none"] == 0):
            report["status"] = "PASS"
    except RuntimeUnavailable as exc:
        report["status"] = "RUNTIME_UNAVAILABLE"
        report["qualification"] = "STATIC-CHECKED (RUNTIME UNVERIFIED)"
        report["violations"].append(str(exc))
    except Exception as exc:
        report["violations"].append(f"{type(exc).__name__}: {exc}")
    finally:
        evidence = json.dumps(report, indent=2, allow_nan=False) + "\n"
        try:
            (output / "qa_metrics.json").write_text(evidence, encoding="utf-8")
        except OSError as exc:
            parser.exit(1, f"Cannot write QA evidence: {exc}\n")
    if args.json:
        print(evidence, end="")
    else:
        print(f"{report['status']}: {len(report['views'])}/{len(VIEWS)} views; "
              f"vis_after_none={report['vis_after_none']}; evidence={output / 'qa_metrics.json'}")
        for v in report["violations"]:
            print(v)
        if report["status"] == "RUNTIME_UNAVAILABLE":
            print(report["qualification"])
    return int(args.strict and report["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
