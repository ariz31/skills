#!/usr/bin/env python3
"""Build and verify a diff-only PR ZIP from losslessly transferred records."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile


def number(value):
    if type(value) is not int or value <= 0:
        raise ValueError("PR number must be a positive integer")
    return value


def package(payload, output, *, partial=False):
    expected_list = [number(n) for n in payload["expected_prs"]]
    expected = set(expected_list)
    if len(expected) != len(expected_list):
        raise ValueError("duplicate expected PR")
    files = {}
    for record in payload["diffs"]:
        n = number(record["number"])
        name = f"PR-{n}.diff"
        if n not in expected or name in files:
            raise ValueError(f"unexpected or duplicate PR {n}")
        diff = record["diff"]
        if not isinstance(diff, str):
            raise ValueError(f"invalid diff for PR {n}")
        if not diff and record.get("empty_verified") is not True:
            raise ValueError(f"unverified empty diff for PR {n}")
        if diff and not diff.startswith("diff --git "):
            raise ValueError(f"non-unified diff for PR {n}")
        data = diff.encode("utf-8")
        if hashlib.sha256(data).hexdigest() != record["sha256"]:
            raise ValueError(f"source hash mismatch for PR {n}")
        files[name] = data
    missing = sorted(expected - {int(name[3:-5]) for name in files})
    if missing and not partial:
        raise ValueError(f"missing PRs: {missing}")
    if not files:
        raise ValueError("no verified diffs; report zero or retrieval failure")
    output = Path(output)
    if output.suffix.lower() != ".zip":
        raise ValueError("output must be a ZIP")
    if output.exists():
        raise FileExistsError(output)
    with tempfile.TemporaryDirectory(dir=output.parent) as td:
        temporary = Path(td) / "verified.zip"
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name in sorted(files, key=lambda s: int(s[3:-5])):
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, files[name])
        with zipfile.ZipFile(temporary) as archive:
            if archive.testzip() is not None or len(archive.namelist()) != len(files):
                raise ValueError("ZIP integrity failure")
            if set(archive.namelist()) != set(files):
                raise ValueError("ZIP member mismatch")
            if any(archive.read(name) != data for name, data in files.items()):
                raise ValueError("ZIP byte mismatch")
        # Exclusive creation prevents accidental overwrite of an existing artifact.
        created = False
        try:
            with output.open("xb") as target:
                created = True
                target.write(temporary.read_bytes())
            with zipfile.ZipFile(output) as archive:
                if archive.testzip() is not None or archive.namelist() != list(sorted(files, key=lambda s: int(s[3:-5]))):
                    raise ValueError("final archive integrity failure")
                if any(archive.read(name) != data for name, data in files.items()):
                    raise ValueError("final archive byte mismatch")
        except Exception:
            if created:
                output.unlink()
            raise
    return {"status": "PARTIAL" if partial else "COMPLETE_BYTES_ONLY",
            "count": len(files), "missing": missing, "bytes": output.stat().st_size}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--partial", action="store_true")
    args = parser.parse_args()
    result = package(json.loads(args.input.read_text(encoding="utf-8")), args.output,
                     partial=args.partial)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
