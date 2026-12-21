#!/usr/bin/env python3
"""Audit a private quiz manifest, scan student HTML or shade a calibrated sheet."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import statistics
import sys

def audit(data):
    items=data["items"]
    if not isinstance(items,list) or not items:
        raise ValueError("items must be nonempty")
    seen=set()
    stems=set()
    flags=[]
    distribution={}
    for item in items:
        raw_key=item["id"]
        if type(raw_key) not in (str, int) or not str(raw_key).strip():
            raise ValueError("invalid item ID")
        key=str(raw_key).strip()
        if not isinstance(item["stem"], str):
            raise ValueError("stem must be a string")
        if key in seen: raise ValueError("duplicate item ID")
        seen.add(key)
        stem=" ".join(item["stem"].casefold().split())
        if not stem or stem in stems: flags.append({"id":key,"reason":"empty or duplicate stem"})
        stems.add(stem)
        opts=item["options"]
        answer=item["answer_index"]
        if not isinstance(opts,list) or len(opts)<2 or any(not isinstance(o,str) or not o.strip() for o in opts):
            raise ValueError("invalid options")
        if type(answer) is not int or not 0<=answer<len(opts): raise ValueError("invalid answer_index")
        if len({" ".join(o.casefold().split()) for o in opts})!=len(opts): flags.append({"id":key,"reason":"duplicate options"})
        lengths=[len(o.split()) for o in opts]
        others=[v for i,v in enumerate(lengths) if i!=answer]
        if lengths[answer]>1.5*statistics.median(others) or lengths[answer]<0.5*statistics.median(others):
            flags.append({"id":key,"reason":"answer length outlier"})
        distribution[str(answer)]=distribution.get(str(answer),0)+1
    return {"items":len(items),"flags":flags,"answer_distribution":distribution}

def shade(data, source, output, *, allow_audit_flags=False):
    report = audit(data)
    if report["flags"] and not allow_audit_flags:
        raise ValueError("audit flags block shading; use --allow-audit-flags to override")
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        print("BLOCKED: install opencv-python and numpy for shading: "+str(exc),file=sys.stderr)
        return 2
    if source.resolve()==output.resolve(): raise ValueError("output must not overwrite source")
    image=cv2.imread(str(source),cv2.IMREAD_UNCHANGED)
    if image is None: raise ValueError("cannot read source image")
    rows=data["bubbles"]
    if set(rows)!={str(i["id"]).strip() for i in data["items"]}: raise ValueError("bubble/item mismatch")
    h,w=image.shape[:2]
    circles=[]
    marks=[]
    for item in data["items"]:
        opts=rows[str(item["id"]).strip()]
        if len(opts)!=len(item["options"]): raise ValueError("bubble option mismatch")
        for index,bubble in enumerate(opts):
            x,y,r=(bubble[k] for k in ("x","y","r"))
            if any(type(v) is not int for v in (x,y,r)) or r<1 or not (r<=x<w-r and r<=y<h-r): raise ValueError("invalid bubble bounds")
            if any((x-a)**2+(y-b)**2<=(r+c)**2 for a,b,c in circles): raise ValueError("overlapping bubble coordinates")
            circles.append((x,y,r))
            if index==item["answer_index"]: marks.append((x,y,r))
    for x,y,r in marks:
        color=0 if image.ndim==2 else (0,0,0,255) if image.shape[2]==4 else (0,0,0)
        cv2.circle(image,(x,y),r,color,-1)
    if not cv2.imwrite(str(output),image): raise ValueError("failed to write output")
    print(json.dumps({"shaded":len(marks),"scanner_verified":False,"audit_flags":report["flags"]}))
    return 0

_LEAK_ATTRIBUTES = {"data-answer", "data-correct", "data-solution"}
_LEAK_KEYS = r"answer_index|correct_index|correct_answer|instructor_notes|rationale"
_KEY_PATTERN = re.compile(
    rf'(?<![\w$])(?:(["\x27])({_LEAK_KEYS})\1|({_LEAK_KEYS})(?![\w$]))\s*:',
    re.IGNORECASE,
)
_COMMENT_PATTERN = re.compile(r"\b(?:ANSWER\b|KEY\s*:|SOLUTION\b)", re.IGNORECASE)


class _StudentHTMLScan(HTMLParser):
    """Report locations and markers, not the leaked answer values."""

    def __init__(self, depth=0):
        super().__init__(convert_charrefs=True)
        self.depth = depth
        self.findings = []
        self.in_script = False

    def _note(self, kind, name, line_offset=0):
        self.findings.append(f"line {self.getpos()[0] + line_offset}: {kind} {name.lower()}")

    def _scan_keys(self, source):
        line = 0
        offset = 0
        for match in _KEY_PATTERN.finditer(source):
            line += source.count("\n", offset, match.start())
            offset = match.start()
            self._note("key", match[2] or match[3], line)

    def _scan_attrs(self, attrs):
        for name, value in attrs:
            if name in _LEAK_ATTRIBUTES:
                self._note("attribute", name)
            if name == "srcdoc" and value:
                if self.depth >= 8:
                    raise ValueError("nested srcdoc exceeds verification depth")
                nested = _StudentHTMLScan(self.depth + 1)
                nested.scan(value)
                outer_line = self.getpos()[0]
                self.findings.extend(f"line {outer_line} srcdoc: {marker}" for marker in nested.findings)
            if value and (name.startswith("on") or value.lstrip().startswith(("{", "["))):
                # HTML character references in attribute values are already decoded.
                self._scan_keys(value)

    def handle_starttag(self, tag, attrs):
        self._scan_attrs(attrs)
        if tag == "script":
            self.in_script = True

    def handle_startendtag(self, tag, attrs):
        self._scan_attrs(attrs)
        if tag == "script":
            raise ValueError("self-closing script tag is not valid HTML")

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.in_script:
            self._scan_keys(data)

    def handle_comment(self, data):
        for match in _COMMENT_PATTERN.finditer(data):
            self._note("comment", match[0], data.count("\n", 0, match.start()))


    def scan(self, source):
        self.feed(source)
        self.close()
        if self.in_script:
            raise ValueError("unclosed script tag")


def check_html(source):
    """Check documented answer signatures; this is not full leakage certification."""
    if not source.strip():
        raise ValueError("student HTML is empty")
    scanner = _StudentHTMLScan()
    scanner.scan(source)
    return scanner.findings


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--audit",action="store_true")
    g.add_argument("--shade",action="store_true")
    g.add_argument("--check-html", type=Path, metavar="STUDENT_HTML")
    p.add_argument("manifest", type=Path, nargs="?")
    p.add_argument("--manifest", type=Path, dest="manifest_option", metavar="QUIZ_JSON")
    p.add_argument("--source",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--allow-audit-flags", action="store_true")
    a=p.parse_args()
    if a.manifest and a.manifest_option:
        p.error("specify the manifest once, positionally or with --manifest")
    manifest = a.manifest_option or a.manifest
    if (a.audit or a.shade) and manifest is None:
        p.error("--audit and --shade require a manifest")
    if not a.shade and (a.source or a.output or a.allow_audit_flags):
        p.error("--source, --output and --allow-audit-flags require --shade")
    try:
        if a.check_html is not None:
            findings = check_html(a.check_html.read_text(encoding="utf-8-sig"))
            if findings:
                print("FAIL: answer leakage detected at " + "; ".join(findings), file=sys.stderr)
                return 1
            if manifest is not None:
                report = audit(json.loads(manifest.read_text(encoding="utf-8-sig")))
                print(f"Manifest audit: {report['items']} items, {len(report['flags'])} flags")
            print("PASS: zero answer leakage detected (documented signatures only)")
            return 0
        d=json.loads(manifest.read_text(encoding="utf-8"))
        report=audit(d)
        if a.audit:
            print(json.dumps(report,indent=2,sort_keys=True))
            return 0
        if not a.source or not a.output: p.error("--shade requires --source and --output")
        return shade(d,a.source,a.output,allow_audit_flags=a.allow_audit_flags)
    except (ValueError,KeyError,TypeError,OSError) as exc:
        print("INVALID: "+str(exc),file=sys.stderr)
        return 1

if __name__=="__main__": sys.exit(main())
