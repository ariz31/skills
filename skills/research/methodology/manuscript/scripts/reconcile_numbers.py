#!/usr/bin/env python3
"""Check explicitly mapped manuscript result occurrences; not completeness proof."""
import argparse
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
from pathlib import Path
import sys
def reconcile(results, claims):
    if not isinstance(results["results"], list) or not results["results"]:
        raise ValueError("results must be nonempty")
    by_id={}
    for row in results["results"]:
        key=row["id"]
        if not isinstance(key,str) or not key or key in by_id: raise ValueError("duplicate/invalid result ID")
        value=Decimal(str(row["value"])); places=row["decimals"]
        if not value.is_finite() or type(places) is not int or not 0<=places<=12: raise ValueError("invalid value/precision")
        if not row.get("source"): raise ValueError("missing result provenance")
        by_id[key]=(value,places,row["unit"])
    seen=set(); locations=set()
    for claim in claims["claims"]:
        key=claim["result_id"]
        val,places,unit=by_id[key]
        loc=claim["location"]
        if not isinstance(loc,str) or not loc or (key, loc) in locations: raise ValueError("missing or repeated occurrence location")
        locations.add((key, loc))
        raw_displayed=str(claim["displayed"]).strip()
        actual=Decimal(raw_displayed)
        expected=val.quantize(Decimal(1).scaleb(-places),rounding=ROUND_HALF_UP)
        if not actual.is_finite() or actual!=expected or raw_displayed != f"{expected:.{places}f}" or claim["unit"]!=unit: raise ValueError("numeric/precision/unit drift at "+loc)
        seen.add(key)
    if seen!=set(by_id): raise ValueError("unmapped results")
    return {"matched_occurrences":len(locations),"all_results_mapped":True,"manuscript_completeness_verified":False}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("results",type=Path);p.add_argument("claims",type=Path);a=p.parse_args()
    try:
        read=lambda path:json.loads(path.read_text(encoding="utf-8"))
        print(json.dumps(reconcile(read(a.results),read(a.claims)),sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,InvalidOperation) as exc: print("INVALID: "+str(exc),file=sys.stderr);return 1
if __name__=="__main__": sys.exit(main())
