#!/usr/bin/env python3
"""Check BIM source, finite-cylinder/OBB and OBB/OBB clash and clearance evidence."""
import argparse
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


def inspect(path):
    errors, warnings, code, urls = [], [], [], []
    viewer = Viewer()
    viewer.feed(path.read_text(encoding="utf-8"))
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

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", required=True, type=Path)
    parser.add_argument("--clash-json", type=Path, help="Optional world-space clash primitive export")
    parser.add_argument("--clearance-json", type=Path, help="Optional positive-clearance checks")
    parser.add_argument("--json", action="store_true", help="Machine-readable results")
    parser.add_argument("--strict", action="store_true", help="Fail on viewer source errors")
    args = parser.parse_args(argv)
    report = {"errors": [], "warnings": [], "clash": None, "clearance": None, "scope": "static source; runtime not verified"}
    try:
        report["errors"], report["warnings"] = inspect(args.html)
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
    report["status"] = "FAIL" if report["errors"] else "STATIC-CHECKED (RUNTIME UNVERIFIED)"
    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        print(report["status"])
        for key in ("errors", "warnings"):
            for issue in report[key]:
                print(f"{key}: {issue}")
        if report["clash"] is not None:
            print(json.dumps(report["clash"], allow_nan=False))
        if report["clearance"] is not None:
            print(json.dumps(report["clearance"], allow_nan=False))
    return int(bool(report["errors"]) and (args.strict or args.clash_json is not None or args.clearance_json is not None or not args.html.is_file()))


if __name__ == "__main__":
    raise SystemExit(main())
