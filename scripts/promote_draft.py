#!/usr/bin/env python3
"""Validate and transactionally promote one local draft skill; never push Git."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import stat
import sys
import tempfile

sys.dont_write_bytecode = True
from package_skill import render_openai_yaml
from validate_registry import ID, SEMVER, validate, visible_inline_targets

CAP = 6400
COORDINATORS = ("ultra", "ultra-max", "super-ultra-mega-max")
MATRIX = Path("platforms/gemini-task.md")


def local_path(root, value):
    path = Path(value)
    if path.is_absolute() and path.is_relative_to(root):
        path = path.relative_to(root)
    if path.is_absolute() or ".." in path.parts or not path.parts or ".git" in path.parts:
        raise ValueError(f"path must stay inside checkout: {value}")
    current = root
    for part in path.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError(f"symlink not permitted: {current}")
    return path


def inventory(path):
    result = {}
    for item in sorted(path.rglob("*")):
        if item.is_symlink() or not (item.is_file() or item.is_dir()):
            raise ValueError(f"unsupported draft entry: {item}")
        mode = stat.S_IMODE(item.stat().st_mode)
        result[str(item.relative_to(path))] = (mode, hashlib.sha256(item.read_bytes()).hexdigest() if item.is_file() else None)
    return result


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def check(root, registry, cap):
    result = validate(root, registry, trigger_file=root / "evaluations/triggers.json")
    count = result["codex_catalog_chars"]
    if count > cap:
        raise ValueError(f"projected Codex catalog {count}/{cap} chars; {count-cap} chars over budget")
    findings = result["errors"] + result["warnings"]
    if findings:
        raise ValueError("strict registry validation failed: " + "; ".join(str(x) for x in findings))
    return count


def prepare(root, stage, args, registry_path):
    data = json.loads((stage / registry_path).read_text(encoding="utf-8"))
    entries = {entry["id"]: entry for entry in data["skills"]}
    skill = entries.get(args.id)
    if not skill or skill["status"] != "draft":
        raise ValueError(f"not a registered draft: {args.id}")
    if args.version and not SEMVER.fullmatch(args.version):
        raise ValueError("--version requires X.Y.Z")
    source_file = local_path(root, skill["path"])
    source = source_file.parent
    if source_file.name != "SKILL.md" or source.parts[0] != "drafts" or source.name != args.id or not (root / source_file).is_file():
        raise ValueError("expected a registered draft directory with SKILL.md")
    original_inventory = inventory(root / source)
    destination = local_path(root, "skills/" + skill["category"] + "/" + skill["subcategory"] + "/" + args.id)
    if args.target_dir and local_path(root, args.target_dir) != destination:
        raise ValueError(f"--target-dir must be canonical: {destination}")
    if (root / destination).exists():
        raise ValueError(f"destination already exists: {destination}")
    if any(pack not in data["packs"] for pack in args.pack):
        raise ValueError("unknown distribution pack")

    (stage / destination).parent.mkdir(parents=True, exist_ok=True)
    (stage / source).rename(stage / destination)
    draft_prefix = source.as_posix() + "/"
    final_prefix = destination.as_posix() + "/"

    def rebase(value):
        if not value.startswith(draft_prefix):
            raise ValueError(f"draft asset outside its package: {value}")
        return final_prefix + value[len(draft_prefix):]

    skill["path"] = rebase(skill["path"])
    for key in ("references", "scripts"):
        if key in skill:
            skill[key] = [rebase(value) for value in skill[key]]
    skill["adapters"] = {key: rebase(value) for key, value in skill["adapters"].items()}
    skill["status"] = "active"
    if args.version:
        skill["version"] = args.version
    package = stage / destination
    scenarios = package / "evaluations/SCENARIOS.md"
    if not scenarios.exists():
        scenarios.parent.mkdir(exist_ok=True)
        scenarios.write_text("# Evaluation scenarios\n\nSpecifications, not executed results.\n\n"
                             f"| Input | Expected behavior |\n|---|---|\n| Explicit command `@{args.id}` with supported inputs | "
                             "Follow the published workflow and report missing or unverified evidence. |\n", encoding="utf-8")
    if "codex" in skill["platforms"] or "codex" in skill:
        codex = skill.setdefault("codex", {})
        codex.setdefault("display_name", skill["name"][:64])
        description = skill["description"]
        codex.setdefault("short_description", description if len(description) <= 64 else description[:61].rstrip() + "...")
        codex.setdefault("allow_implicit_invocation", False)
        if "openai_yaml" in codex:
            if rebase(codex["openai_yaml"]) != final_prefix + "agents/openai.yaml":
                raise ValueError("noncanonical draft OpenAI metadata path")
        codex["openai_yaml"] = final_prefix + "agents/openai.yaml"
        target = package / "agents/openai.yaml"
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(render_openai_yaml(skill, args.id))

    matrix_changed = "gemini-task" in skill["platforms"]
    if matrix_changed:
        adapter = skill["adapters"].setdefault("gemini-task", final_prefix + "adapters/gemini-task.md")
        adapter_path = stage / adapter
        if not adapter_path.exists():
            adapter_path.parent.mkdir(exist_ok=True)
            adapter_path.write_text("# Gemini Task adapter\n\nInspect available tools before using the skill. "
                                    "Without a required capability, report the gap and use the documented fallback.\n", encoding="utf-8")
        matrix = stage / MATRIX
        contents = matrix.read_text(encoding="utf-8")
        delimiter = "|---|---|---|---|"
        if contents.count(delimiter) != 1 or any(line.startswith(f"| `{args.id}` |") for line in contents.splitlines()):
            raise ValueError("ambiguous Gemini Task matrix")
        row = f"| `{args.id}` | [adapter](../{adapter}) | Use available authorized tools | Report unavailable checks |"
        matrix.write_text(contents.replace(delimiter, delimiter + "\n" + row, 1), encoding="utf-8")

    # Activation exposes standard documents; draft source files stay immutable.
    target_skill = stage / skill["path"]
    canonical = target_skill.read_text(encoding="utf-8")
    linked = visible_inline_targets(canonical)
    standard_docs = [("Evaluation scenarios", "evaluations/SCENARIOS.md")]
    for host, path in sorted(skill["adapters"].items()):
        standard_docs.append((f"{host} adapter", Path(path).relative_to(destination).as_posix()))
    additions = [f"- [{label}]({relative})" for label, relative in standard_docs if relative not in linked]
    if additions:
        target_skill.write_text(canonical.rstrip() + "\n\n" + "\n".join(additions) + "\n", encoding="utf-8")

    policies = data["policies"]
    if args.pack_exempt:
        policies.setdefault("pack_exempt", []).append(args.id)
    for pack in dict.fromkeys(args.pack):
        data["packs"][pack]["skills"].append(args.id)
    # A promoted skill now supplies its contract in the active distribution only.
    policies.setdefault("shared_contracts", {})
    draft_contracts = policies.get("draft_shared_contracts", {})
    for contract, consumers in list(draft_contracts.items()):
        if args.id in consumers:
            policies["shared_contracts"].setdefault(contract, []).append(args.id)
            remaining = [value for value in consumers if value != args.id]
            if any(entries[value]["status"] == "draft" for value in remaining):
                draft_contracts[contract] = remaining
            else:
                del draft_contracts[contract]
    coordinator_context = policies.setdefault("contextual_composition", {})
    for name in COORDINATORS:
        coordinator = entries.get(name)
        if coordinator and coordinator["status"] == "active" and args.id not in coordinator["required_dependencies"] + coordinator["optional_dependencies"]:
            coordinator["optional_dependencies"].append(args.id)
            coordinator_context.setdefault(name, []).append(args.id)
    write_json(stage / registry_path, data)
    count = check(stage, data, args.max_catalog_chars)
    return source, destination, original_inventory, matrix_changed, count, data


def publish(root, stage, registry_path, plan, original):
    source, target, before, matrix_changed, _, data = plan
    journal = root / ".draft-promotion-journal"
    journal.mkdir(mode=0o700)
    destination = root / target
    changed = []
    created_parents = []
    moved = installed = False
    files = [registry_path] + ([MATRIX] if matrix_changed else [])
    try:
        for relative in (source, target, *files):
            local_path(root, relative)
        if inventory(root / source) != before or destination.exists() or destination.is_symlink():
            raise ValueError("checkout changed during preparation")
        for relative in files:
            if (root / relative).read_bytes() != original[relative]:
                raise ValueError(f"checkout changed during preparation: {relative}")
        write_json(journal / "journal.json", {"source": str(source), "target": str(target),
                   "files": [str(path) for path in files]})
        for index, relative in enumerate(files):
            shutil.copy2(root / relative, journal / f"before-{index}")
            shutil.copy2(stage / relative, journal / f"after-{index}")
            (journal / f"after-{index}").chmod(stat.S_IMODE((root / relative).stat().st_mode))
        candidate = journal / "candidate"
        shutil.copytree(stage / target, candidate)
        for name, (mode, _) in reversed(list(before.items())):
            (candidate / name).chmod(mode)
        candidate.chmod(stat.S_IMODE((root / source).stat().st_mode))
        for parent in reversed(destination.parents):
            if parent.is_relative_to(root) and not parent.exists():
                parent.mkdir()
                created_parents.append(parent)
        (root / source).rename(journal / "draft")
        moved = True
        (journal / "candidate").rename(destination)
        installed = True
        for index, relative in enumerate(files):
            (journal / f"after-{index}").replace(root / relative)
            changed.append((index, relative))
        check(root, data, CAP)
    except BaseException:
        try:
            for index, relative in reversed(changed):
                (journal / f"before-{index}").replace(root / relative)
            if installed:
                destination.rename(journal / "candidate")
            if moved:
                (journal / "draft").rename(root / source)
            for parent in reversed(created_parents):
                parent.rmdir()
        except OSError as error:
            raise RuntimeError(f"rollback failed; backups retained in {journal}: {error}") from error
        shutil.rmtree(journal)
        raise
    else:
        shutil.rmtree(journal)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True)
    parser.add_argument("--pack", action="append", default=[])
    parser.add_argument("--pack-exempt", action="store_true")
    parser.add_argument("--version")
    parser.add_argument("--target-dir")
    parser.add_argument("--max-catalog-chars", type=int, default=CAP)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--registry", default="registry.json")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    if not ID.fullmatch(args.id) or bool(args.pack) == args.pack_exempt:
        parser.error("expected valid --id and exactly one of --pack or --pack-exempt")
    if not 0 < args.max_catalog_chars <= CAP:
        parser.error(f"catalog limit must be between 1 and {CAP}")
    root = args.root.resolve()
    try:
        registry = local_path(root, args.registry)
        local_path(root, MATRIX)
        original = {p: (root / p).read_bytes() for p in (registry, MATRIX)}
        with tempfile.TemporaryDirectory(prefix="draft-promotion-") as tmp:
            stage = Path(tmp) / "stage"
            shutil.copytree(root, stage, symlinks=True, ignore=shutil.ignore_patterns(".git", "__pycache__", ".draft-promotion-journal"),
                            copy_function=shutil.copyfile)
            for directory in [stage, *(p for p in stage.rglob("*") if p.is_dir() and not p.is_symlink())]:
                directory.chmod(directory.stat().st_mode | stat.S_IWUSR)
            for file in stage.rglob("*"):
                if file.is_file() and not file.is_symlink():
                    file.chmod(stat.S_IMODE((root / file.relative_to(stage)).stat().st_mode) | stat.S_IWUSR)
            plan = prepare(root, stage, args, registry)
            if not args.dry_run:
                publish(root, stage, registry, plan, original)
            result = {"status": "pass", "dry_run": args.dry_run, "id": args.id,
                      "source": str(plan[0]), "target": str(plan[1]), "codex_catalog_chars": plan[4], "catalog_cap": args.max_catalog_chars}
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as error:
        result = {"status": "fail", "error": str(error)}
    if args.format == "json":
        print(json.dumps(result))
    elif result["status"] == "fail":
        print(result["error"], file=sys.stderr)
    else:
        print(f"{'Would promote' if args.dry_run else 'Promoted'} {args.id}: {result['source']} -> {result['target']}; "
              f"Codex catalog {result['codex_catalog_chars']}/{result['catalog_cap']} chars")
    return int(result["status"] == "fail")


if __name__ == "__main__":
    raise SystemExit(main())
