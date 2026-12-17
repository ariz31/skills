#!/usr/bin/env python3
"""Check BIM viewer source and optionally test finite cylinders against OBBs."""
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


def overlaps(cylinder, box):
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
    if upper < 0 or lower > height:
        return False
    points = [p for z, p in corners.values() if 0 <= z <= height]
    for bits, (z, p) in corners.items():
        for j, bit in enumerate(bits):
            if bit:
                continue
            zz, q = corners[bits[:j] + (1,) + bits[j + 1:]]
            for cap in (0, height):
                if min(z, zz) < cap < max(z, zz):
                    t = (cap - z) / (zz - z)
                    points.append(tuple(x + t * (y - x) for x, y in zip(p, q)))
    return bool(points) and distance_to_hull(hull(points)) <= radius


def clash_check(path):
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or any(
        not isinstance(raw.get(k), list) or not raw[k] for k in ("cylinders", "boxes")
    ):
        raise ValueError("expected nonempty cylinders and boxes arrays")
    identifiers, cylinders, boxes = set(), [], []
    for group in ("cylinders", "boxes"):
        for record in raw[group]:
            if not isinstance(record, dict):
                raise ValueError("expected object per primitive")
            identifier = record.get("id")
            if not isinstance(identifier, str) or not identifier.strip() or identifier in identifiers:
                raise ValueError("expected unique nonempty primitive ID")
            identifiers.add(identifier)
            if group == "cylinders":
                start, end = vector(record["start"]), vector(record["end"])
                unit(sub(end, start))
                radius = record["radius"]
                if type(radius) not in (int, float) or not math.isfinite(radius) or radius <= 0:
                    raise ValueError("expected finite positive radius")
                cylinders.append((identifier, (start, end, radius)))
            else:
                center = vector(record["center"])
                half = vector(record["half_extents"])
                axes = tuple(map(vector, record["axes"]))
                if (len(axes) != 3 or min(half) <= 0 or any(abs(norm(a) - 1) > 1e-8 for a in axes)
                        or any(abs(dot(a, b)) > 1e-8 for a, b in combinations(axes, 2))):
                    raise ValueError("expected orthonormal OBB axes and positive half extents")
                boxes.append((identifier, (center, axes, half)))
    clashes = [{"cylinder": cid, "box": bid} for cid, cy in cylinders for bid, box in boxes if overlaps(cy, box)]
    return {"pairs_checked": len(cylinders) * len(boxes), "clashes": clashes}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", required=True, type=Path)
    parser.add_argument("--clash-json", type=Path, help="Optional world-space clash primitive export")
    parser.add_argument("--json", action="store_true", help="Machine-readable results")
    parser.add_argument("--strict", action="store_true", help="Fail on viewer source errors")
    args = parser.parse_args(argv)
    report = {"errors": [], "warnings": [], "clash": None, "scope": "static source; runtime not verified"}
    try:
        report["errors"], report["warnings"] = inspect(args.html)
        if args.clash_json:
            report["clash"] = clash_check(args.clash_json)
            if report["clash"]["clashes"]:
                report["errors"].append("Unresolved cylinder/OBB clash")
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as error:
        report["errors"].append(str(error))
    report["status"] = "FAIL" if report["errors"] else "STATIC-CHECKED (RUNTIME UNVERIFIED)"
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(report["status"])
        for key in ("errors", "warnings"):
            for issue in report[key]:
                print(f"{key}: {issue}")
        if report["clash"] is not None:
            print(json.dumps(report["clash"]))
    return int(bool(report["errors"]) and (args.strict or args.clash_json is not None or not args.html.is_file()))


if __name__ == "__main__":
    raise SystemExit(main())
