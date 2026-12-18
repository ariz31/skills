#!/usr/bin/env python3
"""Read-only Three.js depth/coplanarity audit. Static evidence is not GPU proof."""
import argparse
import json
from itertools import combinations, product
import math
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

# Reference non-chunked capacity; automatic spatial routing begins much earlier.
MAX_TRIANGLES = 60000
AUTO_SPATIAL_THRESHOLD = 512
MAX_CHUNK_SIZE = 20000
MAX_TOTAL_TRIANGLES = 250000  # fail closed rather than exhaust browser/Python memory
MAX_COMPARISONS = 3000000
MAX_BROAD_PHASE_CHECKS = 10000000
DEFAULT_CHUNK_SIZE = 32


class Evidence(HTMLParser):
    """Extract the explicit, generated scene manifest, not arbitrary JS."""
    def __init__(self):
        super().__init__()
        self.active = False
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("id") == "zfight-audit":
            if attrs.get("type") != "application/json":
                raise ValueError("zfight-audit must be application/json")
            self.active = True
            self.blocks.append("")

    def handle_endtag(self, tag):
        if tag == "script":
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.blocks[-1] += data


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2],
            a[0]*b[1]-a[1]*b[0])


def unit(v):
    n = math.sqrt(dot(v, v))
    return tuple(x/n for x in v) if n > 1e-15 else None


