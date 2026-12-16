"""Static contract and executable example regressions; not browser certification."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ThreeJSRuntimeContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        registry = json.loads((ROOT / "registry.json").read_text(encoding="utf-8"))
        cls.skills = {skill["id"]: skill for skill in registry["skills"]}

    def reference(self, skill, name):
        matches = [p for p in self.skills[skill]["references"] if p.endswith("/" + name)]
        self.assertEqual(len(matches), 1)
        return (ROOT / matches[0]).read_text(encoding="utf-8")

    def test_runtime_contracts_remain_registered(self):
        checks = [
            ("animate", "rendering-performance.md", (
                "Float32Array", "geometry.setDrawRange", "needsRender",
                "1024×1024", "hidden embedded scenes", "not a universal benchmark")),
            ("animate", "audit-protocol.md", (
                "10 consecutive distinct seekTo(t)", "console.error", "pageerror",
                "< 16.6 ms", "first-entry latency", "vetoes PASS", "Z-fighting")),
            ("animate", "presentation-ui.md", (
                "text-transform: none", "τₘₐₓ", "390×844", "telemetry")),
            ("3d", "rendering-delivery.md", (
                "isTexture", "renderer.compile", "compileAsync", "in finally",
                "uvundefined", "matrix.elements")),
            ("3d", "audit-protocol.md", (
                "universal Z-fighting gate", "Stage 2 WebGL phase profiling")),
            ("delegate", "audit-contract.md", (
                "exact return shape and nested keys", "nullability",
                "integration owner", "Stage 1", "Stage 2")),
        ]
        for skill, name, tokens in checks:
            with self.subTest(skill=skill, reference=name):
                source = self.reference(skill, name)
                for token in tokens:
                    self.assertIn(token, source)
        self.assertEqual(self.skills["delegate"]["version"], "1.2.2")

    def test_v120_realism_and_cross_worker_hardening(self):
        checks = {
            ("3d", "geometry-protocol.md"): ("GLB", "horizontal bases", "waterline bands", "closed shell", "micro-loupes", "clearance"),
            ("3d", "rendering-delivery.md"): ("0.22-0.35", "8x anisotropy", "23×37", "41×67", "0.91 rad", "castShadow = false", "shadow.normalBias", "zero idle frames", "true horizontal orthographic"),
            ("3d", "audit-protocol.md"): ("every required preset/beat", "20,000", "Cross-chunk", "resource exhaustion fails closed"),
            ("animate", "presentation-ui.md"): ("CandyUI.initUI(ctx)", "uiCtrl.syncState(appState)", "onProgress({ progress", "cancelled: true", "mimeType", ">=4 px", "startX/startY", "try/catch setPointerCapture", "Cross-beat", "#viewport-shell", "y >= 68 px", "label-to-mesh"),
            ("animate", "rendering-performance.md"): ("zero active-loop compiles", "zero RAF render frames", "true horizontal orthographic"),
            ("animate", "audit-protocol.md"): ("live DOM clicks", "every beat", "9:16 and 16:9", "label-to-mesh", "RAF boundary"),
            ("audio", "audio-pipeline-and-export.md"): ("audioDataUri", "durationSec", "No secondary copied AUDIO_DATA_URIS", "<= 0.10", "audio.sync()", "Math.max(0, Math.min(duration, t))", "faster-whisper", "cancelled: true", "mimeType"),
            ("delegate", "audit-contract.md"): ("<=3 Delegate builders", "3 + 1 + 3 + 3", "inline assembly", "never substitutes"),
            ("improve", "auditor-loop-contract.md"): ("full-beat / full-preset", "multi-lighting", "Fix loud visual defects", "latest_precheck", "do not dispatch"),
        }
        for (skill, name), tokens in checks.items():
            with self.subTest(skill=skill, name=name):
                text = self.reference(skill, name)
                for token in tokens:
                    self.assertIn(token, text)
        for skill, version in {"3d": "2.5.1", "animate": "1.6.0", "audio": "1.1.0",
                               "delegate": "1.2.2", "improve": "1.1.1"}.items():
            self.assertEqual(self.skills[skill]["version"], version)

    def test_physics_invariants_and_audit_parity(self):
        physics = self.reference("animate", "motion-physics.md")
        for token in ("no-slip", "actual receiving surface", "mass conservation",
                      "remote accumulation", "damped impulse", "solver samples/checkpoints"):
            self.assertIn(token, physics)
        self.assertLessEqual(len(physics.splitlines()), 35)
        performance = self.reference("animate", "rendering-performance.md")
        for token in ("InstancedMesh", "accumulation pools", "bounded reusable slots"):
            self.assertIn(token, performance)
        audit = self.reference("animate", "audit-protocol.md")
        weights = [int(v) for v in re.findall(r"\|\s*(\d+)\s*\|", audit)]
        self.assertEqual(weights, [30, 20, 20, 15, 10, 5, 100])
        self.assertIn("PASS only at >=95", audit)
        vetoes = next(line for line in audit.splitlines() if line.startswith("Critical vetoes:"))
        for token in ("wrong-axis kinematics", "remote disconnected accumulation",
                      "mass-balance error", "nondeterministic load-coupled response"):
            self.assertIn(token, vetoes)
        for skill, scenarios in (("animate", ("Rolling, geared, or articulated mechanism",
                                             "Material transfer (pouring", "Load impact on compliant body")),
                                 ("delegate", ("Parallel texture producer",))):
            path = (ROOT / self.skills[skill]["path"]).parent / "evaluations" / "SCENARIOS.md"
            table = path.read_text(encoding="utf-8").splitlines()
            rows = [i for i, line in enumerate(table) if line.startswith("|")]
            self.assertEqual(rows, list(range(rows[0], rows[-1] + 1)))
            self.assertTrue(all(table[i].count("|") == 3 for i in rows))
            for scenario in scenarios:
                self.assertTrue(any(scenario in table[i] for i in rows), scenario)

    def test_texture_slot_example_rejects_malformed_nested_values(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node.js required for texture example test")
        source = self.reference("3d", "rendering-delivery.md")
        match = re.search(r"```js\n(function resolveTexture\(.*?\n\})\n", source, re.S)
        self.assertIsNotNone(match, "texture example must be executable")
        script = match.group(1) + """
