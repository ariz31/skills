#!/usr/bin/env python3
"""Recommend an Auto stack without running skills or modifying the catalog."""
import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from validate_stack import INTAKE, MODIFIERS, OWNERS, ROLES, read_catalog, role, validate

CUES = {
    "android": r"\bandroid\b|\bapk\b",
    "architecture-interior": r"\binterior\b|\broom layout\b",
    "architecture-walkthrough": r"\bwalkthrough\b",
    "bim": r"\bbim\b|\brebar clash\b",
    "structural": r"\bstructural\b|\bseismic\b",
    "estimate": r"\bconstruction estimat\w*\b|\bbill of materials\b",
    "3d": r"\b3d\b|\bthree\.js\b|\bwebgl\b|\bthreejs\b",
    "2d": r"\b2d\b|\bsvg schematic\b",
    "cad": r"\bcad\b|\bdxf\b",
    "animate": r"\banimat\w*\b",
    "sim": r"\bsimulat\w*\b",
    "render": r"\bphotorealistic\b|\brender capture\b",
    "workbook": r"\bworkbook\b",
    "msdeck": r"\bslide deck\b|\bslides\b|\bpresentation\b",
    "handout": r"\bhandout\b|\blesson\b",
    "mcq": r"\bmcq\b|\bmultiple.choice\b",
    "infographic": r"\binfographic\b",
    "lit-review": r"\bliterature review\b",
    "manuscript": r"\bmanuscript\b",
    "analyze": r"\bdataset\b|\banaly[sz]\w*\b|\bstatistics\b|\bspreadsheet\b",
    "create-skill": r"\b(?:create|write|author) (?:a |the )?skill\b",
    "count": r"\bcount (?:objects|items|people|markers)\b",
    "audio": r"\bvoiceover\b|\bnarrat\w*\b|\baudio\b",
    "promote": r"\b(?:skill promotion blueprint|read.only promotion plan)\b",
    "debug": r"\bdebug\b|\bbug\b|\bregression\b|\bsoftware\b|\bcode\b",
}
HARD = {"android", "3d", "bim", "structural", "architecture-walkthrough", "sim"}
RUSH = r"\b(?:asap|rush|quick|rapid|fast|time.box\w*)\b"
FLAGSHIP = r"\b(?:flagship|zero[- ]defect|best possible|no compromises)\b"
EXTRA = r"\b(?:super[- ]ultra[- ]mega[- ]max|maximum rigor|absolute best)\b"


def recommend(prompt, pinned, available, requested_mode=None):
    prompt = prompt.lower()
    tokens = re.findall(r"(?<![\w@/$])[@/$]([a-z0-9]+(?:-[a-z0-9]+)*)(?![\w-])", prompt)
    pins = list(dict.fromkeys([*pinned, *(x for x in tokens if x != "auto")]))
    if len(pinned) != len(set(pinned)):
        raise ValueError("duplicate pin")
    if set(pins) - available or "auto" in pins:
        raise ValueError("unavailable or recursive user pin")
    mode = "fast" if requested_mode == "fast" or (requested_mode is None and re.search(RUSH, prompt)) else "sota"
    if set(pins).intersection({"fast", "minima"}):
        mode = "fast"
    mode_reason = "rush" if mode == "fast" else "standard"
    if len(pins) > 6:
        stack = sorted(pins, key=lambda s: ROLES.index(role(s)))
        errors = validate(stack, pins, mode, available)
        if errors:
            raise ValueError("; ".join(errors))
        return stack, pins, mode, "pinned"
    stack = pins.copy()

    def add(choices):
        match = next((x for x in choices if x in available and x not in stack), None)
        if match is not None and len(stack) < 6:
            stack.append(match)
        return match

    if not any(role(x) == "domain" for x in stack):
        scores = {x: len(re.findall(regex, prompt)) for x, regex in CUES.items()}
        ranked = sorted((x for x in scores if scores[x]), key=lambda x: -scores[x])
        if not ranked:
            raise ValueError("no domain match; provide a concrete deliverable or pin a builder")
        if add(ranked) is None:
            raise ValueError("no matching builder in the selected catalog")
    hard = bool(set(stack) & HARD)
    flagship = hard and bool(re.search(FLAGSHIP, prompt) or re.search(EXTRA, prompt))
    owners = set(stack).intersection(OWNERS)
    if not owners:
        if mode == "fast":
            add(("minima", "fast") if re.search(r"\b(?:no subagents|fewest tool calls|minimal tokens)\b", prompt)
                else ("fast", "minima"))
        elif flagship and "promote" not in stack:
            mode_reason = "flagship"
            add(("super-ultra-mega-max", "ultra-max", "ultra", "max") if re.search(EXTRA, prompt)
                else ("ultra-max", "super-ultra-mega-max", "ultra", "max"))
        elif "promote" in stack:
            add(("fast", "max", "delegate"))
        elif hard:
            add(("ultra", "max", "delegate"))
        elif re.search(r"\b(?:rolling audit|parallel workstreams)\b", prompt):
            add(("megacook", "delegate", "max"))
        else:
            add(("max", "delegate", "ultra") if re.search(r"\b(?:rigor|audit|complex)\b", prompt)
                else ("delegate", "max", "ultra"))
    else:
        mode_reason = "pinned"
    if not set(stack).intersection(INTAKE):
        choices = ("interview", "ask", "plan") if "android" in stack else ("ask", "plan", "interview")
        add(choices)
    if (flagship and mode != "fast" and not owners and "promote" not in stack and
            set(stack).intersection({"ultra-max", "super-ultra-mega-max"})):
        add(("infinite",))
    if mode != "fast" and "minima" not in stack and not set(stack).intersection(MODIFIERS):
        add(("live-browser-qa", "review") if set(stack).intersection(
            {"3d", "2d", "architecture-interior", "architecture-walkthrough", "sim"}) else ("review",))
    stack.sort(key=lambda s: ROLES.index(role(s)))
    errors = validate(stack, pins, mode, available)
    if errors:
        raise ValueError("; ".join(errors))
    return stack, pins, mode, mode_reason


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--mode", choices=("fast", "sota"))
    parser.add_argument("--pin", action="append", default=[])
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--platform")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        available, source = read_catalog(args.catalog, args.platform)
        pins = [x.strip().lower().lstrip("@/$") for p in args.pin for x in p.split(",") if x.strip()]
        stack, pins, mode, choice = recommend(args.prompt, pins, available, args.mode)
        result = {"valid": True, "mode": mode, "selection": choice, "catalog": source,
                  "stack": stack, "pins": pins, "roles": [{"skill": s, "role": role(s)} for s in stack]}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        result = {"valid": False, "errors": [str(exc)]}
    print(json.dumps(result, ensure_ascii=False) if args.json else (
        " → ".join(result["stack"]) if result["valid"] else "FAIL: " + "; ".join(result["errors"])))
    return 0 if result["valid"] else 2


if __name__ == "__main__":
    raise SystemExit(cli())
