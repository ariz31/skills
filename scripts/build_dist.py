#!/usr/bin/env python3
"""Build deterministic cross-host distribution trees and release ZIPs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from package_skill import source_revision
from validate_registry import validate

ROOT=Path(__file__).resolve().parents[1]
PLATFORMS=("gemini-task","antigravity","codex","portable")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")


def checksum(root, files):
    return "".join(f"{digest(p)}  {p.relative_to(root).as_posix()}\n" for p in sorted(files))


def build(root, platform, version, revision):
    args=[sys.executable,str(ROOT/"scripts/package_skill.py"),"--platform",platform,
          "--layout","plugin","--bundle-invariants","--output-dir",str(root)]
    if platform=="antigravity":
        subprocess.run(args+["--all","--exclude","compact"],check=True,cwd=ROOT)
        subprocess.run(args+["--skill","compact","--rename","handoff-compact"],check=True,cwd=ROOT)
    else:
        subprocess.run(args+["--all"],check=True,cwd=ROOT)
    description="Portable engineering, visualization, QA and orchestration skills."
    if platform in ("portable","codex"):
        write_json(root/".codex-plugin/plugin.json",{"name":"ariz31-skills","version":version,
                   "description":description,"repository":"https://github.com/ariz31/skills","skills":"./skills/"})
    if platform in ("portable","antigravity"):
        write_json(root/".antigravity-plugin/plugin.json",{"$schema":"https://antigravity.google/schemas/v1/plugin.json",
                   "name":"ariz31-skills","displayName":"Ariz31 Skills","version":version,"description":description})
    (root/"README.md").write_text("# Ariz31 Skills\n\nSource: "+revision+"\n\n"
        +"Use the host's documented local plugin installation. Verify SHA256SUMS.txt before installation.\n"
        +"Antigravity-only: /handoff-compact. Shared portable tree: explicitly mention the compact skill; native /compact is reserved.\n",
        encoding="utf-8",newline="\n")
    files=sorted(p for p in root.rglob("*") if p.is_file())
    write_json(root/"BUNDLE_MANIFEST.json",{"schema_version":1,"source_commit":revision,"source_tag":"v"+version,
        "registry_version":version,"platform":platform,
        "files":{p.relative_to(root).as_posix():"sha256:"+digest(p) for p in files}})
    files.append(root/"BUNDLE_MANIFEST.json")
    (root/"SHA256SUMS.txt").write_text(checksum(root,files),encoding="utf-8",newline="\n")


def zip_tree(root, archive):
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(root.rglob("*")):
            if not p.is_file(): continue
            name=p.relative_to(root).as_posix()
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,required=True)
    parser.add_argument("--tag",required=True)
    args=parser.parse_args()
    registry=json.loads((ROOT/"registry.json").read_text(encoding="utf-8"))
    version=registry["version"]
    if args.tag!="v"+version: parser.error("tag must match registry version")
    revision=source_revision(ROOT)
    if not revision or revision.endswith("-dirty"): parser.error("clean pinned git revision required")
    if validate(ROOT,registry,trigger_file=ROOT/"evaluations/triggers.json")["errors"]:
        parser.error("registry validation failed")
    out=args.output_dir.resolve()
    if out==ROOT or out.is_relative_to(ROOT) or ROOT.is_relative_to(out): parser.error("use a fresh external output directory")
    if out.exists(): parser.error("output directory must not exist")
    out.mkdir(parents=True)
    assets=out/"assets"; assets.mkdir()
    with tempfile.TemporaryDirectory(dir=out) as td:
        for platform in PLATFORMS:
            root=out/"dist" if platform=="portable" else Path(td)/platform
            build(root,platform,version,revision)
            archive=assets/f"ariz31-skills-v{version}-{platform}.zip"
            zip_tree(root,archive)
            repeat=Path(td)/"repeat.zip"
            repeat_root=Path(td)/(platform+"-repeat")
            build(repeat_root,platform,version,revision)
            zip_tree(repeat_root,repeat)
            if archive.read_bytes()!=repeat.read_bytes(): raise ValueError("non-deterministic ZIP")
            repeat.unlink()
    (assets/"SHA256SUMS.txt").write_text(checksum(assets,assets.glob("*.zip")),encoding="utf-8",newline="\n")


if __name__=="__main__":
    main()