const assert = require('node:assert/strict');
const tex = {isTexture: true};
assert.equal(resolveTexture({bumpMap: tex}, 'bumpMap'), tex);
assert.equal(resolveTexture({roughnessMap: tex}, 'roughnessMap'), tex);
assert.equal(resolveTexture({}, 'bumpMap'), null);
assert.equal(resolveTexture(null, 'bumpMap'), null);
assert.equal(resolveTexture({bumpMap: null}, 'bumpMap'), null);
assert.equal(resolveTexture(tex, 'bumpMap', {allowDirect: true}), tex);
assert.throws(() => resolveTexture(tex, 'bumpMap'), TypeError);
assert.throws(() => resolveTexture({}, 'bumpMap', {required: true}), TypeError);
assert.throws(() => resolveTexture({bumpMap: {}}, 'bumpMap'), TypeError);
assert.throws(() => resolveTexture({bumpMap: {isTexture: false}}, 'bumpMap'), TypeError);
assert.throws(() => resolveTexture({roughnessMap: {map: tex}}, 'roughnessMap'), TypeError);
"""
        subprocess.run([node, "-e", script], check=True, capture_output=True, timeout=20)


    def test_3d_v251_single_flight_raf_and_drag_gate(self):
        skill = (Path(__file__).resolve().parents[1]
                 / "skills/visualization/3d-modeling/3d/SKILL.md").read_text(encoding="utf-8")
        for token in ("inTick", "!rafId", "requestAnimationFrame"):
            self.assertIn(token, skill)
        for reference, tokens in (
            ("rendering-delivery.md", (
                "Single-flight", "2^N", "inTick", "!rafId", "PMREMGenerator",
                "vertexColors: true", "setPixelRatio",
            )),
            ("audit-protocol.md", (
                "Interactive drag & single-flight rAF performance gate",
                "mousePressed", "shadowMap.needsUpdate",
                "activeLoopCompiles === 0", "idle_frames_1s === 0",
            )),
        ):
            source = self.reference("3d", reference)
            for token in tokens:
                with self.subTest(reference=reference, token=token):
                    self.assertIn(token, source)


if __name__ == "__main__":
    unittest.main()

def test_scale_adaptive_rendering_contract():
    root = Path(__file__).resolve().parents[1] / "skills/visualization/3d-modeling"
    rendering = (root / "3d/references/rendering-delivery.md").read_text()
    interior = (root / "architecture-interior/references/interior-protocol.md").read_text()
    for contract in (rendering, interior):
        for token in ("500", "10000", "1.5", "512×512", "256×256"):
            assert token in contract
