#!/usr/bin/env python3
"""Build deterministic standalone skill directories or ZIP archives."""
import argparse
import hashlib
import json
import posixpath
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

from urllib.parse import unquote
from validate_registry import GEMINI_DISALLOWED_SUFFIXES, ID, frontmatter, resolve_path, validate, prose, parse_openai_yaml, dependency_order, is_chatgpt_only


SUPPORTED_PLATFORMS = ("gemini-task", "chatgpt-work", "antigravity", "codex", "portable")
STANDALONE = {"gemini-task", "antigravity", "codex"}
OPENAI = {"codex", "portable"}



def render_openai_yaml(s, target):
    meta = s.get("codex", {})
    display = meta.get("display_name", s["name"]) if target == s["id"] else target
    short = meta.get("short_description", s["description"])
    short = short if len(short) <= 64 else short[:61].rstrip() + "..."
    lines = ["interface:",
             "  display_name: " + json.dumps(display, ensure_ascii=False),
             "  short_description: " + json.dumps(short, ensure_ascii=False)]
    if meta.get("default_prompt"):
        prompt = re.sub(r"(?<![\w-])([$/@])" + re.escape(s["id"]) + r"(?![\w-])",
                        lambda m: m.group(1) + target, meta["default_prompt"])
        if len(prompt)>240: raise ValueError("renamed default prompt exceeds 240 characters")
        lines.append("  default_prompt: " + json.dumps(prompt, ensure_ascii=False))
    lines.extend(["policy:", "  allow_implicit_invocation: " +
                  ("true" if (s["status"] != "draft" and meta.get("allow_implicit_invocation", True)) else "false")])
    return ("\n".join(lines) + "\n").encode("utf-8")


def source_revision(root):
    try:
        revision = subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True,stderr=subprocess.DEVNULL).strip()
        if subprocess.check_output(["git","status","--porcelain","--untracked-files=no"],cwd=root,text=True).strip():
            return revision + "-dirty"
        return revision
    except (OSError,subprocess.CalledProcessError):
        return None


