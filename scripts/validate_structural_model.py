#!/usr/bin/env python3
"""Cross-field verification beyond JSON Schema; not engineering certification."""
import argparse
import json
import math
import sys

def validate_model(model, max_force_residual=1e-2, max_moment_residual=1e-2):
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
    require(type(model["schema_version"]) is int and model["schema_version"] == 1 and model["project_meta"]["units"] == "SI", "unsupported version/units")
    g, loads, results = (model[k] for k in ("geometry","load_cases","analysis_results"))
    nodes = ids(g["nodes"],"id","node IDs")
    members = ids(g["members"],"id","member IDs")
    materials = ids(g["materials"],"id","material IDs")
    combinations = ids(loads["combinations"],"id","combination IDs")
    coords = {n["id"]: (n["x"], n["y"], n["z"]) for n in g["nodes"]}
    lengths, areas = {}, {}
    def number(v):
        return type(v) in (int, float) and math.isfinite(v)
    for maximum in (max_force_residual, max_moment_residual):
        require(number(maximum) and maximum >= 0, "invalid equilibrium tolerance")
    for m in g["members"]:
        require(m["start_node"] in nodes and m["end_node"] in nodes and m["start_node"] != m["end_node"],"invalid member connectivity")
        require(m["material_id"] in materials,"unknown material")
        if m["start_node"] in coords and m["end_node"] in coords:
            length = math.dist(coords[m["start_node"]], coords[m["end_node"]])
            require(length > 0 and math.isfinite(length), "zero or invalid member length")
            lengths[m["id"]] = length
        areas[m["id"]] = m["section"]["area_m2"]
    ids(g["supports"], "node_id", "support node IDs")
    for support in g["supports"]:
        require(support["node_id"] in nodes,"unknown support node")
    for case in ("DL","SDL","LL","Lr"):
        ids(loads[case],"id",case+" load IDs")
        for load in loads[case]:
            require(load["target_id"] in (nodes if load["kind"] == "nodal" else members),"unknown load target")
            if load["kind"] == "member_point":
                station = load.get("station_m")
                length = lengths.get(load["target_id"])
                require(number(station) and length is not None and 0 <= station <= length + 1e-6, "invalid member_point station_m")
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
        require(len(x) >= 2 and all(number(v) for v in x) and all(a < b for a,b in zip(x,x[1:])),"nonmonotonic/insufficient stations")
        if x and key[0] in lengths and all(number(v) for v in x):
            require(x[0] >= -1e-6 and x[-1] <= lengths[key[0]] + 1e-6, "station out of member bounds")
        require(all(len(item[k]) == len(x) for k in ("V","M","P","delta")),"station array mismatch")
    for drift in results["story_drifts"]:
        require(drift["combination_id"] in combinations,"unknown drift combination")
        require(number(drift["limit"]) and drift["limit"] > 0, "invalid drift limit")
    for field in ("member_designs","quantity_takeoff"):
        require(ids(model[field],"member_id",field) <= members,"unknown "+field+" member")
    for design in model["member_designs"]:
        require(design["governing_demand"]["combination_id"] in combinations,"unknown governing combination")
        require(number(design["dcr"]) and design["dcr"] >= 0, "negative or invalid DCR")
        p = design["pm_curve"]
        if p is not None:
            require(len(p["Pn"]) == len(p["Mn"]) == len(p["phiPn"]) == len(p["phiMn"]) > 1,"P-M array mismatch")
    if model["project_meta"]["analysis_status"] == "verified":
        require(bool(results["members"]),"verified model missing results")
        require(bool(model["member_designs"]), "verified model missing designs")
        require(bool(combinations) and seen == {(m, c) for m in members for c in combinations},
                "verified model missing member/combination results")
        for item in results["members"]:
            x = item["x"]
            length = lengths.get(item["member_id"])
            if x and length is not None and all(number(v) for v in x):
                require(abs(x[0]) <= 1e-6 and abs(x[-1] - length) <= 1e-6,
                        "verified model missing member endpoint stations")
        for design in model["member_designs"]:
            require((design["member_id"], design["governing_demand"]["combination_id"]) in seen,
                    "governing design result missing")
        require(all(number(d["dcr"]) and 0 <= d["dcr"] <= 1 for d in model["member_designs"]), "verified model has failed DCR")
        require(all(number(d["Delta_M"]) and number(d["limit"]) and abs(d["Delta_M"]) <= d["limit"] and d["limit"] > 0 for d in results["story_drifts"]), "verified model exceeds drift limit")
        residual = results["equilibrium_residual"]
        for field, maximum in (("force_kN", max_force_residual), ("moment_kNm", max_moment_residual)):
            v = residual[field]
            require(number(v) and number(maximum) and 0 <= v <= maximum, "verified model exceeds equilibrium residual: " + field)
        require({d["member_id"] for d in model["member_designs"]} == {q["member_id"] for q in model["quantity_takeoff"]} == members, "verified takeoff/design member mismatch")
        for q in model["quantity_takeoff"]:
            key = q["member_id"]
            volume = q["concrete_m3"]
            require(number(volume) and volume >= 0, "invalid concrete volume")
            if number(volume) and volume > 0 and key in lengths and key in areas:
                gross = areas[key] * lengths[key]
                require(0.5 * gross <= volume <= 1.5 * gross, "unreconciled concrete volume")
    return errors

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_file")
    args = parser.parse_args()
    try:
        with open(args.model_file, encoding="utf-8") as f:
            errors = validate_model(json.load(f))
    except (KeyError, TypeError, ValueError, OSError, IndexError, OverflowError) as e:
        errors = [str(e)]
    print(json.dumps({"status":"fail" if errors else "pass","errors":errors}))
    sys.exit(bool(errors))
