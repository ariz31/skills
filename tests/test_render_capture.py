"""Stdlib-only tests; no browser or websockets required."""
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import zlib


ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "skills/visualization/3d-modeling/render/scripts/capture_html_views.py"
SPEC = importlib.util.spec_from_file_location("render_capture", ENTRY)
CAP = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CAP)


def png(pattern, alpha=False, size=16):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind+data))
    rows = b"".join(b"\x00" + bytes(c for x in range(size) for c in pattern(x,y)) for y in range(size))
    return CAP.PNG_MAGIC + chunk(b"IHDR", struct.pack(">IIBBBBB",size,size,8,6 if alpha else 2,0,0,0)) + chunk(
        b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


class RenderCaptureTest(unittest.TestCase):
    view = {"name":"shot", "position":[1,2,3], "target":[0,0,0]}

    def test_help_is_dependency_free(self):
        proc = subprocess.run([sys.executable, "-S", str(ENTRY), "--help"],
                              check=True, capture_output=True, text=True)
        self.assertIn("--check-only", proc.stdout)

    def test_check_only_fails_closed_without_runtime(self):
        with patch.object(CAP.shutil, "which", return_value=None), patch(
                "builtins.__import__", side_effect=ImportError), self.assertRaisesRegex(
                    CAP.CaptureError, "Chromium.*websockets"):
            CAP.runtime_dependencies(None)

    def test_views_json_and_path_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp,"views.json")
            path.write_text(json.dumps([self.view]))
            self.assertEqual(CAP.load_views(path), [self.view])
            for bad in ({"name":"../../escape"}, {"name":"nul"}, {"position":[1,2]}, {"position":[True,2,3]},
                        {"position":[0,0,0]}, {"position":[float("inf"),2,3]}):
                path.write_text(json.dumps([{**self.view, **bad}]))
                with self.subTest(bad=bad), self.assertRaises(CAP.CaptureError):
                    CAP.load_views(path)
            path.write_text(json.dumps([self.view, {**self.view,"name":"SHOT"}]))
            with self.assertRaises(CAP.CaptureError):
                CAP.load_views(path)

    def test_stdlib_png_blank_detection_and_corruption(self):
        self.assertTrue(CAP.analyze_png_blank(png(lambda x,y:(5,10,15))))
        self.assertTrue(CAP.analyze_png_blank(png(lambda x,y:(x*10,y*10,255,0), alpha=True)))
        image = png(lambda x,y:(255*((x+y)%2),0,0))
        self.assertFalse(CAP.analyze_png_blank(image))
        with self.assertRaises(CAP.CaptureError):
            CAP.analyze_png_blank(image[:-2]+b"00")

    def test_hud_css_and_camera_contract(self):
        expression = CAP.camera_expression(self.view)
        for token in ("[data-render-hud]", "visibility: hidden", "b.controls.target.set",
                      "b.controls.update()", "b.render()", "requestAnimationFrame", "Camera drifted"):
            self.assertIn(token, expression)

    def make_bim_report(self, root, html):
        metrics = {"draw_calls": 820, "triangles": 12000, "visible_meshes": 65}
        screenshot = png(lambda x, y: (255*((x+y)%2), 0, 0), size=64)
        views = []
        for view in CAP.BIM_QA_VIEWS:
            filename = view + ".png"
            (root / filename).write_bytes(screenshot)
            views.append({"view": view, "metrics": dict(metrics), "metrics_after_capture": dict(metrics),
                          "file": filename, "sha256": CAP.digest(screenshot)})
        return {"schema_version": 1, "status": "PASS", "html": html.name,
                "html_sha256": CAP.digest(html.read_bytes()), "viewport": [64,64],
                "max_draw_calls": 850, "browser": "test-fixture", "views": views,
                "none_metrics": {"draw_calls": 0, "triangles": 0, "visible_meshes": 0},
                "vis_after_none": 0, "browser_errors": [], "violations": []}

    def test_matching_frozen_bim_evidence_and_fail_closed_variants(self):
        import copy
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            html = root/"viewer.html"
            source = b"<html>frozen</html>"
            html.write_bytes(source)
            path = root/"qa_metrics.json"
            report = self.make_bim_report(root, html)
            path.write_text(json.dumps(report))
            evidence = CAP.verify_bim_report(path, CAP.digest(source))
            self.assertEqual(evidence, {"html_sha256": CAP.digest(source), "report_sha256": CAP.digest(path.read_bytes()),
                                       "max_draw_calls": 850, "vis_after_none": 0})
            for field, value in (("status", "RUNTIME_UNAVAILABLE"), ("html_sha256", "0"*64),
                                 ("vis_after_none", False), ("vis_after_none", 1), ("max_draw_calls",851),
                                 ("browser_errors", ["boom"]), ("violations", ["clash"]),
                                 ("none_metrics", {"draw_calls": 0, "triangles": 0, "visible_meshes": 1}),
                                 ("views", report["views"][:-1])):
                path.write_text(json.dumps({**report, field: value}))
                with self.subTest(field=field, value=value), self.assertRaises(CAP.CaptureError):
                    CAP.verify_bim_report(path, CAP.digest(source))
            for field, value in (("draw_calls",851), ("visible_meshes",0), ("triangles",True)):
                changed = copy.deepcopy(report)
                changed["views"][0]["metrics_after_capture"][field] = value
                path.write_text(json.dumps(changed))
                with self.subTest(field=field), self.assertRaises(CAP.CaptureError):
                    CAP.verify_bim_report(path, CAP.digest(source))
            path.write_text(json.dumps(report))
            (root / "exterior_hero.png").write_bytes(b"tampered")
            with self.assertRaisesRegex(CAP.CaptureError, "screenshot evidence mismatch"):
                CAP.verify_bim_report(path, CAP.digest(source))
            self.assertEqual(html.read_bytes(), source)

    def test_stale_bim_report_cli_refuses_capture_before_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            html = root / "viewer.html"
            html.write_text("<html>frozen</html>")
            report = self.make_bim_report(root, html)
            path = root / "qa_metrics.json"
            path.write_text(json.dumps(report))
            html.write_text("<html>changed</html>")
            views = root / "views.json"
            views.write_text(json.dumps([self.view]))
            out = root / "out"
            with patch.object(CAP, "runtime_dependencies") as runtime, self.assertRaises(SystemExit) as exc:
                CAP.main(["--html",str(html),"--views-json",str(views),"--bim-qa",str(path),"--output-dir",str(out)])
            self.assertEqual(exc.exception.code, 1)
            runtime.assert_not_called()
            self.assertFalse(out.exists())
            self.assertEqual(html.read_text(), "<html>changed</html>")

    def test_actual_bim_metrics_hook_contract(self):
        for token in ("window.__BIM_QA__", "__BIM_RENDERER__", "__BIM_SCENE__", "traverseVisible",
                      "Metric", "Number.isSafeInteger"):
            self.assertIn(token.lower(), CAP.BIM_METRICS_EXPRESSION.lower())
        with self.assertRaises(CAP.CaptureError):
            CAP.require_bim_metrics({"draw_calls":851,"triangles":1,"visible_meshes":1}, 850)


    def test_cdp_events_are_not_dropped_while_waiting_for_response(self):
        socket = Mock()
        socket.recv.side_effect = map(json.dumps,[
            {"method":"Runtime.consoleAPICalled","params":{"type":"error","args":[{"value":"console failure"}]}},
            {"method":"Runtime.exceptionThrown","params":{"exceptionDetails":{"text":"exception failure"}}},
            {"method":"Log.entryAdded","params":{"entry":{"level":"error","text":"log failure"}}},
            {"method":"Fetch.requestPaused","params":{"requestId":"r","request":{"url":"https://invalid.example/x"}}},
            {"id":1,"result":{"result":{"value":True}}}])
        cdp = CAP.CDP(socket,"http://127.0.0.1:8000",1)
        self.assertTrue(cdp.evaluate("true"))
        self.assertEqual(cdp.errors[:3],["console failure","exception failure","log failure"])
        self.assertIn("blocked",cdp.errors[3])
        self.assertEqual(json.loads(socket.send.call_args.args[0])["method"],"Fetch.failRequest")
        with self.assertRaises(CAP.CaptureError):
            cdp.require_clean()


if __name__ == "__main__":
    unittest.main()
