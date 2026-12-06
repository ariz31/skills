#!/usr/bin/env python3
"""Deterministic aggregate-only UTF-8 CSV profile (stdlib)."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import statistics
import sys
import math
def profile(path):
    raw=path.read_bytes()
    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    header=next(reader,None)
    header = [h.strip() for h in header] if header else []
    if not header or any(not h for h in header) or len(set(header))!=len(header): raise ValueError("missing/duplicate headers")
    rows=list(reader)
    if any(len(row)!=len(header) for row in rows): raise ValueError("ragged CSV")
    fields=[]
    for i,name in enumerate(header):
        vals=[r[i].strip() for r in rows]
        observed=[x for x in vals if x.casefold() not in {"", "na", "nan", "null", "none"}]
        numeric=[]
        for x in observed:
            try:
                n=float(x)
            except ValueError:
                continue
            if not math.isfinite(n):
                raise ValueError("nonfinite numeric value in column " + name)
            numeric.append(n)
        field={"name":name,"missing":len(rows)-len(observed),"distinct_nonmissing":len(set(observed)),"type":"numeric" if observed and len(numeric)==len(observed) else "text" if observed else "empty"}
        if field["type"]=="numeric":
            field.update(min=min(numeric),max=max(numeric),median=statistics.median(numeric))
            if len(numeric)>=2:
                q1,_,q3=statistics.quantiles(numeric,n=4,method="inclusive")
                iqr=q3-q1
                field.update(q1=q1,q3=q3,iqr=iqr,outliers=sum(x<q1-1.5*iqr or x>q3+1.5*iqr for x in numeric))
        fields.append(field)
    return {"sha256":hashlib.sha256(raw).hexdigest(),"row_count":len(rows),"duplicate_rows":len(rows)-len(set(map(tuple,rows))),"columns":fields}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("csv_file",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    try:
        result=json.dumps(profile(a.csv_file),indent=2,sort_keys=True,allow_nan=False)+"\n"
        if a.output:
            if a.output.resolve()==a.csv_file.resolve(): raise ValueError("refusing to overwrite source")
            a.output.write_text(result,encoding="utf-8")
        else: print(result,end="")
        return 0
    except (ValueError,OSError,UnicodeError,csv.Error,OverflowError) as exc: print("INVALID: "+str(exc),file=sys.stderr);return 1
if __name__=="__main__": sys.exit(main())
