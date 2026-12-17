#!/usr/bin/env python3
"""Build deterministic cross-host distribution trees and release ZIPs."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile

from package_skill import source_revision, stage_skills
from validate_registry import validate, dependency_order, is_chatgpt_only

ROOT=Path(__file__).resolve().parents[1]
PLATFORMS=("gemini-task","antigravity","codex","portable")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")


def checksum(root, files):
    return "".join(f"{digest(p)}  {p.relative_to(root).as_posix()}\n" for p in sorted(files))


def build(root, platform, version, revision, pack=None, *, registry):
    skills = {s["id"]: s for s in registry["skills"]}
    selected = registry["packs"][pack]["skills"] if pack else [k for k,s in skills.items() if s["status"]=="active" and not is_chatgpt_only(s)]
    targets = dependency_order(skills, selected)
    if any(skills[k]["status"] != "active" or is_chatgpt_only(skills[k]) for k in targets):
        raise ValueError("distribution cannot include inactive or live-only skills")
    stage_skills(ROOT, registry, targets, platform=platform,
                 output_dir=root, layout="plugin", bundle_invariants=True, revision=revision)
    plugin_id = "ariz31-skills" + ("-" + pack if pack else "")
    description="Portable engineering, visualization, QA and orchestration skills."
    if platform in ("portable","codex"):
        write_json(root/".codex-plugin/plugin.json",{"name":plugin_id,"version":version,
                   "description":description,"repository":"https://github.com/ariz31/skills","skills":"./skills/"})
    if platform in ("portable","antigravity"):
        write_json(root/".antigravity-plugin/plugin.json",{"$schema":"https://antigravity.google/schemas/v1/plugin.json",
                   "name":plugin_id,"displayName":"Ariz31 Skills" + (" ("+pack+")" if pack else ""),"version":version,"description":description})
    (root/"README.md").write_text("# Ariz31 Skills\n\nSource: "+revision+"\n\n"
        +"Use the host's documented local plugin installation. Verify SHA256SUMS.txt before installation.\n"
        +"Explicitly mention the canonical compact skill; native /compact is reserved on Antigravity. See installation guidance for the optional collision-safe subset.\n",
        encoding="utf-8",newline="\n")
    files=sorted(p for p in root.rglob("*") if p.is_file())
    write_json(root/"BUNDLE_MANIFEST.json",{"schema_version":1,"source_commit":revision,"source_tag":"v"+version,
        "registry_version":version,"platform":platform,"pack":pack or "all",
        "files":{p.relative_to(root).as_posix():"sha256:"+digest(p) for p in files}})
    files.append(root/"BUNDLE_MANIFEST.json")
    (root/"SHA256SUMS.txt").write_text(checksum(root,files),encoding="utf-8",newline="\n")


def zip_tree(root, archive):
    paths = sorted(root.rglob("*"))
    if root.is_symlink() or any(p.is_symlink() for p in paths):
        raise ValueError("refuse symlink in distribution")
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in paths:
            if not p.is_file(): continue
            name=p.relative_to(root).as_posix()
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=(0o100755 if p.stat().st_mode & 0o111 else 0o100644)<<16
            z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,required=True)
    parser.add_argument("--tag",required=True)
    parser.add_argument("--packs",action="store_true")
    args=parser.parse_args()
    registry=json.loads((ROOT/"registry.json").read_text(encoding="utf-8"))
    version=registry["version"]
    if args.tag!="v"+version: parser.error("tag must match registry version")
    revision=source_revision(ROOT)
    if not revision or revision.endswith("-dirty"): parser.error("clean pinned git revision required")
    checked=validate(ROOT,registry,trigger_file=ROOT/"evaluations/triggers.json")
    if checked["errors"] or checked["warnings"]:
        parser.error("registry validation failed")
    out=args.output_dir.resolve()
    if out==ROOT or out.is_relative_to(ROOT) or ROOT.is_relative_to(out): parser.error("use a fresh external output directory")
    if out.exists(): parser.error("output directory must not exist")
    out.mkdir(parents=True)
    assets=out/"assets"; assets.mkdir()
    with tempfile.TemporaryDirectory(dir=out) as td:
        for platform in PLATFORMS:
            root=out/"dist" if platform=="portable" else Path(td)/platform
            build(root,platform,version,revision,registry=registry)
            archive=assets/f"ariz31-skills-v{version}-{platform}.zip"
            zip_tree(root,archive)
            repeat=Path(td)/"repeat.zip"
            repeat_root=Path(td)/(platform+"-repeat")
            build(repeat_root,platform,version,revision,registry=registry)
            zip_tree(repeat_root,repeat)
            if archive.read_bytes()!=repeat.read_bytes(): raise ValueError("non-deterministic ZIP")
            repeat.unlink()
        if args.packs:
            packs=assets/"packs"; packs.mkdir()
            for pack in sorted(registry["packs"]):
                for platform in PLATFORMS:
                    root=Path(td)/(pack+"-"+platform)
                    build(root,platform,version,revision,pack,registry=registry)
                    archive=packs/f"ariz31-skills-v{version}-{pack}-{platform}.zip"
                    zip_tree(root,archive)
                    repeat_root=Path(td)/(pack+"-"+platform+"-repeat")
                    build(repeat_root,platform,version,revision,pack,registry=registry)
                    repeat=Path(td)/"pack-repeat.zip"
                    zip_tree(repeat_root,repeat)
                    if archive.read_bytes()!=repeat.read_bytes(): raise ValueError("non-deterministic pack ZIP")
            (packs/"SHA256SUMS.txt").write_text(checksum(packs,packs.glob("*.zip")),encoding="utf-8",newline="\n")
    (assets/"SHA256SUMS.txt").write_text(checksum(assets,assets.glob("*.zip")),encoding="utf-8",newline="\n")


if __name__=="__main__":
    main()