def _fenced_segments(text):
    """Yield (is_fenced, text) without modifying line endings."""
    fence = None
    current = []
    for line in text.splitlines(keepends=True):
        m = re.match(r"^\s{0,3}(\x60{3,}|~{3,})(.*)$", line.rstrip("\r\n"))
        if fence is None and m:
            if current:
                yield False, "".join(current)
            current = [line]
            fence = m.group(1)
        elif fence is not None:
            current.append(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not m.group(2).strip():
                yield True, "".join(current)
                current = []
                fence = None
        else:
            current.append(line)
    if current:
        yield fence is not None, "".join(current)


def package_files(root, s, target, platform, bundle, include_evals, emit_openai_yaml=False, shared_contracts=None):
    shared_contracts = shared_contracts or {}
    directory=resolve_path(root,s["path"]).parent
    files={}
    def add(path, dest=None):
        src=resolve_path(root,path)
        if not src.is_relative_to(directory) and path not in {"docs/INVARIANTS.md", *shared_contracts}:
            raise ValueError("file escapes skill package: "+path)
        dest=dest or src.relative_to(directory).as_posix()
        if dest in files: raise ValueError("duplicate destination "+dest)
        files[dest]=src.read_bytes()
    add(s["path"])
    if target!=s["id"]:
        body=files["SKILL.md"].decode("utf-8")
        body,n=re.subn(r"(?m)^name:\s*[^\n]+$", "name: "+target, body,count=1)
        if n!=1 or frontmatter(body).get("name")!=target:
            raise ValueError("cannot rename frontmatter")
        files["SKILL.md"]=body.encode()
    for path in s["references"] + s.get("scripts", []): add(path)
    for contract, consumers in sorted(shared_contracts.items()):
        if s["id"] in consumers:
            add(contract, "references/" + Path(contract).name)
    for key,path in sorted(s["adapters"].items()):
        if platform=="portable" or platform==key: add(path)
    if bundle:
        add("docs/INVARIANTS.md","references/invariants.md")
        # Link the offline copy from the installed skill without changing canonical content.
        body=files["SKILL.md"].decode("utf-8")
        body=body.replace("\r\n","\n")
        end=body.index("\n---\n",3)+4
        body=body[:end]+"\n\nApply the bundled [library invariants](references/invariants.md)."+body[end:]
        files["SKILL.md"]=body.encode("utf-8")
    if emit_openai_yaml and (s["status"] != "draft" or s.get("codex")):
        static = s.get("codex", {}).get("openai_yaml")
        disk = directory/"agents/openai.yaml"
        if not static and disk.is_file(): static=str(disk.relative_to(root))
        if target == s["id"] and static:
            add(static, "agents/openai.yaml")
        else:
            files["agents/openai.yaml"] = render_openai_yaml(s, target)
    scenario = directory/"evaluations/SCENARIOS.md"
    if include_evals and (s["status"] != "draft" or scenario.exists()):
        add(str(scenario.relative_to(root)))
    # Remove package-local links to intentionally omitted optional adapters/evaluations,
    # retaining their visible label and indicating that the resource was not bundled.
    for dest,raw in list(files.items()):
        if not dest.endswith(".md"): continue
        body=raw.decode("utf-8")
        def local_target(link):
            bare=unquote(link.split("#",1)[0].split("?",1)[0])
            if not bare or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:",bare): return None
            return posixpath.normpath(posixpath.join(posixpath.dirname(dest),bare))

        def omitted(link):
            path=local_target(link)
            if path is None or path in files: return False
            return (path.startswith(("adapters/","evaluations/")) or
                    path in ("references/invariants.md","references/INSTALLATION.md"))

        def rewrite(match):
            label, angle, bare=match.groups()
            if omitted(angle or bare):
                return label+" (not bundled; see canonical repository)"
            return match.group(0)

        # Retain visible link labels and remove definitions for omitted resources.
        ref_pattern=r"(?m)^([ \t]*)\[([^\]\n]+)\]:[ \t]*(?:<([^>\n]+)>|([^\s]+))[^\n]*$"
        missing=set()
        def rewrite_definition(match):
            _,label,angle,bare=match.groups()
            if omitted(angle or bare):
                missing.add(" ".join(label.lower().split()))
                return ""
            return match.group(0)

        segments = [(fenced, segment if fenced else re.sub(ref_pattern, rewrite_definition, segment))
                    for fenced, segment in _fenced_segments(body)]
        def rewrite_reference(match):
            label,key=match.groups()
            if " ".join((key or label).lower().split()) in missing:
                return label+" (not bundled; see canonical repository)"
            return match.group(0)
        def rewrite_segment(segment):
            segment=re.sub(r"\[([^\]\n]+)\]\[([^\]\n]*)\]",rewrite_reference,segment)
            if missing:
                segment=re.sub(r"(?<![!\[])\[([^\]\n]+)\](?![\[(])",
                    lambda m: m.group(1)+" (not bundled; see canonical repository)"
                        if " ".join(m.group(1).lower().split()) in missing else m.group(0),segment)
            return re.sub(r"\[([^\]]+)\]\((?:<([^>\n]+)>|([^)\s]+))(?:\s+[^)]*)?\)",rewrite,segment)
        body="".join(segment if fenced else rewrite_segment(segment) for fenced, segment in segments)
        # Verify remaining package-local link destinations after filtering.
        visible=prose(body)
        links=[a or b for a,b in re.findall(r"\]\((?:<([^>\n]+)>|([^)\s]+))(?:\s+[^)]*)?\)",visible)]
        links += [a or b for _,_,a,b in re.findall(ref_pattern,visible)]
        for link in links:
            target_path=local_target(link)
            if target_path is not None and target_path not in files:
                raise ValueError("broken packaged link "+dest+": "+link)
        files[dest]=body.encode("utf-8")
    return files


def stage_skills(root, registry, targets, *, platform="portable", output_dir,
                 fmt="dir", layout="flat", bundle_invariants=None, emit_openai_yaml=None,
                 include_manifest=True, include_evals=False, rename=None, dry_run=False,
                 revision=None, allow_draft=False):
    """Stage a previously validated registry without spawning another interpreter."""
    root = Path(root).resolve()
    targets = list(targets)
    if not targets or len(set(targets)) != len(targets):
        raise ValueError("targets must be nonempty and unique")
    if platform not in SUPPORTED_PLATFORMS or fmt not in ("dir", "zip") or layout not in ("flat", "plugin"):
        raise ValueError("invalid packaging options")
    if layout == "plugin" and fmt == "zip": raise ValueError("plugin layout requires dir format")
    if rename and (len(targets) != 1 or not ID.fullmatch(rename) or len(rename) > 64):
        raise ValueError("invalid rename")
    a = argparse.Namespace(platform=platform, output_dir=Path(output_dir), format=fmt,
        layout=layout, bundle_invariants=bundle_invariants, emit_openai_yaml=emit_openai_yaml,
        include_manifest=include_manifest, include_evals=include_evals, rename=rename,
        dry_run=dry_run, allow_draft=allow_draft)
    skills = {s["id"]: s for s in registry["skills"]}
    if set(targets) - skills.keys(): raise ValueError("unknown skill target")
    if allow_draft:
        draft_targets = [k for k in targets if skills[k]["status"] == "draft"]
        if len(draft_targets) != 1:
            raise ValueError("draft opt-in requires exactly one named draft skill")
        closure = dependency_order(skills, draft_targets)
        if any(k not in draft_targets and skills[k]["status"] != "active" for k in closure):
            raise ValueError("draft opt-in cannot implicitly stage an inactive dependency")
        if set(targets) - set(closure):
            raise ValueError("draft opt-in cannot include unrelated skills")
    aliases = {}
    for k, s in skills.items():
        for token in [k] + s["triggers"]:
            token = token.lower().lstrip("@/$")
            if ID.fullmatch(token): aliases.setdefault(token, set()).add(k)
    for k in targets:
        if is_chatgpt_only(skills[k]):
            raise ValueError("ChatGPT-only skill uses live invocation, not native packaging: " + k)
        if a.platform!="portable" and a.platform not in skills[k]["platforms"]:
            raise ValueError("unsupported skill platform: "+k+" / "+a.platform)
        if skills[k]["status"]!="active" and not (a.allow_draft and skills[k]["status"]=="draft"):
            raise ValueError("non-active skill: "+k)
    if allow_draft and not include_manifest:
        raise ValueError("a draft package requires its status manifest")
    if a.output_dir.is_symlink(): raise ValueError("refuse symlink output: " + str(a.output_dir))
    out=a.output_dir.resolve()
    if out == root or out.is_relative_to(root) or root.is_relative_to(out):
        raise ValueError("unsafe output path: " + str(out))
    bundle=a.bundle_invariants if a.bundle_invariants is not None else a.platform in STANDALONE
    emit=a.emit_openai_yaml if a.emit_openai_yaml is not None else a.platform in OPENAI
    stage_root=out/"skills" if a.layout=="plugin" else out
    if stage_root.is_symlink(): raise ValueError("refuse symlink plugin stage root")
    if revision is None: revision=source_revision(root)
    summary=[]
    for k in targets:
        s=skills[k]; target=a.rename or k
        if a.rename and target!=k and ((target in skills) or (aliases.get(target,set())-{k})):
            raise ValueError("rename collides with registered skill or alias: "+target)
        stage=stage_root/target
        archive=out/f"{target}-v{s['version']}.zip"
        # Never overwrite source paths or an ancestor of the repository.
        for dest in (stage,archive):
            resolved = dest.resolve()
            if resolved == root or resolved.is_relative_to(root) or root.is_relative_to(resolved):
                raise ValueError("unsafe output path: "+str(dest))
            if dest.is_symlink(): raise ValueError("refuse symlink output: "+str(dest))
        policies = registry.get("policies", {})
        contracts = dict(policies.get("shared_contracts", {}))
        if s["status"] == "draft":
            for path, consumers in policies.get("draft_shared_contracts", {}).items():
                contracts[path] = sorted(set(contracts.get(path, [])) | set(consumers))
        files=package_files(root,s,target,a.platform,bundle,a.include_evals,emit,contracts)
        if a.platform in ("gemini-task", "portable") or "gemini-task" in s["platforms"]:
            bad = sorted(name for name in files if Path(name).suffix.lower() in GEMINI_DISALLOWED_SUFFIXES)
            if bad:
                raise ValueError(f"Gemini-disallowed file extension(s) in {k}: {', '.join(bad)}")
        directory=resolve_path(root,s["path"]).parent
        script_dests={resolve_path(root,path).relative_to(directory).as_posix() for path in s.get("scripts",[])}
        manifest={"schema_version":1,"id":target,"name":s["name"],"version":s["version"],
                  "platform":a.platform,"source_repo":registry["library"],"source_commit":revision,
                  "layout":a.layout,"bundled_invariants":bundle,"openai_yaml":"agents/openai.yaml" in files,
                  "required_dependencies":s["required_dependencies"],"optional_dependencies":s["optional_dependencies"],
                  "files":{name:"sha256:"+hashlib.sha256(raw).hexdigest() for name,raw in sorted(files.items())}}
        if target!=k: manifest["source_id"]=k
        if s["status"] == "draft":
            manifest.update(status="draft", is_draft=True, allow_implicit_invocation=False)
        if emit and "agents/openai.yaml" in files:
            implicit = parse_openai_yaml(files["agents/openai.yaml"].decode("utf-8"))["policy"]["allow_implicit_invocation"]
            if s["status"] == "draft" and implicit is not False:
                raise ValueError("draft metadata must disable implicit invocation")
            manifest["allow_implicit_invocation"] = implicit
        if a.include_manifest:
            files["PACKAGE_MANIFEST.json"]=(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode()
        dest=archive if a.format=="zip" else stage
        if not a.dry_run:
            parent=stage_root if a.format=="dir" else out
            parent.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".skill-stage-",dir=parent) as tmp:
                temp=Path(tmp)
                if a.format=="zip":
                    candidate=temp/archive.name
                    with zipfile.ZipFile(candidate,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
                        for name,raw in sorted(files.items()):
                            info=zipfile.ZipInfo(target+"/"+name,date_time=(1980,1,1,0,0,0))
                            info.compress_type=zipfile.ZIP_DEFLATED
                            info.create_system=3
                            info.external_attr=(0o100755 if name in script_dests else 0o100644)<<16
                            z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
                    candidate.replace(archive)
                else:
                    candidate=temp/target; candidate.mkdir()
                    for name,raw in sorted(files.items()):
                        f=candidate/name; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(raw)
                        if name in script_dests: f.chmod(0o755)
                    if stage.exists():
                        existing_manifest=stage/"PACKAGE_MANIFEST.json"
                        if not stage.is_dir() or not existing_manifest.is_file() or existing_manifest.is_symlink():
                            raise ValueError("refusing to replace non-package directory: "+str(stage))
                        previous=json.loads(existing_manifest.read_text(encoding="utf-8"))
                        if (previous.get("id")!=target or previous.get("source_repo")!=registry["library"]
                                or previous.get("source_id",target)!=k):
                            raise ValueError("refusing to replace foreign package: "+str(stage))
                        # Check managed contents before deleting. Preserve local changes and added files.
                        expected=previous.get("files")
                        if not isinstance(expected,dict): raise ValueError("invalid existing package manifest")
                        actual={f.relative_to(stage).as_posix() for f in stage.rglob("*") if f.is_file()}
                        if actual!=set(expected)|{"PACKAGE_MANIFEST.json"} or any(f.is_symlink() for f in stage.rglob("*")):
                            raise ValueError("refusing to replace locally modified package: "+str(stage))
                        for name,checksum in expected.items():
                            f=stage/name
                            if not f.resolve().is_relative_to(stage.resolve()) or "sha256:"+hashlib.sha256(f.read_bytes()).hexdigest()!=checksum:
                                raise ValueError("refusing to replace locally modified package: "+str(stage))
                        backup=temp/"previous"
                        stage.replace(backup)
                        try: candidate.replace(stage)
                        except OSError:
                            backup.replace(stage)
                            raise
                    else:
                        candidate.replace(stage)
        summary.append({"id":target,"version":s["version"],"path":str(dest),"required_dependencies":s["required_dependencies"],"files":sorted(files)})
    return summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument("--skill",action="append")
    group.add_argument("--all",action="store_true")
    group.add_argument("--pack")
    p.add_argument("--registry",type=Path,default=Path("registry.json"))
    p.add_argument("--output-dir",type=Path,default=Path(tempfile.gettempdir()) / "ariz31_staged")
    p.add_argument("--format",choices=("dir","zip"),default="dir")
    p.add_argument("--platform",choices=SUPPORTED_PLATFORMS,default="portable")
    p.add_argument("--rename")
    p.add_argument("--exclude",action="append",default=[])
    p.add_argument("--layout",choices=("flat","plugin"),default="flat")
    p.add_argument("--emit-openai-yaml",action=argparse.BooleanOptionalAction,default=None)
    p.add_argument("--include-manifest",action=argparse.BooleanOptionalAction,default=True)
    p.add_argument("--bundle-invariants",action=argparse.BooleanOptionalAction,default=None)
    p.add_argument("--include-evals",action="store_true")
    p.add_argument("--include-drafts", "--allow-draft", dest="allow_draft", action="store_true")
    p.add_argument("--dry-run",action="store_true")
    a=p.parse_args()
    if a.allow_draft and (not a.skill or len(a.skill) != 1):
        p.error("--include-drafts requires a single --skill; incompatible with --all or --pack")
    if a.rename and (a.all or a.pack or not a.skill or len(a.skill)!=1 or not ID.fullmatch(a.rename)):
        p.error("--rename requires a single --skill and lowercase kebab-case name")
    if a.exclude and not (a.all or a.pack): p.error("--exclude requires --all or --pack")
    if a.layout=="plugin" and a.format=="zip": p.error("plugin layout requires dir format")
    if a.rename and len(a.rename)>64: p.error("rename exceeds 64 characters")
    registry_path=a.registry.resolve()
    root=registry_path.parent
    try:
        registry=json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError,ValueError) as exc:
        print(str(exc),file=sys.stderr); return 2
    checked=validate(root,registry)
    if checked["errors"]:
        print(json.dumps(checked,indent=2),file=sys.stderr); return 1
    skills={s["id"]:s for s in registry["skills"]}
    aliases={}
    for k,s in skills.items():
        if s["status"] != "active":
            continue
        for token in [k]+s["triggers"]:
            token=token.lower().lstrip("@/$")
            if ID.fullmatch(token):
                aliases.setdefault(token,set()).add(k)
    try:
        targets=[]
        if a.all or a.pack:
            excluded=set()
            for token in a.exclude:
                key=token.lower().lstrip("@/$")
                options={key} if key in skills else aliases.get(key,set())
                if len(options)!=1: raise ValueError("unknown or ambiguous excluded skill: "+token)
                excluded.update(options)
            packs = registry.get("packs", {})
            if a.pack and a.pack not in packs: raise ValueError("unknown pack: " + a.pack)
            selected = list(packs[a.pack]["skills"]) if a.pack else [k for k,s in skills.items() if s["status"]=="active" and not is_chatgpt_only(s)]
            targets = [k for k in dependency_order(skills, selected) if k not in excluded]
            if not targets: raise ValueError("no active skills remain")
            missing=set(dependency_order(skills,targets))-set(targets)
            if missing: raise ValueError("excluded required dependencies: "+", ".join(sorted(missing)))
        else:
            for token in a.skill:
                normalized=token.lower().lstrip("@/$")
                options={normalized} if normalized in skills else (set() if a.allow_draft else aliases.get(normalized,set()))
                if len(options)!=1: raise ValueError("unknown or ambiguous skill: "+token)
                k=next(iter(options))
                if k not in targets: targets.append(k)
        summary=stage_skills(root, registry, targets, platform=a.platform, output_dir=a.output_dir,
            fmt=a.format, layout=a.layout, bundle_invariants=a.bundle_invariants,
            emit_openai_yaml=a.emit_openai_yaml, include_manifest=a.include_manifest,
            include_evals=a.include_evals, rename=a.rename, dry_run=a.dry_run, allow_draft=a.allow_draft)
        print(json.dumps({"dry_run":a.dry_run,"packages":summary},indent=2))
        return 0
    except ValueError as exc:
        print(str(exc),file=sys.stderr); return 1
    except OSError as exc:
        print(str(exc),file=sys.stderr); return 2


if __name__=="__main__":
    sys.exit(main())
