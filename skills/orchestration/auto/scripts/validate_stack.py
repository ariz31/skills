#!/usr/bin/env python3
"""Validate an ordered Auto stack without loading skills or writing files."""
import argparse
import json
from pathlib import Path

INTAKE = ("ask", "interview", "intent", "plan")
OWNERS = ("fast", "minima", "delegate", "max", "ultra", "megacook",
          "ultra-max", "super-ultra-mega-max")
MODIFIERS = ("review", "live-browser-qa", "improve", "persist", "infinite",
             "minimalist-ui", "pr-audit", "concise")
DOMAINS = (
    "3d", "2d", "android", "animate", "architecture-interior",
    "architecture-walkthrough", "audio", "bim", "cad", "estimate", "render",
    "structural", "sim", "debug", "analyze", "count", "handout", "infographic",
    "how-it-works", "mcq", "msdeck", "process", "zip-present", "workbook",
    "lit-review", "manuscript", "promote", "create-skill",
)
HOSTS = {"delegate", "max", "ultra", "ultra-max", "super-ultra-mega-max", "persist", "improve"}
ROLES = ("intake", "orchestrator", "domain", "verification")


def role(skill):
    for name, group in zip(ROLES, (INTAKE, OWNERS, DOMAINS, MODIFIERS)):
        if skill in group:
            return name
    return "domain"


def read_catalog(path=None, platform=None):
    if path is None:
        path = next((root / "registry.json" for root in Path(__file__).resolve().parents
                     if (root / "registry.json").is_file()), None)
    if path is None:
        if platform is not None and platform not in {
            "gemini-chat", "gemini-task", "chatgpt-chat", "chatgpt-work", "antigravity", "codex"
        }:
            raise ValueError("unknown portable platform")
        # Portable plans have a limited baseline, not evidence of installed skills.
        return set(INTAKE + OWNERS + MODIFIERS + DOMAINS), "portable-baseline"
    registry = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(registry, dict) or not isinstance(registry.get("skills"), list):
        raise ValueError("expected a registry object with a skills list")
    return {
        s["id"] for s in registry["skills"]
        if s.get("status") == "active" and (platform is None or platform in s.get("platforms", ()))
    }, "registry"


def validate(stack, pins, mode, available):
    stack, pins = list(stack), list(pins)
    selected = set(stack)
    groups = [role(s) for s in stack]
    owners = selected.intersection(OWNERS)
    errors = []
    if len(stack) < 3 or (len(stack) > 6 and (len(pins) <= 6 or selected != set(pins))):
        errors.append("select 3–6 skills unless more than six are expressly pinned")
    if len(stack) != len(selected) or len(pins) != len(set(pins)):
        errors.append("duplicate skill or pin")
    if not set(pins) <= selected:
        errors.append("a user pin was dropped")
    if "auto" in selected or selected - available:
        errors.append("unavailable or recursive skill: " + ", ".join(sorted((selected - available) | (selected & {"auto"}))))
    if groups != sorted(groups, key=ROLES.index):
        errors.append("roles must be ordered intake → orchestrator → domain → verification")
    if len(owners) != 1 or len(set(groups)) < 3 or "domain" not in groups:
        errors.append("one orchestrator, a domain, and at least three roles are required")
    if len((selected - set(pins)).intersection(MODIFIERS)) > 2:
        errors.append("at most two unpinned verification/modifier skills")
    if "minima" in selected and selected.intersection({"persist", "improve", "infinite", "review", "live-browser-qa", "pr-audit"}):
        errors.append("minima conflicts with audited or repeated workflows")
    if "infinite" in selected and not selected.intersection(HOSTS):
        errors.append("infinite needs a supported host")
    if "promote" in selected and (
        any(role(s) == "domain" and s != "promote" for s in selected)
        or selected.intersection({"infinite", "persist", "improve"})
    ):
        errors.append("promote is read-only; no other builder or continuation workflow may run")
    if mode == "fast" and (owners - {"fast", "minima"} - set(pins)
                           or (selected - set(pins)).intersection({"persist", "improve", "infinite"})):
        errors.append("fast mode excludes unpinned heavy owners and audit loops")
    return errors


def cli():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("skills", nargs="*")
    p.add_argument("--stack", nargs="+", help="Ordered IDs (space- or comma-separated)")
    p.add_argument("--pin", action="append", default=[])
    p.add_argument("--mode", choices=("sota", "fast"), default="sota")
    p.add_argument("--catalog", type=Path)
    p.add_argument("--platform")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if a.skills and a.stack:
        p.error("use positional skills or --stack, not both")
    split = lambda xs: [v.strip().lower().lstrip("@/$") for x in xs for v in x.split(",") if v.strip()]
    try:
        available, source = read_catalog(a.catalog, a.platform)
        stack = split(a.stack or a.skills)
        errors = validate(stack, split(a.pin), a.mode, available)
        result = {"valid": not errors, "stack": stack, "errors": errors, "catalog": source}
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        result = {"valid": False, "errors": [str(exc)]}
    print(json.dumps(result, ensure_ascii=False) if a.json else
          ("PASS" if result["valid"] else "FAIL: " + "; ".join(result["errors"])))
    return 0 if result["valid"] else 2


if __name__ == "__main__":
    raise SystemExit(cli())
