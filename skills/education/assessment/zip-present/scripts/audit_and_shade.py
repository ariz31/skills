#!/usr/bin/env python3
"""Audit a private quiz manifest or shade a calibrated answer sheet."""
import argparse
import json
from pathlib import Path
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

def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--audit",action="store_true")
    g.add_argument("--shade",action="store_true")
    p.add_argument("manifest",type=Path)
    p.add_argument("--source",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--allow-audit-flags", action="store_true")
    a=p.parse_args()
    try:
        d=json.loads(a.manifest.read_text(encoding="utf-8"))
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
