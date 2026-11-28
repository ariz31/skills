#!/usr/bin/env python3
"""Cross-field verification beyond JSON Schema; not engineering certification."""
import json
import math
import sys

def validate_model(model):
    errors = []
    def require(ok, label):
        if not ok:
            errors.append(label)
    def ids(records, field, label):
        values = [x[field] for x in records]
        require(len(values) == len(set(values)), "duplicate "+label)
        return set(values)
    def finite(value):
        if isinstance(value, dict):
            return all(finite(v) for v in value.values())
        if isinstance(value, list):
            return all(finite(v) for v in value)
        return not isinstance(value, (int,float)) or math.isfinite(value)
    require(finite(model), "nonfinite number")
    require(model["schema_version"] == 1 and model["project_meta"]["units"] == "SI", "unsupported version/units")
    g, loads, results = (model[k] for k in ("geometry","load_cases","analysis_results"))
    nodes = ids(g["nodes"],"id","node IDs")
    members = ids(g["members"],"id","member IDs")
    materials = ids(g["materials"],"id","material IDs")
    combinations = ids(loads["combinations"],"id","combination IDs")
    for m in g["members"]:
        require(m["start_node"] in nodes and m["end_node"] in nodes and m["start_node"] != m["end_node"],"invalid member connectivity")
        require(m["material_id"] in materials,"unknown material")
    for support in g["supports"]:
        require(support["node_id"] in nodes,"unknown support node")
    for case in ("DL","SDL","LL","Lr"):
        ids(loads[case],"id",case+" load IDs")
        for load in loads[case]:
            require(load["target_id"] in (nodes if load["kind"] == "nodal" else members),"unknown load target")
    for combination in loads["combinations"]:
        require(set(combination["factors"]) <= {"DL","SDL","LL","Lr","Fx","Vx"},"unknown load case in combination")
    require(len(loads["Fx"]) == len(loads["Vx"]),"lateral array mismatch")
    seen = set()
    for item in results["members"]:
        key = (item["member_id"], item["combination_id"])
        require(key not in seen,"duplicate member/combination result")
        seen.add(key)
        require(key[0] in members and key[1] in combinations,"unknown result reference")
        x = item["x"]
        require(bool(x) and all(a < b for a,b in zip(x,x[1:])),"nonmonotonic/empty stations")
        require(all(len(item[k]) == len(x) for k in ("V","M","P","delta")),"station array mismatch")
    for drift in results["story_drifts"]:
        require(drift["combination_id"] in combinations,"unknown drift combination")
    for field in ("member_designs","quantity_takeoff"):
        require(ids(model[field],"member_id",field) <= members,"unknown "+field+" member")
    for design in model["member_designs"]:
        require(design["governing_demand"]["combination_id"] in combinations,"unknown governing combination")
        p = design["pm_curve"]
        if p is not None:
            require(len(p["Pn"]) == len(p["Mn"]) > 1 and len(p["phiPn"]) == len(p["phiMn"]) > 1,"P-M array mismatch")
    if model["project_meta"]["analysis_status"] == "verified":
        require(bool(results["members"]),"verified model missing results")
        require(all(d["dcr"] <= 1 for d in model["member_designs"]),"verified model has failed DCR")
    return errors

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            errors = validate_model(json.load(f))
    except (KeyError, TypeError, ValueError, OSError, IndexError) as e:
        errors = [str(e)]
    print(json.dumps({"status":"fail" if errors else "pass","errors":errors}))
    sys.exit(bool(errors))
