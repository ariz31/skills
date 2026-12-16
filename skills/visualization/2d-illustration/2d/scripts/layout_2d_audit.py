"""Static viewport, scale, layer, label and dimension checks; optional browser manifest probe."""
import argparse
import json
import math
from pathlib import Path

LAYERS = ["bg-grid", "primary-fills", "primary-strokes", "secondary-detail",
          "dynamic-overlays", "dimensions", "annotations", "interactive-hud"]

def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return value

def audit(data):
    errors = []
    try:
        w, h = (num(data["viewport"][k]) for k in ("width", "height"))
        scale = num(data["world_to_screen_scale"])
        bar = data["scale_bar"]
        length, pixels = num(bar["world_length"]), num(bar["pixel_length"])
        if min(w, h, scale, length, pixels) <= 0:
            raise ValueError("nonpositive viewport or scale")
        if abs(pixels / length / scale - 1) > .02:
            errors.append("scale mismatch")
        if data["layers"] != LAYERS:
            errors.append("layer order")
        boxes, seen = [], set()
        for label in data["labels"]:
            key = label["id"]
            if not isinstance(key, str) or not key or key in seen:
                errors.append("invalid or duplicate label ID")
            seen.add(key)
            x, y, bw, bh = (num(label[k]) for k in ("x", "y", "width", "height"))
            if min(x, y) < 0 or min(bw, bh) <= 0 or x+bw > w or y+bh > h:
                errors.append("viewport: " + str(key))
            boxes.append((x, x+bw, y, y+bh, key))
        active = []
        for left, right, top, bottom, key in sorted(boxes, key=lambda b: b[0]):
            active = [b for b in active if b[0] > left]
            for _, other_top, other_bottom, other in active:
                if top < other_bottom and bottom > other_top:
                    errors.append(f"label collision: {other}, {key}")
            active.append((right, top, bottom, key))
        for dim in data["dimensions"]:
            c, r = num(dim["canonical"]), num(dim["rendered"])
            if not math.isclose(c, r, rel_tol=1e-6, abs_tol=1e-9):
                errors.append("dimension mismatch: " + str(dim["id"]))
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        errors.append("invalid manifest: " + str(exc))
    return errors

def sample():
    return {"viewport": {"width": 400, "height": 300}, "world_to_screen_scale": 10,
            "scale_bar": {"world_length": 5, "pixel_length": 50}, "layers": LAYERS[:],
            "labels": [{"id": "A", "x": 10, "y": 10, "width": 40, "height": 20}],
            "dimensions": [{"id": "D", "canonical": 5, "rendered": 5}]}

def self_test():
    assert not audit(sample())
    for key, value in [("layers", LAYERS[::-1]), ("scale_bar", {"world_length": 5, "pixel_length": 60}),
                       ("labels", [{"id": "A", "x": 390, "y": 10, "width": 40, "height": 20}]),
                       ("dimensions", [{"id": "D", "canonical": 5, "rendered": 6}])]:
        data = sample()
        data[key] = value
        assert audit(data), key
    print("5/5 synthetic cases passed")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", nargs="?")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--runtime", metavar="HTML")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if args.runtime:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={"width": 1280, "height": 720})
                page.goto(Path(args.runtime).resolve().as_uri())
                data = page.evaluate("window.layout2dAuditManifest")
                browser.close()
        except Exception as exc:
            parser.exit(2, f"runtime unverified: {exc}\n")
    elif args.manifest:
        data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    else:
        parser.error("manifest or --runtime required")
    errors = audit(data)
    print(json.dumps({"status": "fail" if errors else "static-pass", "errors": errors}))
    return int(bool(errors))

if __name__ == "__main__":
    raise SystemExit(main())
