#!/usr/bin/env python3
"""Check BIM viewer source, WebGL performance, plan manifests, clashes and clearances."""
import argparse
from bisect import bisect_right
from html.parser import HTMLParser
from itertools import combinations, product
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit


LAYERS = frozenset("site envelope interiors openings foundations frame slabs rebar mechanical electrical plumbing fire".split())
MODES = {str(i) for i in range(1, 8)}
ALLOWED_HOSTS = {"cdn.jsdelivr.net", "unpkg.com"}
PINNED = re.compile(r"@\d+\.\d+\.\d+(?:[-+][a-zA-Z0-9.-]+)?(?:/|$)")
IMPORT = re.compile(r'''(?:\bfrom\s*|\bimport\s*(?:\(\s*)?)["']((?:https?:)?//[^"']+)["']''')


class Viewer(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.scripts = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        self.tags.append((tag, data))
        if tag == "script":
            self.current = (data, [])
            self.scripts.append(self.current)

    def handle_endtag(self, tag):
        if tag == "script":
            self.current = None

    def handle_data(self, data):
        if self.current is not None:
            self.current[1].append(data)


def valid_src(url):
    try:
        parsed = urlsplit(url.strip())
        if not (parsed.scheme or parsed.netloc):
            return not url.startswith(("//", "\\"))
        return (parsed.scheme == "https" and parsed.netloc in ALLOWED_HOSTS
                and PINNED.search(parsed.path) is not None and not parsed.query)
    except ValueError:
        return False


def inspect(path, *, source=None):
    errors, warnings, code, urls = [], [], [], []
    viewer = Viewer()
    viewer.feed(path.read_text(encoding="utf-8") if source is None else source)
    viewer.close()
    if not any(tag == "canvas" for tag, _ in viewer.tags):
        errors.append("Missing viewer canvas")
    if not any(a.get("id") == "rebar-subfilter" for _, a in viewer.tags):
        errors.append("Missing #rebar-subfilter")
    layers = [a for tag, a in viewer.tags if tag == "input" and "data-bim-layer" in a]
    names = {a.get("name") for a in layers}
    if (len(layers) != 12 or {a["data-bim-layer"] for a in layers} != LAYERS
            or len(names) != 1 or not all(names) or any(a.get("type") != "radio" for a in layers)):
        errors.append("Expected 12 distinct same-name data-bim-layer radio controls")
    modes = [a["data-bim-xray"] for _, a in viewer.tags if "data-bim-xray" in a]
    if len(modes) != 7 or set(modes) != MODES:
        errors.append("Expected seven data-bim-xray controls (1–7)")
    for attrs, chunks in viewer.scripts:
        source = "".join(chunks)
        kind = (attrs.get("type") or "").lower()
        remote = attrs.get("src")
        if kind == "importmap":
            try:
                maps = json.loads(source)
                urls.extend(maps.get("imports", {}).values())
                for scope in maps.get("scopes", {}).values():
                    urls.extend(scope.values())
            except (ValueError, AttributeError):
                errors.append("Invalid import map")
        if kind in {"", "module", "text/javascript", "application/javascript"}:
            if remote:
                urls.append(remote)
                if valid_src(remote) and not urlsplit(remote).netloc:
                    local = (path.parent / urlsplit(remote).path).resolve()
                    if local.is_relative_to(path.parent.resolve()) and local.is_file():
                        code.append((local.read_text(encoding="utf-8"), kind == "module"))
                    else:
                        errors.append("Local script is missing or outside viewer directory: " + remote)
            elif source.strip():
                code.append((source, kind == "module"))
            urls.extend(IMPORT.findall(source))
    for source, _ in code:
        urls.extend(IMPORT.findall(source))
    for url in urls:
        if not isinstance(url, str) or not valid_src(url):
            errors.append(f"Forbidden or unpinned script dependency: {url}")
    javascript = "\n".join(source for source, _ in code)
    if not all(re.search(pattern, javascript) for pattern in (
        r"\bkeydown\b", r"\baltKey\b", r"\b(?:key|code)\b",
    )):
        errors.append("Missing static evidence of guarded Alt+1–Alt+7 keydown handling")
    if not re.search(r"\bInstancedMesh\b", javascript):
        errors.append("Missing static evidence of instanced rebar")
    node = shutil.which("node")
    if node is None:
        warnings.append("Node unavailable; JavaScript syntax not checked")
    else:
        with tempfile.TemporaryDirectory() as tmp:
            for i, (source, module) in enumerate(code, 1):
                script = Path(tmp, "check.mjs" if module else "check.cjs")
                script.write_text(source, encoding="utf-8")
                try:
                    result = subprocess.run([node, "--check", str(script)], capture_output=True, timeout=10)
                except (OSError, subprocess.TimeoutExpired):
                    errors.append(f"JavaScript syntax check unavailable for script {i}")
                else:
                    if result.returncode:
                        errors.append(f"Invalid JavaScript syntax in script {i}")
    return errors, warnings


def vector(value):
    if not isinstance(value, list) or len(value) != 3 or any(
        type(x) not in (int, float) or not math.isfinite(x) for x in value
    ):
        raise ValueError("expected three finite coordinates")
    return tuple(value)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def norm(a):
    return math.hypot(*a)


def unit(a):
    length = norm(a)
    if length <= 0 or not math.isfinite(length):
        raise ValueError("invalid vector length")
    return tuple(x / length for x in a)


def cross(a, b):
    x, y, z = a
    i, j, k = b
    return y * k - z * j, z * i - x * k, x * j - y * i


def turn(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def hull(points):
    points = sorted(set(points))
    if len(points) <= 1:
        return points

    def chain(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and turn(out[-2], out[-1], p) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    return chain(points) + chain(reversed(points))


def distance_to_hull(points):
    if len(points) == 1:
        return norm(points[0])
    edges = list(zip(points, points[1:] + points[:1]))
    if len(points) >= 3 and all(turn(a, b, (0, 0)) >= 0 for a, b in edges):
        return 0.0

    def distance(a, b):
        direction = sub(b, a)
        f = min(1, max(0, -dot(a, direction) / dot(direction, direction)))
        return math.hypot(*(x + f * y for x, y in zip(a, direction)))

    return min(distance(a, b) for a, b in edges)


def _overlap_scaled(cylinder, box):
    start, end, radius = cylinder
    center, axes, half = box
    axial = sub(end, start)
    height = norm(axial)
    axis = unit(axial)
    # Pick the least-aligned Cartesian axis for a stable perpendicular basis.
    j = min(range(3), key=lambda i: abs(axis[i]))
    radial_x = unit(cross(axis, tuple(int(i == j) for i in range(3))))
    radial_y = cross(axis, radial_x)
    relative = sub(center, start)
    corners = {}
    for bits in product((0, 1), repeat=3):
        vertex = tuple(c + sum((2 * bit - 1) * h * v[i] for bit, h, v in zip(bits, half, axes))
                       for i, c in enumerate(relative))
        corners[bits] = (dot(vertex, axis), (dot(vertex, radial_x), dot(vertex, radial_y)))
    lower, upper = min(z for z, _ in corners.values()), max(z for z, _ in corners.values())
    epsilon = 32 * math.ulp(max(abs(lower), abs(upper), height, radius))
    if upper < -epsilon or lower > height + epsilon:
        return False
    points = [p for z, p in corners.values() if -epsilon <= z <= height + epsilon]
    for bits, (z, p) in corners.items():
        for j, bit in enumerate(bits):
            if bit:
                continue
            zz, q = corners[bits[:j] + (1,) + bits[j + 1:]]
            for cap in (0, height):
                if min(z, zz) < cap < max(z, zz):
                    t = (cap - z) / (zz - z)
                    points.append(tuple(x + t * (y - x) for x, y in zip(p, q)))
    return bool(points) and distance_to_hull(hull(points)) <= radius + epsilon



def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, factor):
    return tuple(x * factor for x in a)


def finite_number(value, name, *, positive=False):
    if type(value) not in (int, float) or not math.isfinite(value) or (positive and value <= 0):
        raise ValueError(f"expected finite {'positive ' if positive else ''}{name}")
    return float(value)


def parse_box(record):
    if not isinstance(record, dict):
        raise ValueError("expected OBB object")
    center, half = vector(record["center"]), vector(record["half_extents"])
    raw_axes = record["axes"]
    if not isinstance(raw_axes, list) or len(raw_axes) != 3:
        raise ValueError("expected three OBB axes")
    axes = tuple(map(vector, raw_axes))
    if (min(half) <= 0 or any(abs(norm(a) - 1) > 1e-8 for a in axes)
            or any(abs(dot(a, b)) > 1e-8 for a, b in combinations(axes, 2))):
        raise ValueError("expected orthonormal OBB axes and positive half extents")
    # Normalize small serialization drift; reject material nonorthogonality
    # above. Construct an orthonormal basis, preserving original handedness.
    x = unit(axes[0])
    y = unit(sub(axes[1], mul(x, dot(x, axes[1]))))
    z = cross(x, y)
    if dot(z, axes[2]) < 0:
        z = mul(z, -1)
    return center, (x, y, z), half


def parse_cylinder(record):
    if not isinstance(record, dict):
        raise ValueError("expected cylinder object")
    start, end = vector(record["start"]), vector(record["end"])
    unit(sub(end, start))
    return start, end, finite_number(record["radius"], "radius", positive=True)


def primitive_id(record, identifiers):
    if not isinstance(record, dict):
        raise ValueError("expected object per primitive")
    identifier = record.get("id")
    if not isinstance(identifier, str) or not identifier.strip() or identifier in identifiers:
        raise ValueError("expected unique nonempty primitive ID")
    identifiers.add(identifier)
    return identifier


def _scaled_boxes(a, b):
    ac, aa, ah = a
    bc, ba, bh = b
    delta = sub(bc, ac)
    scale = max(*map(abs, delta), *ah, *bh)
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError("OBB displacement/scale is not representable")
    ah, bh = tuple(h / scale for h in ah), tuple(h / scale for h in bh)
    if min(ah) <= 0 or min(bh) <= 0:
        raise ValueError("OBB dimension is below numerical resolution")
    return ((0.0, 0.0, 0.0), aa, ah), (tuple(x / scale for x in delta), ba, bh), scale


def _sat(a, b):
    """15 axes: three face normals each and nine edge cross products."""
    ac, aa, ah = a
    bc, ba, bh = b
    delta = sub(bc, ac)
    for candidate in (*aa, *ba, *(cross(u, v) for u in aa for v in ba)):
        length = norm(candidate)
        if not length:  # exactly parallel axes yield no separating axis
            continue
        axis = tuple(x / length for x in candidate)
        distance = abs(dot(delta, axis))
        radius_a = sum(h * abs(dot(u, axis)) for h, u in zip(ah, aa))
        radius_b = sum(h * abs(dot(u, axis)) for h, u in zip(bh, ba))
        # Conservative roundoff margin only, relative to projected length.
        if distance > radius_a + radius_b + 16 * math.ulp(max(distance, radius_a + radius_b)):
            return False
    return True


def obb_overlaps(a, b):
    a, b, _ = _scaled_boxes(a, b)
    return _sat(a, b)


def _vertices(box):
    center, axes, half = box
    return {
        bits: tuple(c + sum((2 * bit - 1) * h * v[i] for bit, h, v in zip(bits, half, axes))
                    for i, c in enumerate(center))
        for bits in product((0, 1), repeat=3)
    }


def _edges(vertices):
    return [(p, vertices[bits[:j] + (1,) + bits[j + 1:]])
            for bits, p in vertices.items() for j, bit in enumerate(bits) if not bit]


def _point_box_distance(point, box):
    center, axes, half = box
    q = sub(point, center)
    return math.hypot(*(max(abs(dot(q, axis)) - h, 0.0) for axis, h in zip(axes, half)))


def _point_segment_distance(p, a, b):
    d = sub(b, a)
    length = norm(d)
    if not length:
        return norm(sub(p, a))
    direction = tuple(x / length for x in d)
    t = min(length, max(0.0, dot(sub(p, a), direction)))
    return norm(sub(sub(p, a), mul(direction, t)))


def _edge_distance(a, b, c, d):
    # Closest segment pair is either a boundary endpoint or the interior
    # line/line closest pair; use normalized directions to avoid a squared
    # length determinant and a cross-product determinant for nearly parallel edges.
    answer = min(_point_segment_distance(a, c, d), _point_segment_distance(b, c, d),
                 _point_segment_distance(c, a, b), _point_segment_distance(d, a, b))
    ab, cd = sub(b, a), sub(d, c)
    lab, lcd = norm(ab), norm(cd)
    if not lab or not lcd:
        return answer
    u, v = tuple(x / lab for x in ab), tuple(x / lcd for x in cd)
    n = cross(u, v)
    nn = dot(n, n)
    if nn > 0:
        w = sub(c, a)
        t = dot(cross(w, v), n) / nn
        s = dot(cross(w, u), n) / nn
        if 0 <= t <= lab and 0 <= s <= lcd:
            answer = min(answer, norm(sub(mul(u, t), add(w, mul(v, s)))))
    return answer


def obb_to_obb_distance(a, b):
    """Euclidean closest-feature separation; overlap and contact have zero gap."""
    a, b, scale = _scaled_boxes(a, b)
    if _sat(a, b):
        return 0.0
    av, bv = _vertices(a), _vertices(b)
    distance = min(*(_point_box_distance(p, b) for p in av.values()),
                   *(_point_box_distance(p, a) for p in bv.values()),
                   *(_edge_distance(p, q, r, s) for p, q in _edges(av) for r, s in _edges(bv)))
    result = distance * scale
    return finite_number(result, "OBB separation")


def _solve(matrix, rhs):
    """Tiny Gaussian elimination with pivoting; singular faces are skipped."""
    n = len(rhs)
    mat = [list(row) + [value] for row, value in zip(matrix, rhs)]
    for k in range(n):
        i = max(range(k, n), key=lambda j: abs(mat[j][k]))
        if abs(mat[i][k]) <= 1e-28:
            return None
        mat[k], mat[i] = mat[i], mat[k]
        pivot = mat[k][k]
        mat[k] = [v / pivot for v in mat[k]]
        for j in range(n):
            if j == k:
                continue
            factor = mat[j][k]
            mat[j] = [x - factor * y for x, y in zip(mat[j], mat[k])]
    return [row[-1] for row in mat]


def _closest_simplex(points):
    """Closest convex combination, enumerating all faces (at most four vertices)."""
    best = None
    for size in range(1, min(4, len(points)) + 1):
        for face in combinations(points, size):
            if size == 1:
                weights = [1.0]
            else:
                origin = face[0]
                basis = [sub(p, origin) for p in face[1:]]
                # Normalize each column to retain small, valid simplex features.
                lengths = [norm(v) for v in basis]
                if any(length == 0 for length in lengths):
                    continue
                dirs = [tuple(x / length for x in v) for v, length in zip(basis, lengths)]
                solution = _solve([[dot(u, v) for v in dirs] for u in dirs],
                                  [-dot(origin, u) for u in dirs])
                if solution is None:
                    continue
                solution = [v / length for v, length in zip(solution, lengths)]
                weights = [1.0 - sum(solution), *solution]
                if any(not math.isfinite(w) or w < -1e-12 for w in weights):
                    continue
                weights = [max(w, 0.0) for w in weights]
                weights = [w / sum(weights) for w in weights]
            point = tuple(math.fsum(w * p[i] for w, p in zip(weights, face)) for i in range(3))
            distance = norm(point)
            used = [p for w, p in zip(weights, face) if w > 0]
            if best is None or distance < best[0] or (distance == best[0] and len(used) > len(best[2])):
                best = distance, point, used
    return best


def _aligned_cylinder_box_gap(cylinder, box):
    """Analytic product-of-interval-and-disk distance when an OBB axis aligns."""
    start, end, radius = cylinder
    center, axes, half = box
    axis = unit(sub(end, start))
    j = next((i for i, a in enumerate(axes) if norm(cross(axis, a)) <= 8 * math.ulp(1.0)), None)
    if j is None:
        return None
    relative_start, relative_end = sub(start, center), sub(end, center)
    z1, z2 = sorted((dot(relative_start, axes[j]), dot(relative_end, axes[j])))
    axial_gap = max(0.0, z1 - half[j], -half[j] - z2)
    radial_gap = max(0.0, math.hypot(*(max(0.0, abs(dot(relative_start, axes[i])) - half[i])
                                       for i in range(3) if i != j)) - radius)
    return finite_number(math.hypot(axial_gap, radial_gap), "aligned cylinder clearance")


def _scaled_cylinder_box(cylinder, box):
    start, end, radius = cylinder
    center, axes, half = box
    delta, axial = sub(center, start), sub(end, start)
    scale = max(*map(abs, delta), *map(abs, axial), radius, *half)
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError("cylinder/OBB displacement/scale is not representable")
    axial = tuple(x / scale for x in axial)
    delta = tuple(x / scale for x in delta)
    radius /= scale
    half = tuple(h / scale for h in half)
    if radius <= 0 or min(half) <= 0 or not norm(axial):
        raise ValueError("cylinder/OBB dimension is below numerical resolution")
    return ((0.0, 0.0, 0.0), axial, radius), (delta, axes, half), scale


def overlaps(cylinder, box):
    """Finite cylinder/OBB clash including tangent and cap contact."""
    analytic = _aligned_cylinder_box_gap(cylinder, box)
    if analytic is not None:
        return analytic == 0
    cy, scaled_box, _ = _scaled_cylinder_box(cylinder, box)
    return _overlap_scaled(cy, scaled_box)


def _cylinder_box_distance_bounds(cylinder, box):
    """Finite flat-capped cylinder/OBB distance with a support-plane certificate.

    A simplex witness gives an upper bound, and its support plane gives a
    lower bound. Stop only when the gap is numerically resolved; iteration
    exhaustion is invalid evidence, not a passing clearance.
    """
    analytic = _aligned_cylinder_box_gap(cylinder, box)
    if analytic is not None:
        return analytic, analytic
    cy, scaled_box, scale = _scaled_cylinder_box(cylinder, box)
    _, axial, radius = cy
    delta, axes, half = scaled_box
    if _overlap_scaled(cy, scaled_box):
        return 0.0, 0.0
    axis = unit(axial)

    def support(direction):
        # Support point of cylinder minus OBB. Cylinder axial endpoint and
        # radial disk support are independent (flat caps, not a capsule).
        along = dot(direction, axis)
        radial = sub(direction, mul(axis, along))
        rlen = norm(radial)
        cap = axial if along > 0 else (0.0, 0.0, 0.0)
        disk = mul(tuple(x / rlen for x in radial), radius) if rlen else (0.0, 0.0, 0.0)
        return tuple(cap[i] + disk[i] - delta[i] + sum(
            (1 if dot(direction, u) >= 0 else -1) * h * u[i]
            for u, h in zip(axes, half)) for i in range(3))

    simplex = [support((1.0, 0.0, 0.0))]
    lower = 0.0
    # Seed the support certificate with canonical/cross directions. This also
    # resolves face/edge plateaus where a numerically tiny direction component
    # makes the cylinder support switch between its flat caps.
    for d in (axis, *axes, *(cross(axis, u) for u in axes)):
        length = norm(d)
        if length:
            n = tuple(v / length for v in d)
            lower = max(lower, dot(n, support(mul(n, -1))), dot(mul(n, -1), support(n)))
    tolerance = 2e-12  # relative to pair scale; expose interval to the caller
    for _ in range(1024):
        upper, closest, simplex = _closest_simplex(simplex)
        if upper == 0:
            return 0.0, 0.0
        normal = tuple(x / upper for x in closest)
        witness = support(mul(normal, -1))
        lower = min(upper, max(lower, dot(normal, witness), 0.0))
        if upper - lower <= tolerance:
            return finite_number(lower * scale, "clearance lower bound"), finite_number(upper * scale, "clearance upper bound")
        if witness in simplex:
            break
        simplex = simplex + [witness]
    raise ValueError("finite-cylinder/OBB separation did not converge; clearance unverified")


def cylinder_to_obb_clearance(cylinder, box):
    """Conservative lower bound, resolved to 2e-12 of the pair scale."""
    return _cylinder_box_distance_bounds(cylinder, box)[0]


def _load_json(path):
    def reject_duplicates(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def reject_constant(token):
        raise ValueError(f"nonfinite JSON token: {token}")

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicates,
                      parse_constant=reject_constant)


def clash_check(path):
    raw = _load_json(path)
    if not isinstance(raw, dict):
        raise ValueError("expected clash geometry object")
    identifiers, groups = set(), {}
    for group in ("cylinders", "boxes", "mep_boxes", "struct_boxes"):
        records = raw.get(group, [])
        if not isinstance(records, list):
            raise ValueError(f"expected {group} array")
        parse = parse_cylinder if group == "cylinders" else parse_box
        groups[group] = [(primitive_id(record, identifiers), parse(record)) for record in records]
    cylinders, boxes, mep, struct = (groups[k] for k in ("cylinders", "boxes", "mep_boxes", "struct_boxes"))
    cylinder_targets = boxes if "boxes" in raw else struct
    box_targets = struct if "struct_boxes" in raw else boxes
    if ("cylinders" in raw and not cylinders and not mep) or (cylinders and not cylinder_targets):
        raise ValueError("expected nonempty cylinder and structural box evidence")
    if ("mep_boxes" in raw and not mep and not cylinders) or (mep and not box_targets):
        raise ValueError("expected nonempty MEP and structural box evidence")
    cylinder_pairs = len(cylinders) * len(cylinder_targets)
    box_pairs = len(mep) * len(box_targets)
    if not cylinder_pairs + box_pairs:
        raise ValueError("expected nonempty cylinder/OBB or MEP/structural OBB pair evidence")
    if (boxes and not ((cylinders and "boxes" in raw) or (mep and "struct_boxes" not in raw))) or (
            struct and not ((cylinders and "boxes" not in raw) or (mep and "struct_boxes" in raw))):
        raise ValueError("nonempty structural group has no matching clash pair family")
    clashes = [{"cylinder": cid, "box": bid} for cid, cy in cylinders for bid, box in cylinder_targets
               if overlaps(cy, box)]
    clashes.extend({"mep_box": mid, "struct_box": sid, "type": "obb_obb"}
                   for mid, mbox in mep for sid, sbox in box_targets if obb_overlaps(mbox, sbox))
    return {"pairs_checked": cylinder_pairs + box_pairs, "clashes": clashes}


def _clearance_primitive(record):
    if not isinstance(record, dict):
        raise ValueError("expected clearance primitive object")
    kind = record.get("type")
    if kind == "obb":
        return kind, parse_box(record)
    if kind == "cylinder":
        return kind, parse_cylinder(record)
    raise ValueError("clearance primitive type must be obb or cylinder")


def clearance_check(path):
    raw = _load_json(path)
    if not isinstance(raw, dict) or not isinstance(raw.get("checks"), list) or not raw["checks"]:
        raise ValueError("expected nonempty checks array")
    identifiers, checks = set(), []
    for record in raw["checks"]:
        id_ = primitive_id(record, identifiers)
        minimum = finite_number(record["min_clearance"], "min_clearance", positive=True)
        if "measured_clearance" in record:
            if "a" in record or "b" in record:
                raise ValueError("choose measured_clearance or two geometry primitives, not both")
            lower = upper = finite_number(record["measured_clearance"], "measured_clearance")
            method = "reported_measurement"
        else:
            ka, a = _clearance_primitive(record["a"])
            kb, b = _clearance_primitive(record["b"])
            if ka == kb == "obb":
                lower = upper = obb_to_obb_distance(a, b)
                method = "obb_obb_feature_distance"
            elif ka != kb:
                lower, upper = _cylinder_box_distance_bounds(a, b) if ka == "cylinder" else _cylinder_box_distance_bounds(b, a)
                method = "finite_cylinder_obb_support_bounds"
            else:
                raise ValueError("cylinder/cylinder clearance is unsupported")
        # Conservative comparison: a numerically unresolved threshold fails.
        checks.append({"id": id_, "min_clearance": minimum, "measured_clearance": lower,
                       "clearance_lower_bound": lower, "clearance_upper_bound": upper,
                       "method": method, "status": "PASS" if lower >= minimum else "FAIL"})
    failures = [check for check in checks if check["status"] == "FAIL"]
    return {"pairs_checked": len(checks), "checks": checks, "failures": failures}


# Deterministic WebGL source audit; runtime scheduling still needs live QA.
_PERF_ID = r"[$A-Za-z_][$\w]*"
_PERF_NUMBER = r"[+-]?(?:0[xX][0-9a-fA-F]+|(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)"
_PERF_ZERO = re.compile(r"[+-]?(?:(?:0+(?:\.0*)?|\.0+)(?:[eE][+-]?\d+)?|0[xX]0+)")
_PERF_DIRECTIVE = re.compile(
    r"/\*\s*bim-perf:\s*allow-(log-depth|point-lights|physical-mat|dpr)(-file)?(?=\s|\*/)"
)
_PERF_JS_STRING = re.compile(r"""'(?:\\[\s\S]|[^'\\])*'|"(?:\\[\s\S]|[^"\\])*"|`(?:\\[\s\S]|[^`\\])*`""")
_PERF_RENDERER = re.compile(r"(?<![$\w])new\s+(?:THREE\s*\.\s*)?WebGLRenderer\s*\(")
_PERF_LIGHT = re.compile(r"(?<![$\w])new\s+(?:THREE\s*\.\s*)?PointLight\b")
_PERF_BOUND = re.compile(
    rf"(?<![\w$.\]])({_PERF_ID}(?:\s*\.\s*{_PERF_ID})*)\s*=\s*$"
)
_PERF_DPR = r"(?:(?:window|globalThis|self)\s*\.\s*)?devicePixelRatio"
_PERF_UNCAPPED = re.compile(rf"{_PERF_DPR}(?:\s*(?:\|\||\?\?)\s*{_PERF_NUMBER})?")
_PERF_BLUR = re.compile(r"\bblur\(\s*(?!(?:0+(?:\.0*)?|\.0+)\s*(?:[a-z%]+)?\s*\))", re.I)
_PERF_CSS_BLUR = re.compile(r"(?:^|[;\s{])(?:-webkit-)?backdrop-filter\s*:\s*([^;{}]*)", re.I)
_PERF_JS_BLUR = re.compile(r"\.\s*style\s*\.\s*(?:webkitB|b)ackdropFilter\s*=\s*", re.I)
_PERF_SET_PROPERTY = re.compile(r"\.\s*style\s*\.\s*setProperty\s*\(\s*")
_PERF_DEPTH = re.compile(r"""(?:^|[\s,{])(['"]?)logarithmicDepthBuffer\1\s*:\s*true\b""")
_PERF_MATERIAL = re.compile(r"(?<![$\w])new\s+(?:THREE\s*\.\s*)?MeshPhysicalMaterial\s*\(")
_PERF_RAF = re.compile(r"(?<![$\w])requestAnimationFrame\s*\(")
_PERF_RAF_GUARD = re.compile(
    r"\b(?:cancelAnimationFrame\s*\(|if\s*\([^)]*\b(?:rafId|inTick)\b)|"
    r"!\s*\b(?:rafId|inTick)\b\s*(?:&&|\?|\|\|)"
)
_PERF_HIDDEN = re.compile(r"\b(?:document\s*\.\s*hidden|document\s*\.\s*visibilityState)\b")


class _PerfHTML(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.blocks = []
        self.active = None
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("style"):
            self.blocks.append(("css", self.getpos()[0], attrs["style"]))
        if tag == "style":
            self.active = "css"
        elif tag == "script":
            kind = (attrs.get("type") or "").strip().lower().split(";", 1)[0]
            if kind in ("", "module", "text/javascript", "application/javascript",
                        "text/ecmascript", "application/ecmascript"):
                self.active = "js"

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.active = None

    def handle_data(self, data):
        if self.active:
            self.blocks.append((self.active, self.getpos()[0], data))


def _perf_blank(s):
    return "".join(ch if ch in "\r\n" else " " for ch in s)


def _perf_regex_end(raw, i, chars):
    """Recognize regex literals in unambiguous expression-start positions."""
    previous = i - 1
    while previous >= 0 and chars[previous].isspace():
        previous -= 1
    if previous >= 0 and chars[previous] not in "=(:,;{[!?&|~+-*%^<>":
        if not re.search(r"\b(?:return|throw|case|yield|await|typeof|void|delete)\s*$",
                         "".join(chars[max(0, previous-20):previous+1])):
            return None
    inside_class = False
    j = i + 1
    while j < len(raw) and raw[j] not in "\r\n":
        ch = raw[j]
        if ch == "\\":
            j += 2
            continue
        if ch == "[":
            inside_class = True
        elif ch == "]":
            inside_class = False
        elif ch == "/" and not inside_class:
            j += 1
            while j < len(raw) and raw[j] in "dgimsuvy":
                j += 1
            return j
        j += 1
    return None


def _perf_normalize(raw, kind, offset=1):
    """Keep literal bytes/positions; blank genuine comments and parse their directives."""
    chars = list(raw)
    strings = {}
    directives = []
    starts = [i for i, ch in enumerate(raw) if ch == "\n"]
    i = 0
    while i < len(raw):
        if raw[i] in ('"', "'") or kind == "js" and raw[i] == "`":
            quote = raw[i]
            end = i + 1
            while end < len(raw) and raw[end] != quote:
                end += 2 if raw[end] == "\\" else 1
            end = min(len(raw), end + 1)
            strings[i] = end
        elif kind == "css" and (m := re.match(r"url\(", raw[i:i+4], re.I)):
            # The CSS unquoted URL lexical context permits // and /* as bytes.
            end = i + m.end()
            quote = None
            while end < len(raw):
                char = raw[end]
                if char == "\\":
                    end += 2
                    continue
                if quote and char == quote:
                    quote = None
                elif not quote and char in ('"', "'"):
                    quote = char
                elif not quote and char == ")":
                    end += 1
                    break
                end += 1
            end = min(end, len(raw))
            strings[i] = end
        elif raw.startswith("/*", i) or kind == "js" and raw.startswith("//", i):
            if raw.startswith("/*", i):
                close = raw.find("*/", i + 2)
                end = len(raw) if close < 0 else close + 2
                match = _PERF_DIRECTIVE.match(raw, i, end) if close >= 0 else None
                if match:
                    directives.append((match[1], bool(match[2]), offset + bisect_right(starts, i)))
            else:
                newline = raw.find("\n", i + 2)
                end = len(raw) if newline < 0 else newline
            chars[i:end] = _perf_blank(raw[i:end])
        elif kind == "js" and raw[i] == "/" and (regex_end := _perf_regex_end(raw, i, chars)):
            end = regex_end
            strings[i] = end
        else:
            end = i + 1
        i = end
    source = "".join(chars)
    code = chars.copy()
    for i, end in strings.items():
        # An opaque non-space marker keeps an intervening literal from being
        # mistaken for whitespace inside a call or declaration match.
        code[i:end] = _perf_blank(source[i:end])
        code[i] = "@"
    return source, "".join(code), strings, directives, starts


def _perf_blocks(text):
    return _PerfHTML(text).blocks


def has_webgl_renderer(html_text):
    return any(kind == "js" and _PERF_RENDERER.search(_perf_normalize(raw, kind)[1])
               for kind, _, raw in _perf_blocks(html_text))


def _perf_parts(source, strings, opening):
    """Return (top-level comma parts, closing index) for a balanced expression."""
    pairs = {"(": ")", "[": "]", "{": "}"}
    if opening >= len(source) or source[opening] not in pairs:
        return [], -1
    stack = [pairs[source[opening]]]
    start = i = opening + 1
    parts = []
    while i < len(source):
        if i in strings:
            i = strings[i]
            continue
        char = source[i]
        if char in pairs:
            stack.append(pairs[char])
        elif char in ")]}":
            if char != stack.pop():
                return [], -1
            if not stack:
                if source[start:i].strip() or parts:
                    parts.append(source[start:i].strip())
                return parts, i
        elif char == "," and len(stack) == 1:
            parts.append(source[start:i].strip())
            start = i + 1
        i += 1
    return [], -1


def _perf_number(expr, constants):
    if expr in constants:
        return constants[expr]
    if not re.fullmatch(_PERF_NUMBER, expr):
        return None
    try:
        if "x" in expr.lower():
            return float(int(expr, 16))
        return float(expr)
    except (OverflowError, ValueError):
        return None


def _perf_constants(code, requested_names):
    """Only file-level unambiguous numeric declarations, not scoped locals."""
    pattern = re.compile(
        rf"\b(?:const|let|var)\s+({_PERF_ID})\s*=\s*({_PERF_NUMBER})(?=(?:[^\S\n]*[,;]|[^\S\n]*(?:\n|$)(?!\s*[.(\[+*/%?<>|&^-])))"
    )
    depths = [m.start() for m in re.finditer(r"[{}()\[\]]", code)]
    level = 0
    pos = 0
    result = {}
    ambiguous = set()
    for m in pattern.finditer(code):
        while pos < len(depths) and depths[pos] < m.start():
            level += 1 if code[depths[pos]] in "{([" else -1
            pos += 1
        if level == 0 and m[1] in requested_names:
            name = m[1]
            uses = re.findall(
                rf"(?<![\w$.]){re.escape(name)}\s*(?:=(?!=|>)|[+*/%-]=|\+\+|--)", code
            )
            if name in result or len(uses) != 1:
                ambiguous.add(name)
            result[name] = _perf_number(m[2], {})
    for name in result:
        token = rf"(?<![\w$]){re.escape(name)}(?![\w$])"
        if (len(re.findall(rf"\b(?:const|let|var|class|function)\s+{token}", code)) != 1
                or re.search(rf"{token}\s*=>", code)):
            ambiguous.add(name)
            continue
        # Conservatively reject any possible parameter/destructuring that
        # mentions the name; no scope lookup through unparsed JS.
        for m in re.finditer(r"\(|\b(?:const|let|var)\s*[\[{]", code):
            opening = m.end() - 1
            before = code[max(0, opening - 100):opening]
            parts, end = _perf_parts(code, {}, opening)
            if end < 0 or not any(re.search(token, part) for part in parts):
                continue
            after = code[end+1:].lstrip()
            if (code[opening] != "(" or after.startswith(("=>", "{"))
                    or re.search(r"\b(?:function(?:\s+[$\w]+)?|catch)\s*$", before)):
                ambiguous.add(name)
                break
    return {k: v for k, v in result.items() if k not in ambiguous}


def _perf_properties(source, strings, opening):
    parts, end = _perf_parts(source, strings, opening)
    result = {}
    if end < 0:
        return result, end
    for part in parts:
        m = re.match(r"""\s*(['"]?)(transmission|clearcoat|sheen)\1\s*:\s*(.*)""", part, re.S)
        if m:
            result[m[2]] = m[3].strip()
    return result, end


def _perf_js_css_value(source, strings, start):
    if start not in strings:
        return None
    end = strings[start]
    quote = source[start]
    if source[end - 1] != quote:
        return None
    return source[start + 1:end - 1], end


def _perf_end(code, start):
    return _perf_parts(code, {}, start)[1]


def _perf_loop_flags(source, code, strings):
    calls = list(_PERF_RAF.finditer(code))
    guarded = set()
    state = r"(?:(?:this|state)\s*\.\s*)?(?:rafId|inTick|pendingRaf|rafPending)"

    def has_required_negative(condition, target):
        while condition.startswith("(") and _perf_end(condition, 0) == len(condition)-1:
            condition = condition[1:-1].strip()
        depth = 0
        begin = 0
        conjuncts = []
        for m in re.finditer(r"\(|\)|&&|\|\|", condition):
            if m[0] == "(":
                depth += 1
            elif m[0] == ")":
                depth -= 1
            elif depth == 0:
                if m[0] == "||":
                    return False
                conjuncts.append(condition[begin:m.start()].strip())
                begin = m.end()
        conjuncts.append(condition[begin:].strip())
        target_re = r"\s*\.\s*".join(re.escape(x.strip()) for x in target.split("."))
        return any(re.fullmatch(rf"(?:!\s*{target_re}|{target_re}\s*={{2,3}}\s*(?:null|0|false))", x)
                   or x.startswith("(") and _perf_end(x, 0) == len(x) - 1 and has_required_negative(x[1:-1].strip(), target)
                   for x in conjuncts)
    for branch in re.finditer(r"\bif\s*\(", code):
        close = _perf_end(code, branch.end() - 1)
        if close < 0:
            continue
        condition = code[branch.end():close].strip()
        positive = re.match(rf"{state}\b(?:\s*\|\||\s*$)", condition)
        tail = close + 1
        while tail < len(code) and code[tail].isspace():
            tail += 1
        if tail == len(code):
            continue
        if code[tail] == "{":
            end = _perf_end(code, tail)
        else:
            semi = re.search(r"[;\n}]", code[tail:])
            end = tail + semi.start() if semi else len(code)
        if end < 0:
            continue
        inside = [m for m in calls if tail <= m.start() < end]
        if len(inside) == 1:
            prefix = code[tail:inside[0].start()]
            assigned = re.search(rf"({state})\s*=\s*$", prefix)
            if assigned and has_required_negative(condition, assigned[1]):
                guarded.add(inside[0].start())
        if positive and re.fullmatch(r"\s*\{?\s*return\s*;?\s*\}?\s*", code[tail:end+1]):
            # An early-return guard only counts in its same, direct block.
            sibling = re.match(rf"\s*;?\s*{state}\s*=\s*", code[end+1:])
            if sibling:
                next_start = end + 1 + sibling.end()
                if _PERF_RAF.match(code, next_start):
                    guarded.add(next_start)
    hidden_pause = False
    for m in re.finditer(r"\baddEventListener\s*\(\s*", code):
        value = _perf_js_css_value(source, strings, m.end())
        if not value or value[0] != "visibilitychange":
            continue
        comma = re.match(r"\s*,\s*", code[value[1]:])
        if not comma:
            continue
        callback = value[1] + comma.end()
        end = _perf_end(code, m.start() + code[m.start():m.end()].index("("))
        if end < callback:
            continue
        expression = code[callback:end]
        named = re.match(rf"({_PERF_ID})\s*(?:,|$)", expression)
        if named:
            name = re.escape(named[1])
            declared = re.search(
                rf"\bfunction\s+{name}\s*\([^)]*\)\s*\{{|\b(?:const|let|var)\s+{name}\s*=\s*(?:\([^)]*\)|{_PERF_ID})\s*=>\s*\{{",
                code,
            )
            if not declared:
                continue
            close = _perf_end(code, declared.end() - 1)
            if close < 0:
                continue
            expression = code[declared.end():close]
        if _PERF_HIDDEN.search(expression) and re.search(
            r"\b(?:cancelAnimationFrame|cancelDemandFrame|pause(?:Rendering|Loop)?|stop(?:Rendering|Loop)?)\s*\("
            r"|\b(?:paused|isPaused|running|active|needsRender)\s*=\s*(?:true|false|document\s*\.\s*hidden)\b"
            r"|\bif\s*\([^)]*document\s*\.\s*hidden[^)]*\)\s*\{?\s*return\b",
            expression,
        ):
            hidden_pause = True
    return bool(calls), len(guarded) == len(calls), hidden_pause


def audit_webgl_perf(html_text, *, strict=False):
    """Return the enabled performance report. The caller owns CLI activation/exit."""
    prepared = [(kind, offset, _perf_normalize(raw, kind, offset))
                for kind, offset, raw in _perf_blocks(html_text)]
    directives = [(rule, filewide, line)
                  for _, _, (_, _, _, dirs, _) in prepared for rule, filewide, line in dirs]

    def allowed(rule, line):
        return any(r == rule and (filewide or directive_line in (line, line - 1))
                   for r, filewide, directive_line in directives)

    opt = {rule: any(r == rule and filewide for r, filewide, _ in directives)
           for rule in ("log-depth", "point-lights", "physical-mat", "dpr")}
    violations = []

    def violation(rule, line, message):
        violations.append({"rule": rule, "line": line, "message": message})

    depth, lights, visible_zero, css, js, plain, uncapped, unresolved = (0,) * 8
    remaining_lights = []
    observed_dpr = []
    budget, dpr_limit = 6, 1.5
    raf, raf_guard, hidden_pause = False, True, False

    # Resolve numeric declarations in their own block. Treat lexical scopes
    # across different inline scripts/modules as unknown rather than guessing.
    for kind, offset, (source, code, strings, _, starts) in prepared:
        def line(index):
            return offset + bisect_right(starts, index - 1)

        if kind == "css":
            for m in _PERF_CSS_BLUR.finditer(code):
                if _PERF_BLUR.search(m[1]):
                    css += 1
                    violation("no_webgl_backdrop_blur", line(m.start(1)), "CSS backdrop blur over WebGL")
            continue
        dpr_calls = [(m, _perf_parts(source, strings, m.end() - 1)[0])
                     for m in re.finditer(r"(?<![$\w])setPixelRatio\s*\(", code)]
        names = set(re.findall(_PERF_ID, " ".join(arg for _, args in dpr_calls for arg in args)))
        constants = _perf_constants(code, names) if names else {}
        has_raf, safe_raf, handles_hidden = _perf_loop_flags(source, code, strings)
        raf |= has_raf
        raf_guard &= safe_raf
        hidden_pause |= handles_hidden
        literal_starts = list(strings)
        for m in _PERF_DEPTH.finditer(source):
            pos = m.start(1)
            idx = bisect_right(literal_starts, pos) - 1
            start = literal_starts[idx] if idx >= 0 else -1
            if start >= 0 and pos < strings[start] and not (pos == start and m[1]):
                continue
            depth += 1
            lnum = line(pos)
            if allowed("log-depth", lnum):
                opt["log-depth"] = True
            else:
                violation("early_z_enabled", lnum, "logarithmicDepthBuffer disables Early-Z")
        for m in _PERF_LIGHT.finditer(code):
            lights += 1
            lnum = line(m.start())
            if allowed("point-lights", lnum):
                opt["point-lights"] = True
            else:
                remaining_lights.append(lnum)
            opening = re.match(r"\s*\(", code[m.end():])
            if not opening:
                continue
            begin = code.rfind("\n", 0, m.start()) + 1
            # Include the previous logical segment for multiline bindings.
            previous = max(0, code.rfind(";", 0, begin) + 1)
            before = code[previous:m.start()]
            binding = _PERF_BOUND.search(before)
            if not binding:
                continue
            args, close = _perf_parts(source, strings, m.end() + opening.end() - 1)
            if len(args) < 2 or not _PERF_ZERO.fullmatch(args[1]):
                continue
            target = r"\s*\.\s*".join(re.escape(t.strip()) for t in binding[1].split("."))
            end = starts[lnum - offset + 10] if lnum - offset + 10 < len(starts) else len(code)
            assignments = re.findall(
                rf"(?<![\w$.]){target}\s*\.\s*visible\s*=\s*(true|false)(?![\w$])",
                code[close+1:end],
            )
            if not assignments or assignments[-1] != "false":
                visible_zero += 1
                violation("point_light_budget", lnum, f"Zero-intensity {binding[1]} not hidden within 10 lines")
        for pattern in (_PERF_JS_BLUR, _PERF_SET_PROPERTY):
            for m in pattern.finditer(code):
                value = _perf_js_css_value(source, strings, m.end())
                if pattern is _PERF_SET_PROPERTY:
                    if not value or not re.fullmatch(r"(?:-webkit-)?backdrop-filter", value[0], re.I):
                        continue
                    comma = re.match(r"\s*,\s*", code[value[1]:])
                    if not comma:
                        continue
                    value = _perf_js_css_value(source, strings, value[1] + comma.end())
                if value and _PERF_BLUR.search(value[0]):
                    js += 1
                    violation("no_webgl_backdrop_blur", line(m.start()), "JS applies backdrop blur over WebGL")
        for m, args in dpr_calls:
            if len(args) != 1:
                continue
            expr = args[0]
            lnum = line(m.start())
            value = _perf_number(expr, constants)
            failed = None
            mm = re.match(r"Math\s*\.\s*min\s*\(", expr)
            if _PERF_UNCAPPED.fullmatch(expr):
                uncapped += 1
                failed = "Uncapped devicePixelRatio"
            elif mm:
                literal_ranges = {x.start(): x.end() for x in _PERF_JS_STRING.finditer(expr)}
                nums, close = _perf_parts(expr, literal_ranges, mm.end() - 1)
                if close == len(expr) - 1 and len(nums) > 1 and any(
                    re.search(rf"(?<![$\w]){_PERF_DPR}(?![$\w])", _PERF_JS_STRING.sub("", a))
                    for a in nums
                ):
                    caps = [x for a in nums if (x := _perf_number(a, constants)) is not None]
                    if not caps:
                        unresolved += 1
                        failed = "Math.min devicePixelRatio cap is not statically resolved"
                    else:
                        value = min(caps)
            if value is not None:
                if math.isfinite(value):
                    observed_dpr.append(value)
                if value > dpr_limit:
                    failed = "Pixel ratio or devicePixelRatio cap exceeds 1.5"
            if failed:
                if allowed("dpr", lnum):
                    opt["dpr"] = True
                else:
                    violation("dpr_cap_1_5", lnum, failed)
        for m in _PERF_MATERIAL.finditer(code):
            opts = re.match(r"\s*\{", code[m.end():])
            if not opts:
                continue
            props, end = _perf_properties(source, strings, m.end() + opts.end() - 1)
            if end < 0 or not re.match(r"\s*\)", code[end + 1:]):
                continue
            def special_effect(value):
                if value in {"false", "null", "undefined", "NaN"} or _PERF_ZERO.fullmatch(value):
                    return False
                resolved = _perf_number(value, constants)
                return resolved is None or math.isfinite(resolved) and resolved > 0

            if any(special_effect(props[key]) for key in ("transmission", "clearcoat", "sheen") if key in props):
                continue
            plain += 1
            lnum = line(m.start())
            if allowed("physical-mat", lnum):
                opt["physical-mat"] = True
            else:
                violation("glazing_shader_hygiene", lnum, "Use MeshStandardMaterial for plain non-transmissive material")

    if len(remaining_lights) > budget:
        violation("point_light_budget", remaining_lights[budget], "More than 6 non-exempt PointLight instantiations")
    single_flight = raf and raf_guard
    if not single_flight or not hidden_pause:
        violation("loop_and_visibility_hygiene", None,
                  "Missing " + " and ".join(name for name, found in
                   (("single-flight requestAnimationFrame guard", single_flight),
                    ("document visibility pause handler", hidden_pause)) if not found))

    failing = {v["rule"] for v in violations}

    def check(rule, **info):
        return {"pass": rule not in failing, **info}

    return {
        "enabled": True,
        "strict": strict,
        "status": "FAIL" if violations else "PASS",
        "checks": {
            "early_z_enabled": check("early_z_enabled", log_depth_matches=depth, opt_out=opt["log-depth"]),
            "point_light_budget": check("point_light_budget", count=lights, max=budget,
                                        unhidden_zero_intensity=visible_zero, opt_out=opt["point-lights"]),
            "no_webgl_backdrop_blur": check("no_webgl_backdrop_blur", css_matches=css, js_matches=js),
            "dpr_cap_1_5": check("dpr_cap_1_5", max_dpr_observed=max(observed_dpr, default=None),
                                uncapped_calls=uncapped, unresolved_caps=unresolved, opt_out=opt["dpr"]),
            "glazing_shader_hygiene": check("glazing_shader_hygiene",
                                            plain_non_transmissive_physical=plain, opt_out=opt["physical-mat"]),
            "loop_and_visibility_hygiene": check("loop_and_visibility_hygiene",
                                               single_flight_raf=single_flight, hidden_pause=hidden_pause),
        },
        "violations": violations,
    }

# Machine-readable shared plan contract (independent of HTML/clash audits).
_PLAN_MAX_BYTES = 2 * 1024 * 1024
_PLAN_MAX_DEPTH = 64
_PLAN_MAX_OPENING_PAIRS = 1_000_000
_PLAN_SCHEMA_KEYWORDS = {
    "$schema", "$id", "$defs", "$ref", "title", "description", "type", "required",
    "properties", "additionalProperties", "const", "enum", "minLength",
    "minimum", "exclusiveMinimum", "exclusiveMaximum", "minItems", "maxItems",
    "prefixItems", "items",
}


def _plan_decimal(raw):
    from decimal import Decimal, InvalidOperation
    try:
        number = Decimal(raw)
    except InvalidOperation as error:
        raise ValueError("invalid JSON number") from error
    if (not number.is_finite() or len(number.as_tuple().digits) > 128
            or abs(number.adjusted()) > 308):
        raise ValueError("JSON number exceeds supported finite precision or range")
    return number


def _plan_int(raw):
    if len(raw.lstrip("-")) > 309:
        raise ValueError("JSON integer exceeds supported finite range")
    return int(raw)


def _load_plan_json(path):
    def object_from_pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def reject_constant(raw):
        raise ValueError(f"nonfinite JSON number: {raw}")

    with path.open("rb") as stream:
        data = stream.read(_PLAN_MAX_BYTES + 1)
    if len(data) > _PLAN_MAX_BYTES:
        raise ValueError(f"JSON input exceeds {_PLAN_MAX_BYTES} bytes")
    result = json.loads(
        data.decode("utf-8-sig"), parse_float=_plan_decimal, parse_int=_plan_int,
        parse_constant=reject_constant, object_pairs_hook=object_from_pairs,
    )
    stack = [(result, 0)]
    while stack:
        value, depth = stack.pop()
        if depth > _PLAN_MAX_DEPTH:
            raise ValueError(f"JSON nesting exceeds {_PLAN_MAX_DEPTH} levels")
        if isinstance(value, dict):
            stack.extend((child, depth + 1) for child in value.values())
        elif isinstance(value, list):
            stack.extend((child, depth + 1) for child in value)
    return result


def _check_plan_schema(value, rule, root, location="$", depth=0):
    """Apply only the keyword subset used by the bundled v1 schema."""
    from decimal import Decimal

    def invalid(message):
        raise ValueError(f"{location}: {message}")

    def check(child, branch, child_location):
        _check_plan_schema(child, branch, root, child_location, depth + 1)

    if depth > _PLAN_MAX_DEPTH:
        invalid("schema traversal depth exceeded")
    if set(rule) - _PLAN_SCHEMA_KEYWORDS:
        invalid("unsupported keyword in bundled plan schema")
    if "$ref" in rule:
        ref = rule["$ref"]
        if not ref.startswith("#/$defs/"):
            invalid("only local bundled definitions are supported")
        name = ref[len("#/$defs/"):]
        check(value, root["$defs"][name], location)
    allowed = {"object": (dict,), "array": (list,), "string": (str,),
               "number": (int, Decimal)}
    if "type" in rule and type(value) not in allowed[rule["type"]]:
        invalid(f"expected {rule['type']}")
    if "const" in rule and value != rule["const"]:
        invalid(f"expected constant {rule['const']!r}")
    if "enum" in rule and value not in rule["enum"]:
        invalid(f"expected one of {rule['enum']!r}")
    if type(value) in (int, Decimal):
        for keyword, violates in (
            ("minimum", lambda bound: value < bound),
            ("exclusiveMinimum", lambda bound: value <= bound),
            ("exclusiveMaximum", lambda bound: value >= bound),
        ):
            if keyword in rule and violates(rule[keyword]):
                invalid(f"violates {keyword} {rule[keyword]}")
    if isinstance(value, str) and len(value) < rule.get("minLength", 0):
        invalid(f"requires at least {rule['minLength']} characters")
    if isinstance(value, dict):
        props = rule.get("properties", {})
        for name in rule.get("required", ()):
            if name not in value:
                invalid(f"missing required property {name!r}")
        for name, child in value.items():
            if name in props:
                check(child, props[name], f"{location}.{name}")
            elif rule.get("additionalProperties") is False:
                invalid(f"unexpected property {name!r}")
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0):
            invalid(f"requires at least {rule['minItems']} items")
        if "maxItems" in rule and len(value) > rule["maxItems"]:
            invalid(f"allows at most {rule['maxItems']} items")
        prefix = rule.get("prefixItems", ())
        tail = rule.get("items")
        for index, child in enumerate(value):
            if index < len(prefix):
                check(child, prefix[index], f"{location}[{index}]")
            elif tail is False:
                invalid(f"additional item {index} not allowed")
            elif isinstance(tail, dict):
                check(child, tail, f"{location}[{index}]")


def _check_plan_geometry(manifest):
    """Check references and geometry in datum.units, not code compliance."""
    from decimal import Decimal, localcontext
    from heapq import heappop, heappush

    eps = Decimal("0.000001")
    buckets = {}
    for name in ("levels", "columns", "walls", "rooms", "openings"):
        records = {}
        for element in manifest.get(name, []):
            ident = element["id"]
            if ident in records:
                raise ValueError(f"{name}: duplicate id {ident!r}")
            records[ident] = element
        buckets[name] = records

    levels, walls = buckets["levels"], buckets["walls"]
    for name in ("columns", "walls", "rooms"):
        for ident, element in buckets[name].items():
            if element["level"] not in levels:
                raise ValueError(f"{name} {ident!r}: unknown level {element['level']!r}")
    lengths_squared = {}
    by_wall = {}
    # Bounded decimal input and generous local precision keep tolerance
    # checks and shoelace arithmetic deterministic even at large origins.
    with localcontext() as ctx:
        ctx.prec = 1600
        for ident, level in levels.items():
            ffl = level["ffl"]
            ssl, ceiling, soffit = (level.get(key) for key in ("ssl", "ceiling", "soffit"))
            if ssl is not None and ssl > ffl + eps:
                raise ValueError(f"levels {ident!r}: ssl exceeds ffl")
            if ceiling is not None and ceiling <= ffl:
                raise ValueError(f"levels {ident!r}: ceiling must exceed ffl")
            if soffit is not None and soffit <= ffl:
                raise ValueError(f"levels {ident!r}: soffit must exceed ffl")
            if soffit is not None and ceiling is not None and soffit < ceiling - eps:
                raise ValueError(f"levels {ident!r}: soffit is below ceiling")

        for ident, wall in walls.items():
            dx, dz = (b - a for a, b in zip(wall["start"], wall["end"]))
            if not dx and not dz:
                raise ValueError(f"walls {ident!r}: zero-length wall")
            lengths_squared[ident] = dx * dx + dz * dz
            if "topLevel" in wall:
                top = wall["topLevel"]
                if top not in levels:
                    raise ValueError(f"walls {ident!r}: unknown topLevel {top!r}")
                rise = levels[top]["ffl"] - levels[wall["level"]]["ffl"]
                if rise <= 0:
                    raise ValueError(f"walls {ident!r}: topLevel must be above base level")
                if wall["height"] > rise + eps:
                    raise ValueError(f"walls {ident!r}: height exceeds topLevel rise")

        for ident, opening in buckets["openings"].items():
            host = opening["hostWall"]
            if host not in walls:
                raise ValueError(f"openings {ident!r}: unknown hostWall {host!r}")
            left = opening["offset"]
            right = left + opening["width"]
            bottom = opening.get("sillHeight", 0)
            top = bottom + opening["height"]
            # Squaring the nonnegative lhs avoids a rounded square root.
            adjusted_right = max(0, right - eps)
            if adjusted_right * adjusted_right > lengths_squared[host]:
                raise ValueError(f"openings {ident!r}: opening exceeds horizontal wall extent")
            if top > walls[host]["height"] + eps:
                raise ValueError(f"openings {ident!r}: opening exceeds vertical wall extent")
            if right - left > eps and top - bottom > eps:
                by_wall.setdefault(host, []).append((left, right, bottom, top, ident))

        pair_count = 0
        for host, intervals in by_wall.items():
            active, expired = {}, []
            for ordinal, (left, right, bottom, top, ident) in enumerate(sorted(intervals)):
                while expired and expired[0][0] <= left + eps:
                    _, number = heappop(expired)
                    del active[number]
                for prior_bottom, prior_top, prior_id in active.values():
                    pair_count += 1
                    if pair_count > _PLAN_MAX_OPENING_PAIRS:
                        raise ValueError("opening intersection evidence exceeds the audit pair budget")
                    if min(top, prior_top) - max(bottom, prior_bottom) > eps:
                        raise ValueError(f"openings {prior_id!r} and {ident!r} overlap on wall {host!r}")
                heappush(expired, (right, ordinal))
                active[ordinal] = (bottom, top, ident)

        for ident, room in buckets["rooms"].items():
            ring = room["polygon"]
            if ring[0] == ring[-1]:
                ring = ring[:-1]
            if len({tuple(point) for point in ring}) < 3:
                raise ValueError(f"rooms {ident!r}: polygon requires at least three distinct vertices")
            # Translate to the first vertex to avoid cancellation at a large origin.
            ox, oz = ring[0]
            points = [(x - ox, z - oz) for x, z in ring]
            twice_area = sum(x * nz - nx * z for (x, z), (nx, nz) in
                             zip(points, points[1:] + points[:1]))
            if abs(twice_area) <= 2 * eps:
                raise ValueError(f"rooms {ident!r}: polygon area is too small or zero")

    return {name: len(records) for name, records in buckets.items()}


def audit_plan_manifest(path):
    """Validate the exact packaged schema and the declared geometric invariants."""
    schema_path = Path(__file__).resolve().parent.parent / "references/plan_manifest.v1.schema.json"
    try:
        schema = _load_plan_json(schema_path)
        manifest = _load_plan_json(Path(path))
        _check_plan_schema(manifest, schema, schema)
        counts = _check_plan_geometry(manifest)
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError, RecursionError) as error:
        return {"status": "FAIL", "violations": [str(error)], "counts": None}
    return {"status": "PASS", "violations": [], "counts": counts}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, help="BIM viewer HTML to check")
    parser.add_argument("--manifest-json", type=Path, help="Shared plan manifest to validate")
    perf = parser.add_mutually_exclusive_group()
    perf.add_argument("--perf-gate", action="store_true", help="Force WebGL source checks")
    perf.add_argument("--no-perf-gate", action="store_true", help="Disable automatic WebGL source checks")
    parser.add_argument("--clash-json", type=Path, help="Optional world-space clash primitive export")
    parser.add_argument("--clearance-json", type=Path, help="Optional positive-clearance checks")
    parser.add_argument("--json", action="store_true", help="Machine-readable results")
    parser.add_argument("--strict", action="store_true", help="Fail on viewer, WebGL, or plan errors")
    args = parser.parse_args(argv)
    if args.html is None and args.manifest_json is None:
        parser.error("at least one of --html or --manifest-json is required")
    if args.html is None and (args.perf_gate or args.no_perf_gate or args.clash_json or args.clearance_json):
        parser.error("performance, clash and clearance options require --html")

    report = {"errors": [], "warnings": [], "clash": None, "clearance": None,
              "scope": "static source; runtime not verified"}
    html_source = None
    legacy_hard_failure = False
    if args.html is not None:
        try:
            html_source = args.html.read_text(encoding="utf-8")
            report["errors"], report["warnings"] = inspect(args.html, source=html_source)
            if args.clash_json:
                report["clash"] = clash_check(args.clash_json)
                if report["clash"]["clashes"]:
                    report["errors"].append("Unresolved cylinder/OBB or OBB/OBB clash")
            if args.clearance_json:
                report["clearance"] = clearance_check(args.clearance_json)
                if report["clearance"]["failures"]:
                    report["errors"].append("Unresolved positive-clearance requirement")
        except (OSError, ValueError, TypeError, KeyError, OverflowError) as error:
            report["errors"].append(str(error))
        legacy_hard_failure = bool(report["errors"]) and (
            args.clash_json is not None or args.clearance_json is not None or not args.html.is_file()
        )

    if not args.no_perf_gate and args.html is not None:
        if html_source is not None and (args.perf_gate or has_webgl_renderer(html_source)):
            report["perf_gate"] = audit_webgl_perf(html_source, strict=args.strict)
        elif args.perf_gate:
            report["perf_gate"] = {"status": "FAIL", "violations": [
                {"rule": "html_unavailable", "line": None, "message": "Could not read viewer HTML."}
            ]}
        if report.get("perf_gate", {}).get("status") == "FAIL":
            report["errors"].append("WebGL performance gate failed")
    if args.manifest_json is not None:
        report["manifest"] = audit_plan_manifest(args.manifest_json)
        if report["manifest"]["status"] == "FAIL":
            report["errors"].append("Shared plan manifest validation failed")

    report["status"] = "FAIL" if report["errors"] else "STATIC-CHECKED (RUNTIME UNVERIFIED)"
    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        print(report["status"])
        for key in ("errors", "warnings"):
            for issue in report[key]:
                print(f"{key}: {issue}")
        for key in ("clash", "clearance", "perf_gate", "manifest"):
            if report.get(key) is not None:
                payload = report[key] if key in ("clash", "clearance") else {key: report[key]}
                print(json.dumps(payload, allow_nan=False))
    return int(legacy_hard_failure or (args.strict and bool(report["errors"])))


if __name__ == "__main__":
    raise SystemExit(main())
