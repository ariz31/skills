"""Offline Infinite Pass-0 guard tests."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

GUARD = Path(__file__).resolve().parents[1] / "skills/orchestration/infinite/scripts/preflight_guard.py"
SPEC = importlib.util.spec_from_file_location("infinite_guard", GUARD)
guard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(guard)


class InfinitePreflightTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.base = self.root / "candidate"
        self.state = self.root / "state.json"
        self.base.write_bytes(b"candidate")
        self.sha = hashlib.sha256(self.base.read_bytes()).hexdigest()
        self.packet = {"campaign_id": "demo", "workspace_abs": str(self.root),
                       "candidate_sha256": self.sha, "state_path": str(self.state)}
        self.state.write_text(json.dumps(self.packet), encoding="utf-8")
        self.args = ["--workspace", str(self.root), "--base", str(self.base),
                     "--state", str(self.state), "--campaign-id", "demo", "--sha256", self.sha]

    def run_guard(self, args):
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            code = guard.main(args)
        return code, out.getvalue() + err.getvalue()

    def test_help(self):
        proc = subprocess.run([sys.executable, str(GUARD), "--help"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("usage", proc.stdout)
        self.assertTrue(GUARD.stat().st_mode & 0o111)

    def test_read_only_workspace(self):
        paths = (self.root, self.state, self.base)
        modes = {p: p.stat().st_mode for p in paths}
        for p in reversed(paths):
            p.chmod(0o555 if p.is_dir() else 0o444)
        try:
            before = {p.name: p.read_bytes() for p in self.root.iterdir()}
            self.assertEqual(self.run_guard(self.args), (0, "preflight: PASS\n"))
            self.assertEqual({p.name: p.read_bytes() for p in self.root.iterdir()}, before)
        finally:
            for p, mode in modes.items():
                p.chmod(mode)

    def test_rejects_wrong_hash_and_campaign(self):
        self.base.write_text("changed", encoding="utf-8")
        self.assertIn("base file SHA-256 mismatch", self.run_guard(self.args)[1])
        self.assertIn("campaign_id mismatch", self.run_guard(self.args + ["--campaign-id", "other"])[1])

    def test_rejects_relative_paths_and_symlink_escapes(self):
        self.assertIn("must be absolute", self.run_guard(self.args + ["--state", "state.json"])[1])
        with tempfile.TemporaryDirectory() as outside:
            external = Path(outside) / "base"
            external.write_bytes(b"candidate")
            link = self.root / "link"
            link.symlink_to(external)
            code, out = self.run_guard(self.args + ["--base", str(link)])
            self.assertEqual(code, 1)
            self.assertIn("within the explicit workspace", out)

    def test_missing_tool_and_low_disk(self):
        with patch.object(guard.shutil, "which", return_value=None):
            self.assertIn("not found on PATH", self.run_guard(self.args + ["--require-tool", "tool"])[1])
        with patch.object(guard.shutil, "disk_usage") as disk_usage:
            disk_usage.return_value.free = guard.MIN_FREE_BYTES - 1
            self.assertIn("no fallback", self.run_guard(self.args)[1])
            disk_usage.assert_called_once_with(self.root)

    def test_packet_optional_digest_must_agree(self):
        self.state.write_text(json.dumps({**self.packet, "candidate_sha256": "0" * 64}), encoding="utf-8")
        self.assertIn("candidate_sha256 mismatch", self.run_guard(self.args)[1])
