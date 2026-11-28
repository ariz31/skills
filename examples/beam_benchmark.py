#!/usr/bin/env python3
"""Deterministic simply supported beam UDL analysis-only educational benchmark."""
import json

def build_model():
    L, w, E, I = 6.0, 10.0, 200_000_000.0, 0.0003  # m, kN/m, kPa, m^4
    x = [L*i/60 for i in range(61)]
    reaction = w*L/2
    shear = [reaction-w*t for t in x]
    moment = [reaction*t-w*t*t/2 for t in x]
    delta = [-w*t*(L**3-2*L*t*t+t**3)/(24*E*I) for t in x]
    assert abs(max(moment)-w*L**2/8) < 1e-10
    assert abs(min(delta)+5*w*L**4/(384*E*I)) < 1e-12
    return {
        "schema_version": 1,
        "project_meta": {"revision":"beam-udl-v1","code_standard":"Educational elastic benchmark; no code design","units":"SI","seismic_zone":None,"soil_profile":None,"assumptions":["Simply supported, linear elastic prismatic beam; imposed UDL only; no self-weight or design certification"],"sign_convention":"Sagging M positive; downward delta negative; x along member","analysis_status":"incomplete"},
        "geometry":{"grid_x":[0,L],"grid_y":[0],"story_elevations":[0],
            "nodes":[{"id":"N1","x":0,"y":0,"z":0},{"id":"N2","x":L,"y":0,"z":0}],
            "materials":[{"id":"steel-educational","elastic_modulus_kPa":E,"density_kg_m3":7850,"strength_MPa":250}],
            "supports":[{"node_id":"N1","restrained_dofs":["ux","uy","uz","rx"]},{"node_id":"N2","restrained_dofs":["uy","uz"]}],
            "members":[{"id":"B1-L1","start_node":"N1","end_node":"N2","type":"beam","material_id":"steel-educational","section":{"area_m2":0.02,"Iy_m4":I,"Iz_m4":0.0001}}]},
        "load_cases":{"DL":[],"SDL":[],"LL":[{"id":"UDL","value":w,"unit":"kN/m","target_id":"B1-L1","kind":"member_uniform","direction":"global_z"}],"Lr":[],"Fx":[],"Vx":[],"combinations":[{"id":"SERVICE","factors":{"LL":1.0}}]},
        "analysis_results":{"members":[{"member_id":"B1-L1","combination_id":"SERVICE","x":x,"V":shear,"M":moment,"P":[0]*len(x),"delta":delta}],"story_drifts":[],"equilibrium_residual":{"force_kN":abs(2*reaction-w*L),"moment_kNm":abs(reaction*L-w*L*L/2)}},
        "member_designs":[],"quantity_takeoff":[]
    }

if __name__ == "__main__":
    print(json.dumps(build_model(), indent=2, allow_nan=False))
