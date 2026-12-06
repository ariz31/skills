#!/usr/bin/env python3
"""Reconcile explicit tax-exclusive BOQ/BOM totals using Decimal."""
import argparse
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
from pathlib import Path
import sys
CENT=Decimal("0.01")
def number(value):
    n=Decimal(str(value))
    if not n.is_finite() or n<0: raise ValueError("negative/nonfinite value")
    return n
def money(value): return value.quantize(CENT,rounding=ROUND_HALF_UP)
def reconcile(data):
    rows=data["lines"]; ids=set(); direct=Decimal(0); taxable=Decimal(0); materials=Decimal(0)
    for row in rows:
        key=row["id"]
        if not isinstance(key,str) or not key or key in ids: raise ValueError("duplicate or missing line ID")
        ids.add(key)
        if type(row["taxable"]) is not bool: raise ValueError("taxable must be boolean")
        if row["kind"] not in ("material","labor","equipment","other"): raise ValueError("unknown line kind")
        qty=number(row["quantity"]); rate=number(row["rate"]); waste=number(row.get("waste_fraction",0))
        if row["kind"]!="material" and waste: raise ValueError("waste only on material")
        gross=qty*(1+waste)
        purchase=number(row.get("purchase_quantity",gross))
        if purchase<gross: raise ValueError("purchase quantity below gross")
        if purchase!=gross and not row.get("purchase_basis"): raise ValueError("purchase rounding basis missing")
        amount=money(purchase*rate)
        if amount!=number(row["amount"]): raise ValueError("extension variance: "+key)
        direct+=amount
        if row["taxable"]: taxable+=amount
        if row["kind"]=="material": materials+=amount
    bom_total=money(sum((money(number(b["purchase_quantity"])*number(b["rate"])) for b in data["bom"]),Decimal(0)))
    if materials!=bom_total: raise ValueError("BOQ/BOM material variance")
    indirect=Decimal(0)
    seen=set()
    for row in data.get("indirects",[]):
        key=row["id"]
        if not isinstance(key,str) or not key or key in ids or key in seen: raise ValueError("duplicate indirect ID")
        seen.add(key)
        if type(row["taxable"]) is not bool: raise ValueError("taxable must be boolean")
        basis=number(row["basis"]); fraction=number(row["fraction"]); amount=money(basis*fraction)
        if not row.get("basis_description") or amount!=number(row["amount"]): raise ValueError("indirect variance or missing basis")
        indirect+=amount
        if row["taxable"]: taxable+=amount
    vat_rate=number(data.get("vat_rate","0.12"))
    vat=money(taxable*vat_rate)
    total=direct+indirect+vat
    values={"direct":direct,"materials":materials,"indirects":indirect,"vat":vat,"total":total}
    for key,val in values.items():
        if val!=number(data["summary"][key]): raise ValueError("summary variance: "+key)
    return {"status":"pass","totals":{k:str(v) for k,v in values.items()},"scope_and_tax_applicability_verified":False}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("manifest",type=Path);a=p.parse_args()
    try: print(json.dumps(reconcile(json.loads(a.manifest.read_text(encoding="utf-8"))),sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,InvalidOperation) as exc: print("INVALID: "+str(exc),file=sys.stderr);return 1
if __name__=="__main__": sys.exit(main())