def orient(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def area(poly):
    if len(poly) < 3:
        return 0.0
    return abs(sum(orient(poly[0], poly[i], poly[i+1])
                   for i in range(1, len(poly)-1)))/2


def intersection(a, b):
    """Convex triangle clipping in a shared 2D plane."""
    poly = list(a)
    sign = 1 if orient(*b) >= 0 else -1
    for i in range(3):
        u, v = b[i], b[(i+1)%3]
        out = []
        if not poly:
            return 0.0
        for p, q in zip(poly, poly[1:]+poly[:1]):
            dp, dq = sign*orient(u, v, p), sign*orient(u, v, q)
            if dp >= 0:
                out.append(p)
            if (dp >= 0) != (dq >= 0):
                t = dp/(dp-dq)
                out.append(tuple(x+t*(y-x) for x, y in zip(p, q)))
        poly = out
    return area(poly)


def finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def bounds_overlap(lo, hi, olo, ohi, eps):
    return all(hi[i] + eps >= olo[i] and ohi[i] + eps >= lo[i]
               for i in range(3))


class SpatialChunk:
    """Disjoint triangle membership, overlapping world AABBs; no centroid-only pruning."""

    def __init__(self, triangles, size):
        self.lo = tuple(min(t[0][i] for t in triangles) for i in range(3))
        self.hi = tuple(max(t[1][i] for t in triangles) for i in range(3))
        self.count = len(triangles)
        name = triangles[0][4]["id"]
        self.mesh_id = name if all(t[4]["id"] == name for t in triangles) else None
        self.children = None
        self.triangles = triangles
        if self.count > size:
            # Split by median center on the widest center axis. Child bounds include
            # each whole triangle, even long diagonals crossing the split plane.
            centers = [(min(t[0][i] + t[1][i] for t in triangles),
                        max(t[0][i] + t[1][i] for t in triangles)) for i in range(3)]
            axis = max(range(3), key=lambda i: centers[i][1] - centers[i][0])
            triangles.sort(key=lambda t: t[0][axis] + t[1][axis])
            middle = self.count // 2
            self.children = (SpatialChunk(triangles[:middle], size),
                             SpatialChunk(triangles[middle:], size))
            self.triangles = None


def spatial_pairs(triangles, eps, chunk_size):
    """Visit every unordered candidate pair once, including neighboring chunks.

    Inclusive epsilon-expanded bounds are a conservative broad phase. Leaf
    membership is disjoint, so intersecting chunk bounds cannot double-count
    triangle-pair area. Walk both within-chunk and between-chunk pairs.
    """
    if not triangles:
        return
    root = SpatialChunk(list(triangles), chunk_size)
    broad_checks = 0

    def tick():
        nonlocal broad_checks
        broad_checks += 1
        if broad_checks > MAX_BROAD_PHASE_CHECKS:
            raise ValueError("Spatial broad-phase limit exceeded; coverage incomplete")

    def leaf_pairs(candidates):
        for a, b in candidates:
            tick()
            if a[4]["id"] != b[4]["id"] and bounds_overlap(a[0], a[1], b[0], b[1], eps):
                yield a, b

    def visit(a, b):
        tick()
        if a.mesh_id is not None and a.mesh_id == b.mesh_id:
            return  # original same material-group exemption
        if not bounds_overlap(a.lo, a.hi, b.lo, b.hi, eps):
            return
        if a is b:
            if a.children:
                left, right = a.children
                yield from visit(left, left)
                yield from visit(left, right)
                yield from visit(right, right)
            else:
                yield from leaf_pairs(combinations(a.triangles, 2))
        elif a.children and (not b.children or a.count >= b.count):
            for child in a.children:
                yield from visit(child, b)
        elif b.children:
            for child in b.children:
                yield from visit(a, child)
        else:
            yield from leaf_pairs(product(a.triangles, b.triangles))

    yield from visit(root, root)


def sweep_pairs(triangles, eps):
    """Retain the legacy sweep for normal-sized scenes."""
    active = []
    for current in sorted(triangles, key=lambda t: t[0][0]):
        active = [t for t in active if t[1][0] + eps >= current[0][0]]
        for other in active:
            yield current, other
        active.append(current)


def audit(data, eps, area_eps, chunk_size=None):
    if chunk_size is not None and (type(chunk_size) is not int or chunk_size <= 0 or
                                   chunk_size > MAX_CHUNK_SIZE):
        raise ValueError("Chunk size must be an integer in [1, 20000]")
    errors = []
    warnings = []
    if not isinstance(data, dict) or not isinstance(data.get("camera"), dict) or not isinstance(data.get("meshes"), list):
        raise ValueError("Invalid scene evidence schema")
    camera = data["camera"]
    near, far = camera["near"], camera["far"]
    log = camera.get("logarithmic_depth_buffer") is True
    perspective = camera.get("perspective", True)
    if type(perspective) is not bool or type(camera.get("logarithmic_depth_buffer", False)) is not bool:
        raise ValueError("Camera flags must be boolean")
    span = data.get("span_m", 0)
    if not finite(span) or span < 0:
        raise ValueError("Invalid scene span")
    valid = finite(near) and finite(far) and far > near and (near > 0 if perspective else near >= 0)
    ratio = far/near if valid and near > 0 else None
    if ratio is not None and not finite(ratio):
        raise ValueError("Nonfinite camera clipping ratio")
    needs_log = perspective and ((ratio is not None and ratio > 10000)
                                or span > 100 or data.get("thin_layers") is True)
    if not valid:
        raise ValueError("Invalid camera clipping range")
    if needs_log and not log:
        errors.append("Logarithmic depth required by scene/frustum budget")
    if perspective and ratio is not None and ratio > 10000:
        warnings.append("Frustum ratio exceeds target; verify near/far and GPU behavior")
    if log and data.get("custom_shader"):
        warnings.append("Custom shader logarithmic-depth compatibility unverified")
    if data.get("shadow_enabled") and not data.get("shadow_normal_bias"):
        warnings.append("Shadow normalBias not evidenced; inspect acne/contact shadows")
    camera_checks = {"near": near, "far": far, "ratio": ratio,
                     "logarithmic_depth_buffer": log, "status": "FAIL" if errors else "PASS"}
    if data.get("unsupported"):
        errors.append("Unsupported/incomplete scene: " + str(data["unsupported"]))
    if data.get("complete") is not True:
        errors.append("Complete scene coverage not declared")
    triangles = []
    triangle_count = 0
    seen = set()
    for mesh in data["meshes"]:
        if not isinstance(mesh, dict) or not isinstance(mesh.get("triangles"), list):
            raise ValueError("Invalid mesh evidence")
        name = mesh["id"]
        if not isinstance(name, str) or not name or name in seen:
            raise ValueError("Mesh IDs must be nonempty and unique")
        seen.add(name)
        for flag in ("transparent", "depth_write", "primary", "allow_coplanar"):
            if flag in mesh and type(mesh[flag]) is not bool:
                raise ValueError("Mesh flags must be boolean: " + name)
        offset = mesh.get("offset", [0, 0])
        if not isinstance(offset, list) or len(offset) != 2 or not all(finite(v) for v in offset):
            raise ValueError("Invalid polygon offset: " + name)
        if "object_id" in mesh and (not isinstance(mesh["object_id"], str) or not mesh["object_id"]):
            raise ValueError("Invalid object ID: " + name)
        if mesh.get("transparent") or mesh.get("depth_write") is False:
            warnings.append("Separate visual transparency/sorting check: " + name)
            continue
        triangle_count += len(mesh["triangles"])
        if triangle_count > MAX_TOTAL_TRIANGLES:
            raise ValueError("Total triangle safety limit exceeded; coverage incomplete")
        for tri in mesh["triangles"]:
            if not isinstance(tri, list) or len(tri) != 3 or any(not isinstance(p, list) or len(p) != 3 or not all(finite(v) and abs(v) <= 1e9 for v in p) for p in tri):
                raise ValueError("Invalid world triangle")
            n = unit(cross(sub(tri[1], tri[0]), sub(tri[2], tri[0])))
            if n is None:
                errors.append("Degenerate triangle: " + name)
                continue
            mins = tuple(min(p[i] for p in tri) for i in range(3))
            maxs = tuple(max(p[i] for p in tri) for i in range(3))
            triangles.append((mins, maxs, n, tri, mesh))
    if not triangles:
        errors.append("No opaque depth-writing triangles evidenced")
    pairs = {}
    comparisons = 0
    candidates = (spatial_pairs(triangles, eps, chunk_size or DEFAULT_CHUNK_SIZE)
                  if chunk_size is not None or len(triangles) > AUTO_SPATIAL_THRESHOLD
                  else sweep_pairs(triangles, eps))
    for current, other in candidates:
        lo, hi, n, tri, mesh = current
        olo, ohi, on, ot, om = other
        # Audit across distinct material groups even within one object. A shared
        # object_id is metadata, never a blanket overlap exemption.
        if mesh["id"] == om["id"]:
            continue
        if not bounds_overlap(lo, hi, olo, ohi, eps):
            continue
        comparisons += 1
        if comparisons > MAX_COMPARISONS:
            raise ValueError("Comparison limit exceeded; coverage incomplete")
        if abs(dot(n, on)) <= 0.999:
            continue
        delta = max(max(abs(dot(n, sub(p, tri[0]))) for p in ot),
                    max(abs(dot(on, sub(p, ot[0]))) for p in tri))
        if delta > eps:
            continue
        axis = max(range(3), key=lambda i: abs(n[i]))
        indices = [i for i in range(3) if i != axis]
        proj = lambda t: [tuple(p[i] for i in indices) for p in t]
        overlap = intersection(proj(tri), proj(ot))/abs(n[axis])
        if overlap <= 0:
            continue
        key = tuple(sorted((mesh["id"], om["id"])))
        distinct = mesh.get("offset", [0, 0]) != om.get("offset", [0, 0])
        def overlay(m):
            return (m.get("primary") is False and m.get("allow_coplanar") is True
                    and isinstance(m.get("reason"), str) and bool(m["reason"].strip()))
        mitigated = distinct and (overlay(mesh) or overlay(om))
        row = pairs.setdefault(key, {"mesh_a": key[0], "mesh_b": key[1],
            "axis": "xyz"[axis], "delta_m": delta, "overlap_area_m2": 0.0,
            "polygon_offset_distinct": distinct, "severity": "REVIEW" if mitigated else "CRITICAL",
            "reason": (mesh.get("reason") if overlay(mesh) else om.get("reason")) if mitigated else None})
        row["overlap_area_m2"] += overlap
        if not finite(row["overlap_area_m2"]):
            raise ValueError("Nonfinite overlap area")
        row["delta_m"] = min(row["delta_m"], delta)
    rows = [r for r in pairs.values() if r["overlap_area_m2"] > area_eps or r["delta_m"] <= 1e-12]
    if any(r["severity"] == "CRITICAL" for r in rows):
        errors.append("Unmitigated coplanar opaque overlap")
    if any(r["severity"] == "REVIEW" for r in rows):
        warnings.append("Intentional overlay exemption needs visual confirmation")
    return {"camera_checks": camera_checks, "coplanar_pairs": rows,
            "errors": errors, "warnings": warnings, "triangles_checked": len(triangles),
            "verdict": "FAIL" if errors else "PASS"}


# Explicit scene hook: window.__zfightAuditContext = {scene, camera, renderer, thinLayers}.
# This probe reads world-space buffer triangles, material groups and instance transforms.
PROBE = r"""() => {
 const c = window.__zfightAuditContext;
 if (!c || !c.scene || !c.camera || !c.renderer) throw Error('Missing __zfightAuditContext');
 const {scene, camera, renderer} = c, meshes = [], unsupported = [];
 let count = 0, custom = false, shadow = false, bias = false;
 const min = [Infinity,Infinity,Infinity], max = [-Infinity,-Infinity,-Infinity];
 const world = (p,m) => p.applyMatrix4(m).toArray();
 scene.updateMatrixWorld(true);
 scene.traverseVisible(o => {
   if (o.isLight && o.castShadow) {shadow=true; bias ||= !!o.shadow?.normalBias;}
   if (!o.isMesh) return;
   if (!o.layers.test(camera.layers)) return;
   if (o.isSkinnedMesh || o.isBatchedMesh || o.morphTargetInfluences?.some(x=>x!==0)) {
     unsupported.push(o.name||o.uuid); return;
   }
   const g=o.geometry, pos=g?.attributes?.position;
   if (!pos || !g.isBufferGeometry) {unsupported.push(o.name||o.uuid);return;}
   const index=g.index, total=index?index.count:pos.count;
   const groups=Array.isArray(o.material)?g.groups:[{start:0,count:total,materialIndex:0}];
   if (!groups.length) {unsupported.push(o.name||o.uuid);return;}
   for(let i=0;i<(o.isInstancedMesh?o.count:1);i++){
     const matrix=o.matrixWorld.clone();
     if(o.isInstancedMesh){const m=matrix.clone();o.getMatrixAt(i,m);matrix.multiply(m);}
     for(let j=0;j<groups.length;j++){
       const group=groups[j], mat=Array.isArray(o.material)?o.material[group.materialIndex]:o.material;
       if(!mat || !mat.visible || mat.depthTest===false) continue;
       custom ||= !!mat.isShaderMaterial;
       if(mat.clippingPlanes?.length || mat.displacementMap || mat.alphaTest>0 || mat.isShaderMaterial){
         unsupported.push(o.name||o.uuid);continue;
       }
       const start=Math.max(group.start,g.drawRange.start);
       const end=Math.min(group.start+group.count,g.drawRange.start+g.drawRange.count,total);
       if(start%3 || end%3){unsupported.push(o.name||o.uuid);continue;}
       const triangles=[];
       if(!mat.transparent && mat.depthWrite) for(let k=start;k+2<end;k+=3){
         if(++count>__MAX_TOTAL_TRIANGLES__) throw Error('Total triangle safety limit exceeded; coverage incomplete');
         const tri=[];
         for(let l=0;l<3;l++){
           const p=o.position.clone().fromBufferAttribute(pos,index?index.getX(k+l):k+l);
           const v=world(p,matrix);tri.push(v);
           for(let a=0;a<3;a++){min[a]=Math.min(min[a],v[a]);max[a]=Math.max(max[a],v[a]);}
         }
         triangles.push(tri);
       }
       meshes.push({id:o.uuid+':'+i+':'+j, object_id:o.uuid+':'+i,
         name:o.name, triangles, transparent:mat.transparent, depth_write:mat.depthWrite,
         offset:mat.polygonOffset?[mat.polygonOffsetFactor,mat.polygonOffsetUnits]:[0,0],
         primary:o.userData.primary!==false, allow_coplanar:o.userData.allowCoplanar===true,
         reason:o.userData.coplanarReason||''});
     }
   }
 });
 return {complete:true, unsupported, meshes, camera:{near:camera.near,far:camera.far,
   perspective:!!camera.isPerspectiveCamera,logarithmic_depth_buffer:!!renderer.capabilities.logarithmicDepthBuffer},
   span_m:count?Math.hypot(...max.map((v,i)=>v-min[i])):0, thin_layers:!!c.thinLayers,
   custom_shader:custom,shadow_enabled:shadow,shadow_normal_bias:bias};
}""".replace("__MAX_TOTAL_TRIANGLES__", str(MAX_TOTAL_TRIANGLES))


def runtime(path):
    # Optional dependency, only with explicit --runtime. Use trusted local artifacts.
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(path.resolve().as_uri(), wait_until="load", timeout=30000)
            page.wait_for_function("Boolean(window.__zfightAuditContext)", timeout=10000)
            return page.evaluate(PROBE)
        finally:
            browser.close()


def static(path):
    source = path.read_text(encoding="utf-8")
    parser = Evidence()
    parser.feed(source)
    if len(parser.blocks) != 1:
        raise ValueError("Exactly one generated zfight-audit JSON manifest required; arbitrary JS geometry unverified")
    if parser.active:
        raise ValueError("Unclosed scene manifest")
    def reject_constant(value):
        raise ValueError("Nonfinite JSON constant: " + value)
    data = json.loads(parser.blocks[0], parse_constant=reject_constant)
    # Recognize literal PerspectiveCamera near/far and cross-check declared evidence.
    pattern = r"(?:THREE\.)?PerspectiveCamera\s*\(\s*[^,]+,\s*[^,]+,\s*([0-9.eE+-]+)\s*,\s*([0-9.eE+-]+)\s*\)"
    literals = re.findall(pattern, source)
    if len(literals) == 1:
        near, far = map(float, literals[0])
        if near != data["camera"]["near"] or far != data["camera"]["far"]:
            raise ValueError("Literal camera disagrees with static manifest")
    if re.search(r"logarithmicDepthBuffer\s*:\s*true\b", source) and not data["camera"].get("logarithmic_depth_buffer"):
        raise ValueError("Renderer literal disagrees with static manifest")
    return data


def self_test():
    from tempfile import TemporaryDirectory
    def mesh(name, z):
        return {"id":name,"triangles":[[[0,0,z],[1,0,z],[0,1,z]]]}
    base = {"complete":True,"camera":{"near":0.2,"far":400},"meshes":[mesh("wall",0),mesh("column",0)]}
    with TemporaryDirectory() as directory:
        path = Path(directory)/"fixture.html"
        for z, expected in [(0,"FAIL"),(0.025,"PASS")]:
            base["meshes"][1] = mesh("column",z)
            path.write_text('<script type="application/json" id="zfight-audit">'+json.dumps(base)+'</script>',encoding="utf-8")
            result = audit(static(path),0.001,0.0001)
            assert result["verdict"] == expected, result
        base["meshes"][1] = mesh("column",0.025)
        base["camera"]["far"] = 10000
        assert audit(base,0.001,0.0001)["verdict"] == "FAIL"
        base["camera"]["far"] = 400
        base["meshes"][1] = {"id":"disjoint","triangles":[[[1,0,0],[2,0,0],[1,1,0]]]}
        assert audit(base,0.001,0.0001)["verdict"] == "PASS"
    print("4 synthetic audit cases passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        'Static: embed application/json script id="zfight-audit" generated from the same scene builder; '
        'object: complete:true, camera:{near,far,logarithmic_depth_buffer}, meshes:[{id,triangles:[[three SI world vertices]], '
        'optional object_id, transparent, depth_write, offset, primary, allow_coplanar, reason}]. '
        'Static PASS covers supplied evidence only, never runtime. Runtime requires optional Playwright Chromium '
        'and a trusted HTML exposing window.__zfightAuditContext={scene,camera,renderer,thinLayers}.'))
    parser.add_argument("--html",type=Path)
    parser.add_argument("--runtime",action="store_true")
    parser.add_argument("--strict",action="store_true",help="Return 1 on a failing/incomplete audit")
    parser.add_argument("--json-out",type=Path)
    parser.add_argument("--epsilon",type=float,default=0.001)
    parser.add_argument("--area-epsilon",type=float,default=0.0001)
    parser.add_argument("--chunk-size",type=int,help=(
        "Maximum triangles per spatial leaf (1-20000); default automatically "
        "uses 32 above 512 triangles. Overlapping AABBs retain cross-chunk pairs."))
    parser.add_argument("--self-test",action="store_true")
    a=parser.parse_args()
    if a.self_test:
        self_test()
        return 0
    if not a.html or not finite(a.epsilon) or not finite(a.area_epsilon) or a.epsilon<=0 or a.area_epsilon<0:
        parser.error("HTML and valid tolerances required")
    if a.chunk_size is not None and not 1 <= a.chunk_size <= MAX_CHUNK_SIZE:
        parser.error("--chunk-size must be in [1, 20000]")
    if a.json_out and a.json_out.resolve()==a.html.resolve():
        parser.error("JSON output must not overwrite the source")
    result={"artifact":str(a.html),"mode":"runtime" if a.runtime else "static",
            "runtime_visual_verified":False}
    try:
        result.update(audit(runtime(a.html) if a.runtime else static(a.html),a.epsilon,a.area_epsilon,a.chunk_size))
    except Exception as exc:
        result.update(verdict="FAIL",errors=[str(exc)],camera_checks={"status":"UNVERIFIED"},coplanar_pairs=[])
    try:
        output=json.dumps(result,indent=2,allow_nan=False)+"\n"
    except (ValueError, OverflowError, TypeError) as exc:
        result={"artifact":str(a.html),"mode":result["mode"],"runtime_visual_verified":False,
                "verdict":"FAIL","errors":["Invalid audit evidence: "+str(exc)],
                "camera_checks":{"status":"UNVERIFIED"},"coplanar_pairs":[]}
        output=json.dumps(result,indent=2,allow_nan=False)+"\n"
    if a.json_out:
        a.json_out.write_text(output,encoding="utf-8")
    print(output,end="")
    return 1 if a.strict and result["verdict"]!="PASS" else 0


if __name__=="__main__":
    sys.exit(main())
