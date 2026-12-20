#!/usr/bin/env python3
"""Validate an Infinite campaign's explicit workspace without writing to it."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

MIN_FREE_BYTES = 500_000_000


def workspace_path(value, root=None, directory=False):
    path = Path(value)
    if not path.is_absolute():
        raise ValueError("workspace, state and base paths must be absolute")
    resolved = path.resolve(strict=True)
    if root is not None and not resolved.is_relative_to(root):
        raise ValueError("state and base must resolve within the explicit workspace")
    if not (resolved.is_dir() if directory else resolved.is_file()):
        raise ValueError("expected an existing directory" if directory else "expected a regular file")
    return resolved


def verify(args):
    root = workspace_path(args.workspace, directory=True)
    state = workspace_path(args.state, root)
    base = workspace_path(args.base, root)
    if state == base:
        raise ValueError("state and base must be different files")
    if not re.fullmatch(r"[a-fA-F0-9]{64}", args.sha256):
        raise ValueError("expected a 64-character SHA-256 digest")
    if not args.campaign_id.strip():
        raise ValueError("campaign ID must not be blank")
    with state.open(encoding="utf-8") as source:
        packet = json.load(source)
    if not isinstance(packet, dict) or packet.get("campaign_id") != args.campaign_id:
        raise ValueError("campaign_id mismatch")
    for field, expected, is_directory in (("workspace_abs", root, True), ("state_path", state, False)):
        if field in packet and workspace_path(packet[field], directory=is_directory) != expected:
            raise ValueError(f"{field} mismatch")
    if "candidate_sha256" in packet and (
        not isinstance(packet["candidate_sha256"], str)
        or packet["candidate_sha256"].lower() != args.sha256.lower()
    ):
        raise ValueError("candidate_sha256 mismatch")
    digest = hashlib.sha256()
    with base.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != args.sha256.lower():
        raise ValueError("base file SHA-256 mismatch")
    for tool in args.require_tool:
        if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.+-]*", tool):
            raise ValueError("required tool must be a bare executable name")
        if not shutil.which(tool):
            raise ValueError(f"required tool not found on PATH: {tool}")
    if shutil.disk_usage(root).free < MIN_FREE_BYTES:
        raise ValueError("explicit workspace has less than 500 MB free; no fallback")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workspace", required=True, help="absolute existing workspace directory")
    cli.add_argument("--state", required=True, help="absolute campaign-state JSON under workspace")
    cli.add_argument("--base", required=True, help="absolute candidate file under workspace")
    cli.add_argument("--campaign-id", required=True, help="expected campaign identifier")
    cli.add_argument("--sha256", required=True, help="expected candidate SHA-256")
    cli.add_argument("--require-tool", default=[], action="append", metavar="TOOL", help="repeatable PATH executable check")
    try:
        verify(cli.parse_args(argv))
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        print(f"preflight: FAIL: {exc}", file=sys.stderr)
        return 1
    print("preflight: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
