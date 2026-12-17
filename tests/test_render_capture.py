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


def png(pattern, alpha=False):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind+data))
    rows = b"".join(b"\x00" + bytes(c for x in range(16) for c in pattern(x,y)) for y in range(16))
    return CAP.PNG_MAGIC + chunk(b"IHDR", struct.pack(">IIBBBBB",16,16,8,6 if alpha else 2,0,0,0)) + chunk(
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
