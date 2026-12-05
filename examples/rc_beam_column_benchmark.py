#!/usr/bin/env python3
"""Isolated educational RC beam flexure and tied-column concentric strength checks.

Limited ACI-style strength equations, not a full NSCP/ACI code design.
"""
import json
import math

def build_model():
    L,H,b,h,cover=6.0,3.0,.30,.50,.04
    cb=ch=.40
    fc,fy,E=28.0,420.0,25_000_000.0
    gamma=24.0
    bar_area=lambda diameter:math.pi*diameter**2/4
    # Factored illustrative demand: 1.2D + 1.6L.
    wD=gamma*b*h; wL=10.0; w=1.2*wD+1.6*wL
    colD=gamma*cb*ch*H+200; colL=150.0; Pu=1.2*colD+1.6*colL
    reaction=w*L/2; Mu=w*L**2/8
    As=3*bar_area(20)
    d=h*1000-cover*1000-10-20/2
    a=As*fy/(.85*fc*b*1000)
    # fc=28 MPa -> beta1=.85, verify assumed tension-controlled phi.
    strain=.003*(d-a/.85)/(a/.85)
    assert strain>=.005
    phiMn=.9*As*fy*(d-a/2)/1e6
    Ast=8*bar_area(20); Ag=cb*ch*1e6
    # Tied-column maximum concentric strength; no interaction/slenderness certification.
    phiPn=.80*.65*(.85*fc*(Ag-Ast)+fy*Ast)/1000
    x=[L*i/60 for i in range(61)]
    I=b*h**3/12
    beam_delta=[-w*t*(L**3-2*L*t*t+t**3)/(24*E*I) for t in x]
    col_x=[H*i/30 for i in range(31)]
    # Axial shortening is reported separately in assumptions; delta is transverse only.
    steel_mass=lambda diameter,length:bar_area(diameter)*1e-6*length*7850
    def takeoff(member,B,D,length,count,spacing):
        ties=math.ceil(length/spacing)+1
        # Nominal closed rectangular centerline; excludes hooks, laps and waste.
        tie_length=2*((B-2*cover-.01)+(D-2*cover-.01))
        return {"member_id":member,"concrete_m3":B*D*length,"concrete_grade":"28 MPa",
                "rebar_kg_by_diameter":{"20":steel_mass(20,count*length),"10":steel_mass(10,ties*tie_length)},
                "formwork_m2":(B+2*D if member=="B1" else 2*(B+D))*length,
                "measurement_basis":"Gross prismatic concrete; nominal straight bars and rectangular ties, excludes hooks, laps, waste and openings"}
    def section(B,D):
        return {"area_m2":B*D,"Iy_m4":B*D**3/12,"Iz_m4":D*B**3/12}
    def design(member,B,D,count,spacing,dcr,mu,pu,vu,rho_key,rho):
        return {"member_id":member,"b":B,"h":D,"cover":cover,
                "main_bars":[{"diameter_mm":20,"count":count}],
                "stirrups":{"diameter_mm":10,"spacing_mm":spacing*1000},
                "pm_curve":None,"dcr":dcr,"scwb_ratio":None,rho_key:rho,
                "governing_demand":{"combination_id":"ULS","Mu_kNm":mu,"Pu_kN":pu,"Vu_kN":vu}}
    def load(id,value,target,kind,unit):
        return {"id":id,"value":-value,"unit":unit,"target_id":target,"kind":kind,"direction":"global_z"}
    return {
      "schema_version":1,
      "project_meta":{"revision":"rc-beam-column-v1","code_standard":"Educational ACI-style flexure and tied-column concentric strength only; NSCP 2015/ACI 318 applicability not certified","units":"SI","seismic_zone":None,"soil_profile":None,
        "assumptions":["Independent simply supported RC beam and short tied column; illustrative factored loads, gross elastic stiffness",
          "Beam flexure only; shear, minimum reinforcement, detailing, serviceability and seismic checks not verified",
          "Concentric column strength only; P-M interaction, slenderness, tie detailing and construction checks not verified",
          "Column axial dead load includes equivalent lumped self-weight; axial shortening %.6f m"%(Pu*H/(E*cb*ch)),
          "Beam takeoff contains tension bars and nominal ties only; no full reinforcement schedule"],
        "sign_convention":"Global z upward; gravity negative; sagging moment positive; compression P negative; transverse delta downward negative","analysis_status":"incomplete"},
      "geometry":{"grid_x":[0,L,10],"grid_y":[0],"story_elevations":[0,H],
        "nodes":[{"id":"N1","x":0,"y":0,"z":0},{"id":"N2","x":L,"y":0,"z":0},{"id":"N3","x":10,"y":0,"z":0},{"id":"N4","x":10,"y":0,"z":H}],
        "materials":[{"id":"RC28","elastic_modulus_kPa":E,"density_kg_m3":2400,"strength_MPa":fc}],
        "supports":[{"node_id":"N1","restrained_dofs":["ux","uy","uz","rx"]},{"node_id":"N2","restrained_dofs":["uy","uz"]},{"node_id":"N3","restrained_dofs":["ux","uy","uz","rx","ry","rz"]}],
        "members":[{"id":"B1","start_node":"N1","end_node":"N2","type":"beam","material_id":"RC28","section":section(b,h)},{"id":"C1","start_node":"N3","end_node":"N4","type":"column","material_id":"RC28","section":section(cb,ch)}]},
      "load_cases":{"DL":[load("BD",wD,"B1","member_uniform","kN/m"),load("CD",colD,"N4","nodal","kN")],"SDL":[],"LL":[load("BL",wL,"B1","member_uniform","kN/m"),load("CL",colL,"N4","nodal","kN")],"Lr":[],"Fx":[],"Vx":[],"combinations":[{"id":"ULS","factors":{"DL":1.2,"LL":1.6}}]},
      "analysis_results":{"members":[{"member_id":"B1","combination_id":"ULS","x":x,"V":[reaction-w*t for t in x],"M":[reaction*t-w*t*t/2 for t in x],"P":[0]*len(x),"delta":beam_delta},
        {"member_id":"C1","combination_id":"ULS","x":col_x,"V":[0]*len(col_x),"M":[0]*len(col_x),"P":[-Pu]*len(col_x),"delta":[0]*len(col_x)}],"story_drifts":[],
        "equilibrium_residual":{"force_kN":abs(2*reaction+Pu-w*L-Pu),"moment_kNm":abs(reaction*L+Pu*10-w*L*L/2-Pu*10)}},
      "member_designs":[design("B1",b,h,3,.15,Mu/phiMn,Mu,0,reaction,"rho",As/(b*1000*d)),design("C1",cb,ch,8,.15,Pu/phiPn,0,Pu,0,"rho_g",Ast/Ag)],
      "quantity_takeoff":[takeoff("B1",b,h,L,3,.15),takeoff("C1",cb,ch,H,8,.15)]}

if __name__=="__main__": print(json.dumps(build_model(),indent=2,allow_nan=False))
