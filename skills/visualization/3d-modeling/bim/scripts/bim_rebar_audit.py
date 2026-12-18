#!/usr/bin/env python3
"""Audit a world-space rebar manifest, not structural design or development length.

Input schema v1 (metres): batches, concrete hosts (OBBs), ordered bar segments,
design anchor targets and explicit voids; see --help and BIM audit protocol.
No viewer/renderer dependencies; reports describe supplied geometry only.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any

EPS = 1e-9
CHAIN_TOL = 1e-6
DEFAULT_VOID_TOL = 0.001
MAX_SAMPLES = 100
CHECKS = (
    ("degeneracy_and_batches", "Degenerate bars and normal-pass InstancedMesh batches"),
    ("primary_beam_column_continuity", "Primary beam to column anchor continuity"),
    ("secondary_column_pedestal_continuity", "Secondary column to pedestal anchor continuity"),
    ("joint_crown_collision", "Inter-bar collision and positive clearance"),
    ("slab_opening_and_lintel_exclusion", "Slab opening and lintel void exclusion"),
    ("concrete_envelope_and_cover", "Concrete envelope containment and cover"),
)


def finite(value, label, minimum=None, positive=False):
    if type(value) not in (int, float):
        raise ValueError(f"{label}: expected a finite number")
    try:
        value = float(value)
    except (OverflowError, ValueError) as exc:
        raise ValueError(f"{label}: non-finite number") from exc
    if not math.isfinite(value) or abs(value) > 1e9:
        raise ValueError(f"{label}: expected finite metre-coordinate/quantity within 1e9")
    if (minimum is not None and value < minimum) or (positive and value <= 0):
        raise ValueError(f"{label}: invalid non-positive/negative quantity")
    return value


def vector(v, label):
    if not isinstance(v, list) or len(v) != 3:
        raise ValueError(f"{label}: expected three coordinates")
    return tuple(finite(x, label) for x in v)


def add(a, b):
    return tuple(x+y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def mul(a, s):
    return tuple(x*s for x in a)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def length(a):
    return math.hypot(*a)


def require_obj(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label}: expected object")
    return value


def array(obj, key, *, nonempty=False):
    value = obj.get(key)
    if not isinstance(value, list) or (nonempty and not value):
        raise ValueError(f"{key}: expected {'nonempty ' if nonempty else ''}array")
    return value


def identifier(value, label):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{label}: expected nonempty ID without surrounding whitespace")
    return value


def unique_records(records, label):
    result = {}
    for i, row in enumerate(records):
        row = require_obj(row, f"{label}[{i}]")
        key = identifier(row.get("id"), f"{label}[{i}].id")
        if key in result:
            raise ValueError(f"{label}: duplicate ID {key}")
        result[key] = row
    return result


def read_obb(row, key, *, cover=None):
    center = vector(row.get("center"), f"{key}.center")
    half = vector(row.get("half_extents"), f"{key}.half_extents")
    if any(h <= 0 for h in half):
        raise ValueError(f"{key}: half_extents must be positive")
    axes = row.get("axes", [[1,0,0], [0,1,0], [0,0,1]])
    if not isinstance(axes, list) or len(axes) != 3:
        raise ValueError(f"{key}.axes: expected three orthonormal vectors")
    axes = tuple(vector(a, f"{key}.axes") for a in axes)
    if any(abs(length(a)-1) > 1e-7 for a in axes) or any(
        abs(dot(axes[i], axes[j])) > 1e-7 for i in range(3) for j in range(i)
    ):
        raise ValueError(f"{key}.axes: expected orthonormal axes")
    obb = {"center": center, "half": half, "axes": axes, "kind": row.get("kind")}
    if cover is not None:
        obb["cover"] = finite(row.get("cover", cover), f"{key}.cover", minimum=0)
    return obb


def local(point, box):
    relative = sub(point, box["center"])
    return tuple(dot(relative, axis) for axis in box["axes"])


def segment_box_interval(a, b, half):
    """Parametric interval of segment inside centered AABB, or None."""
    if any(h < 0 for h in half):
        return None
    lo, hi = 0.0, 1.0
    for x, y, h in zip(a,b,half):
        d = y-x
        if abs(d) <= EPS:
            if abs(x) > h+EPS:
                return None
            continue
        t1, t2 = sorted(((-h-x)/d, (h-x)/d))
        lo, hi = max(lo,t1), min(hi,t2)
        if hi+EPS < lo:
            return None
    return max(0.0,lo), min(1.0,hi)


def safe_interval(a, b, box, radius, cover_tol):
    # A capsule's sphere radius and clear cover must fit in each host; audit
    # union coverage of this conservative erosion, not merely bar endpoints.
    pad = radius + max(0.0, box["cover"]-cover_tol)
    half = tuple(h-pad for h in box["half"])
    return segment_box_interval(local(a,box),local(b,box),half)


def fully_covered(intervals):
    end = 0.0
    for lo, hi in sorted(intervals):
        if lo > end+EPS:
            return False
        end = max(end, hi)
        if end >= 1-EPS:
            return True
    return False


def segment_box_distance(a,b,box):
    """Exact minimum Euclidean distance of segment to OBB (piecewise quadratic)."""
    a,b = local(a,box),local(b,box)
    h, d = box["half"], sub(b,a)
    knots = {0.0,1.0}
    for x,v,r in zip(a,d,h):
        if v:
            knots.update(t for t in ((-r-x)/v,(r-x)/v) if 0<t<1)
    knots = sorted(knots)

    def squared(t):
        return sum(max(abs(x+t*v)-r,0.0)**2 for x,v,r in zip(a,d,h))

    best = min(squared(t) for t in knots)
    for lo,hi in zip(knots,knots[1:]):
        mid = (lo+hi)/2
        aa, bb = 0.0, 0.0
        for x,v,r in zip(a,d,h):
            z = x+mid*v
            if abs(z)>r:
                offset = x-math.copysign(r,z)
                aa += v*v
                bb += v*offset
        if aa:
            best = min(best,squared(max(lo,min(hi,-bb/aa))))
    return math.sqrt(best)



def cover_union(a,b,boxes,radius,cover_tol):
    """Conservative cover first, exact shared-axis concrete union if needed.

    A flush beam-column interface is not an exposed concrete face. With common
    OBB axes, partition the capsule bounding box at concrete faces and compare
    segment distance to each *uncovered* cell. For unrelated orientations an
    eroded-per-host union is sufficient but not necessary; fail closed rather
    than invent safe cover. The common-axis fallback uses the largest required
    clear cover, conservative when hosts differ.
    """
    intervals=[safe_interval(a,b,box,radius,cover_tol) for box in boxes]
    if fully_covered([v for v in intervals if v is not None]):
        return True,"host_eroded_union"
    frame=boxes[0]
    axes=frame["axes"]
    pad=radius+max(0.0,max(box["cover"] for box in boxes)-cover_tol)
    a,b=local(a,frame),local(b,frame)
    bounds=[]
    for box in boxes:
        # Match only exact axis directions (including sign/permutation).
        # Approximate bounding boxes could overstate cover at rotated corners.
        permutation=[]
        for axis in axes:
            matches=[i for i,other in enumerate(box["axes"])
                     if other==axis or tuple(-v for v in other)==axis]
            if len(matches)!=1:
                return False,"misaligned host axes; conservative cover proof failed"
            permutation.append(matches[0])
        if len(set(permutation))!=3:
            return False,"invalid host-axis permutation"
        c=local(box["center"],frame)
        half=tuple(box["half"][i] for i in permutation)
        bounds.append((tuple(x-h for x,h in zip(c,half)),tuple(x+h for x,h in zip(c,half))))
    lo=tuple(min(x,y)-pad for x,y in zip(a,b))
    hi=tuple(max(x,y)+pad for x,y in zip(a,b))
    bounds=[(ll,hh) for ll,hh in bounds if all(ll[d]<=hi[d] and hh[d]>=lo[d] for d in range(3))]
    knots=[]
    for d in range(3):
        knots.append(sorted({lo[d],hi[d]}|{v[d] for pair in bounds for v in pair if lo[d]<v[d]<hi[d]}))
    n=math.prod(len(k)-1 for k in knots)
    if n>100000:
        return False,"common-axis concrete union exceeds 100000-cell proof budget"
    for xl,xh in zip(knots[0],knots[0][1:]):
        for yl,yh in zip(knots[1],knots[1][1:]):
            for zl,zh in zip(knots[2],knots[2][1:]):
                cell_lo,cell_hi=(xl,yl,zl),(xh,yh,zh)
                center=tuple((x+y)/2 for x,y in zip(cell_lo,cell_hi))
                if any(all(l[d]<=center[d]<=h[d] for d in range(3)) for l,h in bounds):
                    continue
                cell={"center":center,"half":tuple((y-x)/2 for x,y in zip(cell_lo,cell_hi)),
                      "axes":((1,0,0),(0,1,0),(0,0,1))}
                if segment_box_distance(a,b,cell)<pad-EPS:
                    return False,"segment cover capsule reaches exposed concrete boundary"
    return True,"common_axis_host_union"


def point_segment_distance(p,a,b):
    ab = sub(b,a)
    denom = dot(ab,ab)
    t = max(0.0,min(1.0,dot(sub(p,a),ab)/denom)) if denom else 0.0
    return length(sub(p,add(a,mul(ab,t))))


def segment_distance(p,q,r,s):
    """Minimum segment centerline distance: edges plus interior stationary point."""
    best = min(point_segment_distance(p,r,s),point_segment_distance(q,r,s),
               point_segment_distance(r,p,q),point_segment_distance(s,p,q))
    u,v,w = sub(q,p),sub(s,r),sub(p,r)
    # Triple products avoid cancellation of nearly equal dot products in
    # parallel/nearly-parallel lines; endpoint minima cover the parallel case.
    def cross(a,b):
        return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    n=cross(u,v)
    den=dot(n,n)
    if den>0:
        t,z=dot(cross(v,w),n)/den,dot(cross(u,w),n)/den
        if 0<=t<=1 and 0<=z<=1:
            best = min(best,length(sub(add(p,mul(u,t)),add(r,mul(v,z)))))
    return best


class Check:
    def __init__(self,key,name):
        self.data = {"id":key,"name":name,"status":"PASS","checked":0,
                     "violation_count":0,"violations":[]}

    def count(self,n=1):
        self.data["checked"] += n

    def fail(self,message,**details):
        self.data["status"] = "FAIL"
        self.data["violation_count"] += 1
        if len(self.data["violations"]) < MAX_SAMPLES:
            self.data["violations"].append({"message":message,**details})

    def report(self):
        self.data["sample_truncated"] = self.data["violation_count"] > len(self.data["violations"])
        return self.data


def parse_manifest(raw,default_cover):
    raw = require_obj(raw,"manifest")
    if type(raw.get("schema_version")) is not int or raw["schema_version"]!=1:
        raise ValueError("schema_version must equal 1")
    if raw.get("units")!="m":
        raise ValueError("units must be m (metres)")
    raw_batches=unique_records(array(raw,"batches",nonempty=True),"batches")
    raw_hosts=unique_records(array(raw,"hosts",nonempty=True),"hosts")
    raw_bars=unique_records(array(raw,"bars",nonempty=True),"bars")
    raw_voids=unique_records(array(raw,"voids"),"voids")
    hosts={}
    for key,row in raw_hosts.items():
        identifier(row.get("kind"),f"host {key}.kind")
        hosts[key]=read_obb(row,f"host {key}",cover=default_cover)
    voids={}
    for key,row in raw_voids.items():
        if row.get("kind") not in ("slab_opening","lintel"):
            raise ValueError(f"void {key}: expected slab_opening or lintel exclusion volume")
        voids[key]=read_obb(row,f"void {key}")
    batches={}
    for key,row in raw_batches.items():
        if type(row.get("normal_pass")) is not bool:
            raise ValueError(f"batch {key}.normal_pass must be boolean")
        mesh_type=identifier(row.get("mesh_type"),f"batch {key}.mesh_type")
        batches[key]={"normal_pass":row["normal_pass"],"mesh_type":mesh_type}
    bars={}
    for key,row in raw_bars.items():
        kind=row.get("kind")
        if kind not in ("primary_beam","secondary_column","other"):
            raise ValueError(f"bar {key}.kind: expected primary_beam, secondary_column or other")
        host_ids=array(row,"host_ids",nonempty=True)
        host_ids=[identifier(x,f"bar {key}.host_ids") for x in host_ids]
        if len(host_ids)!=len(set(host_ids)) or any(h not in hosts for h in host_ids):
            raise ValueError(f"bar {key}: duplicate or unknown host ID(s)")
        # Require the source concrete family as well as the associated target.
        if kind=="primary_beam" and not any(hosts[h]["kind"]=="beam" for h in host_ids):
            raise ValueError(f"bar {key}: primary beam requires a beam host")
        if kind=="secondary_column" and not any(hosts[h]["kind"] in ("column","secondary_column") for h in host_ids):
            raise ValueError(f"bar {key}: secondary column requires a column host")
        radius=finite(row.get("diameter"),f"bar {key}.diameter",positive=True)/2
        if radius<=EPS:
            raise ValueError(f"bar {key}: diameter below geometric resolution")
        segments=[]
        for i,seg in enumerate(array(row,"segments",nonempty=True)):
            seg=require_obj(seg,f"bar {key}.segments[{i}]")
            batch_id=identifier(seg.get("batch_id"),f"bar {key}.segments[{i}].batch_id")
            if batch_id not in batches:
                raise ValueError(f"bar {key}: unknown batch {batch_id}")
            segments.append((vector(seg.get("start"),f"bar {key}.start"),
                             vector(seg.get("end"),f"bar {key}.end"),batch_id))
        default_ends = ["start","end"] if kind=="primary_beam" else (["start"] if kind=="secondary_column" else [])
        required=row.get("required_anchors",default_ends)
        if (not isinstance(required,list) or any(x not in ("start","end") for x in required)
                or len(required)!=len(set(required)) or bool(required)!=(kind!="other")):
            raise ValueError(f"bar {key}.required_anchors: invalid endpoint list")
        if required != default_ends:
            identifier(row.get("anchor_scope_reason"),f"bar {key}.anchor_scope_reason")
        bars[key]={"kind":kind,"hosts":host_ids,"radius":radius,
                   "segments":segments,"required_anchors":required}
    links={}
    for i,row in enumerate(array(raw,"continuity")):
        row=require_obj(row,f"continuity[{i}]")
        key=identifier(row.get("bar_id"),f"continuity[{i}].bar_id")
        end=row.get("endpoint")
        kind=row.get("kind")
        if key not in bars or end not in ("start","end"):
            raise ValueError(f"continuity[{i}]: unknown bar or endpoint")
        expected={"primary_beam":"primary_beam_column","secondary_column":"secondary_column_pedestal"}.get(bars[key]["kind"])
        if expected is None or kind!=expected or end not in bars[key]["required_anchors"]:
            raise ValueError(f"continuity[{i}]: wrong continuity kind or out-of-scope endpoint")
        if (key,end) in links:
            raise ValueError(f"continuity[{i}]: duplicate anchor for {key}:{end}")
        target_id=identifier(row.get("target_host_id"),f"continuity[{i}].target_host_id")
        expected_hosts = ("column","secondary_column") if kind=="primary_beam_column" else ("pedestal",)
        if target_id not in bars[key]["hosts"] or hosts[target_id]["kind"] not in expected_hosts:
            raise ValueError(f"continuity[{i}]: target host must be declared and match {expected_hosts}")
        links[key,end]=(target_id,vector(row.get("target"),f"continuity[{i}].target"))
    return batches,hosts,bars,links,voids


def audit(raw,*,max_batches=8,anchor_tol=.02,cover_tol=.002,
          min_bar_clearance=0.0,default_cover=.02):
    checks={key:Check(key,name) for key,name in CHECKS}
    try:
        if type(max_batches) is not int or max_batches<=0:
            raise ValueError("max_batches must be a positive integer")
        anchor_tol=finite(anchor_tol,"anchor_tol",minimum=0)
        cover_tol=finite(cover_tol,"cover_tol",minimum=0)
        min_bar_clearance=finite(min_bar_clearance,"min_bar_clearance",minimum=0)
        default_cover=finite(default_cover,"default_cover",minimum=0)
        batches,hosts,bars,links,voids=parse_manifest(raw,default_cover)
    except ValueError as exc:
        return invalid_report(str(exc))

    degeneracy=checks["degeneracy_and_batches"]
    normal={key for key,b in batches.items() if b["normal_pass"]}
    degeneracy.count(len(batches))
    if not normal or len(normal)>max_batches:
        degeneracy.fail("normal-pass batch count outside allowed range",actual=len(normal),maximum=max_batches)
    for key in sorted(normal):
        if batches[key]["mesh_type"]!="InstancedMesh":
            degeneracy.fail("normal-pass rebar batch is not InstancedMesh",batch_id=key)
    used=set()
    segments=[]
    for key,bar in bars.items():
        prior=None
        prior_direction=None
        seen=set()
        radius=bar["radius"]
        for i,(a,b,batch_id) in enumerate(bar["segments"]):
            degeneracy.count()
            used.add(batch_id)
            if batch_id not in normal:
                degeneracy.fail("bar segment mapped to non-normal-pass batch",bar_id=key,segment=i,batch_id=batch_id)
            direction=sub(b,a)
            if length(direction)<=EPS:
                degeneracy.fail("zero-length/degenerate rebar segment",bar_id=key,segment=i)
            if prior is not None and length(sub(a,prior))>CHAIN_TOL:
                degeneracy.fail("disconnected ordered bar segments",bar_id=key,segment=i,gap=length(sub(a,prior)))
            edge=tuple(sorted((a,b)))
            if edge in seen:
                degeneracy.fail("duplicate/reversed rebar segment",bar_id=key,segment=i)
            seen.add(edge)
            if prior_direction is not None:
                scale=length(prior_direction)*length(direction)
                if scale and dot(prior_direction,direction)/scale < -1+1e-9:
                    degeneracy.fail("bar segment doubles back on same centerline",bar_id=key,segment=i)
            prior=b
            prior_direction=direction
            segments.append((key,i,a,b,radius))
    for key in sorted(normal-used):
        degeneracy.fail("normal-pass batch has no mapped bar segments",batch_id=key)

    # The target is the verified design anchor coordinate, not an inferred
    # required development length. Host family and cover are independently
    # enforced, and no PASS is possible with missing required anchors.
    for key,bar in bars.items():
        kind=bar["kind"]
        if kind=="other":
            continue
        ck=checks["primary_beam_column_continuity" if kind=="primary_beam" else "secondary_column_pedestal_continuity"]
        for end in bar["required_anchors"]:
            ck.count()
            if (key,end) not in links:
                ck.fail("required anchor evidence missing",bar_id=key,endpoint=end)
                continue
            target_id,target=links[key,end]
            endpoint=bar["segments"][0][0] if end=="start" else bar["segments"][-1][1]
            gap=length(sub(target,endpoint))
            if gap>anchor_tol+EPS:
                ck.fail("endpoint misses verified anchor target",bar_id=key,endpoint=end,gap=gap,tolerance=anchor_tol)
            box=hosts[target_id]
            if safe_interval(target,target,box,bar["radius"],cover_tol) is None or safe_interval(endpoint,endpoint,box,bar["radius"],cover_tol) is None:
                ck.fail("anchor/endpoint outside target concrete cover envelope",bar_id=key,endpoint=end,target_host_id=target_id)

    # Broad-phase expanded AABB sweep prunes spatially disjoint segment pairs.
    # Each candidate is evaluated with exact segment distance; only separate
    # bars are compared (within-bar adjacent segments naturally meet).
    collision=checks["joint_crown_collision"]
    sweep=[]
    for key,i,a,b,r in segments:
        pad=r+min_bar_clearance/2
        lo=tuple(min(x,y)-pad for x,y in zip(a,b))
        hi=tuple(max(x,y)+pad for x,y in zip(a,b))
        sweep.append((lo,hi,key,i,a,b,r))
    sweep.sort(key=lambda x:(x[0][0],x[2],x[3]))
    active=[]
    for lo,hi,key,i,a,b,r in sweep:
        active=[item for item in active if item[1][0]>=lo[0]-EPS]
        for vlo,vhi,vkey,j,c,d,rr in active:
            if key==vkey or any(hi[k]<vlo[k]-EPS or vhi[k]<lo[k]-EPS for k in (1,2)):
                continue
            collision.count()
            clearance=segment_distance(a,b,c,d)-r-rr
            if clearance<min_bar_clearance-EPS:
                collision.fail("inter-bar collision or insufficient clearance",bar_id=key,segment=i,
                               other_bar_id=vkey,other_segment=j,clearance=clearance,minimum=min_bar_clearance)
        active.append((lo,hi,key,i,a,b,r))

    void_check=checks["slab_opening_and_lintel_exclusion"]
    cover_check=checks["concrete_envelope_and_cover"]
    for key,i,a,b,r in segments:
        for vid,box in voids.items():
            void_check.count()
            dist=segment_box_distance(a,b,box)
            # Tiny bars must not evade exclusion if their centerline enters
            # the interior. The tolerance only permits shallow boundary noise.
            tolerance=min(DEFAULT_VOID_TOL,min(box["half"])/2,r/2)
            deep=tuple(h-tolerance for h in box["half"])
            deep_interval=segment_box_interval(local(a,box),local(b,box),deep)
            if dist<r-tolerance-EPS or deep_interval is not None:
                void_check.fail("bar intersects excluded void",bar_id=key,segment=i,void_id=vid,
                                distance=dist,radius=r,tolerance=tolerance)
        cover_check.count()
        ok,proof=cover_union(a,b,[hosts[h] for h in bars[key]["hosts"]],r,cover_tol)
        if not ok:
            cover_check.fail("segment not continuously inside cover-safe concrete host envelope",
                             bar_id=key,segment=i,host_ids=bars[key]["hosts"],radius=r,cover_tolerance=cover_tol,reason=proof)
    reports=[checks[key].report() for key,_ in CHECKS]
    return {"status":"PASS" if all(c["status"]=="PASS" for c in reports) else "FAIL",
            "schema_version":1,"units":"m","checks":reports,
            "bar_count":len(bars),"segment_count":len(segments),"normal_pass_batches":len(normal),
            "limits":{"max_batches":max_batches,"anchor_tol":anchor_tol,"cover_tol":cover_tol,
                      "min_bar_clearance":min_bar_clearance,"default_cover":default_cover,
                      "void_tol":DEFAULT_VOID_TOL},
            "scope":"Supplied rebar geometry only; not structural or code certification."}


def invalid_report(message):
    return {"status":"FAIL","schema_version":1,"error":message,"checks":[
        {"id":key,"name":name,"status":"INVALID","checked":0,
         "violation_count":0,"violations":[],"sample_truncated":False} for key,name in CHECKS]}


def unique_pairs(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            raise ValueError(f"duplicate JSON key: {k}")
        result[k]=v
    return result


def reject_constant(value):
    raise ValueError(f"non-finite JSON constant: {value}")


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebar-json",required=True,type=Path,help="schema v1 rebar manifest, units m")
    parser.add_argument("--max-batches",type=int,default=8)
    parser.add_argument("--anchor-tol",type=float,default=.02)
    parser.add_argument("--cover-tol",type=float,default=.002)
    parser.add_argument("--min-bar-clearance",type=float,default=0.0)
    parser.add_argument("--default-cover",type=float,default=.02)
    parser.add_argument("--json",action="store_true",help="write structured report to stdout")
    parser.add_argument("--strict",action="store_true",help="exit 1 on any failed/malformed audit")
    args=parser.parse_args(argv)
    try:
        raw=json.loads(args.rebar_json.read_text(encoding="utf-8"),
                       object_pairs_hook=unique_pairs,parse_constant=reject_constant)
        report=audit(raw,max_batches=args.max_batches,anchor_tol=args.anchor_tol,
                     cover_tol=args.cover_tol,min_bar_clearance=args.min_bar_clearance,
                     default_cover=args.default_cover)
    except (OSError,ValueError,UnicodeError,RecursionError,OverflowError) as exc:
        report=invalid_report(str(exc))
    if args.json:
        print(json.dumps(report,indent=2,allow_nan=False))
    else:
        print("REBAR AUDIT:",report["status"])
        if "error" in report:
            print(report["error"])
        for c in report["checks"]:
            print(f"{c['id']}: {c['status']} ({c['checked']} checked, {c['violation_count']} violations)")
            for item in c["violations"]:
                print(" -",json.dumps(item,allow_nan=False))
    return 1 if args.strict and report["status"]!="PASS" else 0


if __name__=="__main__":
    sys.exit(main())
