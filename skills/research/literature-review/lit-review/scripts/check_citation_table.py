#!/usr/bin/env python3
"""Validate PRISMA-lite arithmetic and citation table identifiers; not DOI retrieval."""
import argparse
import json
import re
import sys
from pathlib import Path
def check(data):
    c=data["counts"]
    fields=("identified","duplicates","screened","screen_excluded","sought","unavailable","assessed","fulltext_excluded","included")
    if any(type(c[k]) is not int or c[k]<0 for k in fields): raise ValueError("counts must be nonnegative integers")
    for left,a,b in (("identified","duplicates","screened"),("screened","screen_excluded","sought"),("sought","unavailable","assessed"),("assessed","fulltext_excluded","included")):
        if c[left]!=c[a]+c[b]: raise ValueError("unreconciled "+left)
    seen=set(); dois=set()
    rows=data["citations"]
    if len(rows)!=c["included"]: raise ValueError("included count differs from citation rows")
    for row in rows:
        key=row["id"]
        if not isinstance(key,str) or not key.strip() or key in seen: raise ValueError("missing or duplicate citation ID")
        seen.add(key)
        if row["tier"] not in ("VERIFIED-FULLTEXT","VERIFIED-ABSTRACT-METADATA","USER-SUPPLIED"): raise ValueError("invalid evidence tier")
        for field in ("doi", "url", "source_location"):
            value = row.get(field)
            if value is not None and not isinstance(value, str):
                raise ValueError(field + " must be string or null")
        doi=re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", (row.get("doi") or "").strip(), flags=re.I).lower()
        if doi:
            if not re.fullmatch(r"10\.\d{4,9}/\S+",doi) or doi in dois: raise ValueError("malformed or duplicate DOI")
            dois.add(doi)
        if not doi and not (row.get("url") or "").strip() and not (row.get("source_location") or "").strip(): raise ValueError("missing traceable source")
    return {"included":len(rows),"arithmetic_verified":True,"doi_resolution_verified":False}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("manifest",type=Path);a=p.parse_args()
    try: print(json.dumps(check(json.loads(a.manifest.read_text(encoding="utf-8"))),sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError) as exc: print("INVALID: "+str(exc),file=sys.stderr);return 1
if __name__=="__main__": sys.exit(main())
