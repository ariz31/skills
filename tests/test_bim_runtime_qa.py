"""Runtime QA contract tests, including dependency-free CLI fallback."""
import importlib.util
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "skills/visualization/3d-modeling/bim/scripts/bim_runtime_qa_template.py"
SPEC = importlib.util.spec_from_file_location("bim_runtime_qa_template", ENTRY)
QA = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(QA)


def png(w=64, h=64):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data)))
    image = b"".join(b"\0" + b"\x64\x12\x03"*w for _ in range(h))
    return (QA.PNG_MAGIC + chunk(b"IHDR", struct.pack(">IIBBBBB", w,h,8,2,0,0,0)) +
            chunk(b"IDAT", zlib.compress(image)) + chunk(b"IEND", b""))


class RuntimeTests(unittest.TestCase):
    def test_dependency_free_cli_and_unavailable_evidence(self):
        help_result = subprocess.run([sys.executable, "-S", str(ENTRY), "--help"],
                                     capture_output=True, text=True, check=True)
        self.assertIn("--max-draw-calls", help_result.stdout)
        # -S removes third-party Playwright availability regardless of host setup.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/"viewer.html"
            source.write_text("<html><body>fixture</body></html>")
            before = source.read_bytes()
            evidence = root/"qa"
            result = subprocess.run([sys.executable, "-S", str(ENTRY), "--html", str(source),
                                     "--out-dir", str(evidence), "--json", "--strict"],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertEqual(report["status"], "RUNTIME_UNAVAILABLE")
            self.assertEqual(report["qualification"], "STATIC-CHECKED (RUNTIME UNVERIFIED)")
            self.assertEqual(report, json.loads((evidence/"qa_metrics.json").read_text()))
            self.assertEqual(report["html_sha256"], hashlib.sha256(before).hexdigest())
            self.assertEqual(source.read_bytes(), before)
            self.assertIsNone(report["vis_after_none"])

    def test_metric_types_fail_closed(self):
        valid = {"draw_calls": 3, "triangles": 4, "visible_meshes": 5}
        self.assertEqual(QA.validate_metrics(valid), valid)
        for bad in (-1, 1.0, True, float("nan"), "1", None, 2**53):
            with self.subTest(bad=bad), self.assertRaises(QA.QAError):
                QA.validate_metrics({**valid, "visible_meshes": bad})
        with self.assertRaises(QA.QAError):
            QA.validate_metrics({"draw_calls": 3})

    def test_pinned_cdn_and_browser_error_policy(self):
        for url in ("https://cdn.jsdelivr.net/npm/three@0.165.0/build/three.module.js",
                    "https://unpkg.com/@scope/pkg@1.2.3/index.js"):
            self.assertTrue(QA.pinned_cdn(url))
        for url in ("https://cdn.jsdelivr.net/npm/three@latest/build/three.module.js",
                    "https://cdn.jsdelivr.net/npm/three@0.165.0/a.js?r=1",
                    "http://unpkg.com/three@0.165.0/a.js",
                    "https://unpkg.com.evil.invalid/three@0.165.0/a.js",
                    "https://cdn.jsdelivr.net/npm/three@0.165.0/%2e%2e/x"):
            self.assertFalse(QA.pinned_cdn(url))
        self.assertTrue(QA.console_failure(SimpleNamespace(type="error",text="bad")))
        self.assertTrue(QA.console_failure(SimpleNamespace(type="warning",text="WebGL context lost")))
        self.assertFalse(QA.console_failure(SimpleNamespace(type="log",text="hello")))

    def test_screenshot_png_qa(self):
        QA.validate_png(png(),64,64)
        with self.assertRaises(QA.QAError):
            QA.validate_png(png(),128,64)
        with self.assertRaises(QA.QAError):
            QA.validate_png(png()[:-1],64,64)

    def run_mocked(self, active, none, errors=()):
        with tempfile.TemporaryDirectory() as tmp:
            args = SimpleNamespace(width=64,height=64,timeout_ms=500,max_draw_calls=850)
            report = {"views":[],"violations":[]}
            page = Mock()
            metrics = iter([active]*10+[none])
            def evaluate(expression, *params):
                if expression == QA.METRICS_JS:
                    return next(metrics)
            page.evaluate.side_effect = evaluate
            page.screenshot.return_value = png()
            QA.run_page(page,"http://localhost/viewer.html",Path(tmp),args,report,list(errors))
            self.assertEqual([v["view"] for v in report["views"]], list(QA.VIEWS))
            for v in report["views"]:
                self.assertEqual(v["sha256"],hashlib.sha256((Path(tmp)/v["file"]).read_bytes()).hexdigest())
            calls = [c.args[1][0] for c in page.evaluate.call_args_list if c.args[0]==QA.VIEW_JS]
            self.assertEqual(calls, list(QA.VIEWS))
            self.assertTrue(any(c.args[0] == QA.NONE_JS for c in page.evaluate.call_args_list))
            return report

    def test_five_views_no_visibility_leaks_and_hashes(self):
        report = self.run_mocked({"draw_calls":850,"triangles":2,"visible_meshes":1},
                                 {"draw_calls":1,"triangles":0,"visible_meshes":0})
        self.assertEqual(report["vis_after_none"],0)
        self.assertEqual(report["violations"],[])

    def test_over_budget_leak_and_console_error_vetoes(self):
        report = self.run_mocked({"draw_calls":851,"triangles":2,"visible_meshes":1},
                                 {"draw_calls":1,"triangles":0,"visible_meshes":1},
                                 ["console failure"])
        self.assertEqual(len(report["violations"]),7)
        self.assertEqual(report["vis_after_none"],1)

    def test_empty_active_views_not_certified(self):
        report = self.run_mocked({"draw_calls":0,"triangles":0,"visible_meshes":0},
                                 {"draw_calls":0,"triangles":0,"visible_meshes":0})
        self.assertEqual(len(report["violations"]),5)

    def test_final_status_with_runtime_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            html = root/"viewer.html"
            html.write_text("<html></html>")
            out = root/"qa"
            with patch.object(QA,"run_browser",side_effect=QA.QAError("missing hook")):
                rc = QA.main(["--html",str(html),"--out-dir",str(out),"--strict"])
            self.assertEqual(rc,1)
            self.assertEqual(json.loads((out/"qa_metrics.json").read_text())["status"],"FAIL")

    def test_real_browser_fixture_when_available(self):
        # Test the real JS bridge, screenshot and CLI transport, not a claim
        # of physical BIM geometry or professional verification.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            html = root/"viewer.html"
            html.write_text("""<!doctype html><html><head><link rel="icon" href="data:,"></head>
            <body><canvas width="64" height="64" id="canvas"></canvas><script>
            const c = document.getElementById('canvas').getContext('2d');
            let active = true;
            function render(key) {
                c.fillStyle = active ? '#2455aa' : '#eeeeee';
                c.fillRect(0,0,64,64);
                c.fillStyle = '#00ccff'; c.fillText(key, 1, 20);
                window.__BIM_RENDERER__.info.render.calls = Number(active);
                window.__BIM_RENDERER__.info.render.triangles = Number(active)*2;
            }
            window.__BIM_RENDERER__ = {info:{render:{calls:1,triangles:2}}};
            window.__BIM_SCENE__ = {traverseVisible(fn){if(active) fn({isMesh:true})}};
            window.__BIM_QA__ = {setView(k){active=true;render(k)},
                setLayer(k){active=k!=='none';render(k)}};
            render('initial');</script></body></html>""")
            out = root/"qa"
            proc = subprocess.run([sys.executable,str(ENTRY),"--html",str(html),
                                   "--out-dir",str(out),"--strict","--json",
                                   "--width","64","--height","64","--timeout-ms","5000"],
                                  capture_output=True, text=True,timeout=45)
            self.assertTrue((out/"qa_metrics.json").is_file(),proc.stderr)
            report = json.loads(proc.stdout)
            if report["status"] == "RUNTIME_UNAVAILABLE" and os.environ.get("BIM_REQUIRE_BROWSER") != "1":
                self.skipTest("Playwright/Chromium unavailable; fallback already tested")
            self.assertEqual(proc.returncode,0,report)
            self.assertEqual(report["status"],"PASS")
            self.assertEqual(len(report["views"]),len(QA.VIEWS))
            self.assertEqual(report["vis_after_none"],0)
            self.assertEqual(report["browser_errors"],[])
            for shot in report["views"]:
                self.assertEqual(shot["sha256"], QA.sha256((out/shot["file"]).read_bytes()))

    def test_out_dir_rejects_stale_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            html = root/"viewer.html"
            html.write_text("<html></html>")
            out = root/"qa"
            out.mkdir()
            evidence = out/"qa_metrics.json"
            evidence.write_text("OLD")
            proc = subprocess.run([sys.executable,str(ENTRY),"--html",str(html),
                                   "--out-dir",str(out),"--strict"],capture_output=True)
            self.assertNotEqual(proc.returncode,0)
            self.assertEqual(evidence.read_text(),"OLD")


if __name__ == "__main__":
    unittest.main()
