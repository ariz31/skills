"""Regression tests for static viewer performance decisions."""
import importlib.util
import tempfile
import sys
import subprocess
import json
from pathlib import Path
import unittest

_PATH = Path(__file__).resolve().parents[1] / "skills/visualization/3d-modeling/bim/scripts/bim_static_audit.py"
_SPEC = importlib.util.spec_from_file_location("bim_perf_fixture", _PATH)
PERF = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(PERF)
LOOP = """
let rafId = null;
function schedule() { if (!rafId && !document.hidden) rafId = requestAnimationFrame(draw); }
document.addEventListener('visibilitychange', () => {
  if (document.hidden) cancelAnimationFrame(rafId);
  else schedule();
});
const renderer = new THREE.WebGLRenderer({antialias:true});
"""


class BIMPerfAuditTests(unittest.TestCase):
    def audit(self, js="", css="", loop=LOOP, **kwargs):
        source = f"<style>{css}</style>\n<script>{loop}\n{js}</script>"
        return PERF.audit_webgl_perf(source, **kwargs)

    def check(self, rule, js="", css="", **kwargs):
        return self.audit(js, css, **kwargs)["checks"][rule]

    def test_clean_viewer_and_renderer_detection(self):
        report = self.audit("renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));", strict=True)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["violations"], [])
        self.assertTrue(report["strict"])
        self.assertTrue(PERF.has_webgl_renderer(f"<script type=module>{LOOP}</script>"))
        for html in ('<canvas></canvas>', '<div>new THREE.WebGLRenderer()</div>',
                     '<script>//new WebGLRenderer()</script>',
                     '<script>const x="new WebGLRenderer()";</script>',
                     '<script type="application/json">new WebGLRenderer()</script>'):
            self.assertFalse(PERF.has_webgl_renderer(html), html)

    def test_quoted_libraries_and_comments(self):
        js = """
const base = "https://example.test/cache";
/* {logarithmicDepthBuffer:true} */
// new THREE.MeshPhysicalMaterial({}); renderer.setPixelRatio(2);
const str = "{logarithmicDepthBuffer: true}";
const tpl = `https://x.test//y /* bim-perf: allow-log-depth-file */ new PointLight()`;
const checked = {mylogarithmicDepthBuffer: true};
"""
        self.assertEqual(self.audit(js, "a{background:url(https://example.test/a//b.png)}")["status"], "PASS")
        self.assertFalse(self.check("early_z_enabled", js + '{ "logarithmicDepthBuffer" :true }')["pass"])

    def test_opt_out_is_scoped_to_the_same_or_preceding_line(self):
        rule = "early_z_enabled"
        self.assertTrue(self.check(rule, '/* bim-perf: allow-log-depth justified */\n{logarithmicDepthBuffer:true}')["pass"])
        self.assertTrue(self.check(rule, '{logarithmicDepthBuffer:true} /* bim-perf: allow-log-depth */')["pass"])
        self.assertFalse(self.check(rule, '/* bim-perf: allow-log-depth */\n\n{logarithmicDepthBuffer:true}')["pass"])
        result = self.check(rule, '/* bim-perf: allow-log-depth */\n{x:0}\n{logarithmicDepthBuffer:true}')
        self.assertFalse(result["pass"])
        self.assertFalse(result["opt_out"])
        self.assertTrue(self.check(rule, '{logarithmicDepthBuffer:true}', '/* bim-perf: allow-log-depth-file */')["pass"])

    def test_nested_arguments_and_exact_zero_forms(self):
        rule = "point_light_budget"
        for form in ("0", "-0", "+0", "0.", "0.0", ".00", "0e0", "0.0e0", "0x00"):
            with self.subTest(form=form):
                decl = f"this.a$b = new THREE.PointLight(new THREE.Color(1, 0, 0), {form});"
                self.assertEqual(self.check(rule, decl)["unhidden_zero_intensity"], 1)
                self.assertEqual(self.check(rule, decl + "\nthis.a$b.visible = false;")["unhidden_zero_intensity"], 0)
                self.assertEqual(self.check(rule, decl + "\nxthis.a$b.visible = false;")["unhidden_zero_intensity"], 1)
        for form in ("0.5", "0.05", ".005", "0xff"):
            self.assertTrue(self.check(rule, f"const x = new THREE.PointLight(color(1, 0, 0), {form});")["pass"])
        bound = "let a = new PointLight(0, 0);"
        self.assertTrue(self.check(rule, bound + "\n"*10 + "a.visible=false;")["pass"])
        self.assertFalse(self.check(rule, bound + "\n"*11 + "a.visible=false;")["pass"])
        self.assertFalse(self.check(rule, bound + '\nconst s = "a.visible=false;";')["pass"])

    def test_light_budget_exempts_only_its_rule_and_scoped_lines(self):
        lights = "\n".join(f"const l{i} = new PointLight(0, 1);" for i in range(7))
        self.assertFalse(self.check("point_light_budget", lights)["pass"])
        allowed = lights + " /* bim-perf: allow-point-lights */"
        self.assertTrue(self.check("point_light_budget", allowed)["pass"])
        result = self.check("point_light_budget", lights + "\nconst x=new PointLight(0,0);",
                            "/* bim-perf: allow-point-lights-file */")
        self.assertEqual(result["count"], 8)
        self.assertEqual(result["unhidden_zero_intensity"], 1)
        self.assertTrue(result["opt_out"])
        self.assertFalse(result["pass"])

    def test_all_blur_patterns_and_zero_reset(self):
        rule = "no_webgl_backdrop_blur"
        css = "x { BACKDROP-FILTER: brightness(1) BlUr(4px) }"
        js = """el.style.backdropFilter = 'blur(3px)';
el.style.webkitBackdropFilter = `contrast(1) blur(var(--radius))`;
el.style.setProperty("-WEBKIT-BACKDROP-FILTER", 'blur(' + r + 'px)');"""
        result = self.check(rule, js, css)
        self.assertEqual((result["css_matches"], result["js_matches"]), (1, 3))
        self.assertFalse(self.check(rule, js, "/* bim-perf: allow-backdrop-blur-file */")["pass"])
        for zero in ("0", "0.", "0px", "0.00rem", ".0%"):
            self.assertTrue(self.check(rule, f'el.style.backdropFilter = "blur({zero})"',
                                       f'a {{ backdrop-filter: blur({zero}); --custom-backdrop-filter: blur(5px); }}')["pass"])
        self.assertTrue(self.check(rule, """const s="el.style.backdropFilter='blur(3px)'"; // style blur""",
                                   "a { background: url(https://host/a/*image*/); }")["pass"])

    def test_dpr_literals_caps_and_unresolved(self):
        rule = "dpr_cap_1_5"
        cases = [
            ("1.5", True), ("1.5001", False), ("window.devicePixelRatio || 1", False),
            ("globalThis.devicePixelRatio ?? 1.2", False), ("self.devicePixelRatio", False),
            ("Math.min(2, 1.5, window.devicePixelRatio)", True),
            ("Math.min(1.6, window.devicePixelRatio)", False),
            ("Math.min(f(1, 2), 1.2, devicePixelRatio)", True),
            ("Math.min(devicePixelRatio, UNKNOWN)", False), ("Math.min(2, devicePixelRatio)", False),
            ("MAX", False), ("Math.min(devicePixelRatio, MAX)", False),
        ]
        for expr, ok in cases:
            with self.subTest(expr=expr):
                result = self.check(rule, f"const MAX=2; renderer.setPixelRatio({expr});")
                self.assertEqual(result["pass"], ok)
        self.assertEqual(self.check(rule, "renderer.setPixelRatio(Math.min(MAX, devicePixelRatio));")["unresolved_caps"], 1)
        self.assertTrue(self.check(rule, "const MAX=1.5; renderer.setPixelRatio(Math.min(MAX, devicePixelRatio));")["pass"])
        self.assertTrue(self.check(rule, "/* bim-perf: allow-dpr */ renderer.setPixelRatio(2);")["pass"])

    def test_physical_material_nested_options_and_allowances(self):
        rule = "glazing_shader_hygiene"
        expected = {
            "color: make({transmission:1}), transmission: 0.0": False,
            "color: make({transmission:1})": False,
            "'transmission': 0.7": True, "clearcoat: 0.2, transmission:0": True,
            "sheen: .3": True, "sheen: 0, clearcoat:0.0": False,
        }
        for props, ok in expected.items():
            self.assertEqual(self.check(rule, f"new THREE.MeshPhysicalMaterial({{{props}}})")["pass"], ok)
        self.assertTrue(self.check(rule, "/* bim-perf: allow-physical-mat */ new MeshPhysicalMaterial({})")["pass"])

    def test_loop_does_not_treat_literals_as_hygiene_or_support_optout(self):
        report = self.audit('const str="if (rafId) cancelAnimationFrame(rafId); document.hidden";',
                            "/* bim-perf: allow-loop-and-visibility-hygiene-file */",
                            "const renderer = new WebGLRenderer(); document.addEventListener('visibilitychange', () => {});")
        rule = report["checks"]["loop_and_visibility_hygiene"]
        self.assertFalse(rule["pass"])
        self.assertFalse(rule["single_flight_raf"])
        self.assertFalse(rule["hidden_pause"])

    def test_scheduler_needs_actual_guard_and_pause(self):
        bare = """let rafId; if(rafId) console.log(rafId);
function draw(){requestAnimationFrame(draw);requestAnimationFrame(draw)};
console.log(document.hidden); document.addEventListener('visibilitychange',()=>{});
const renderer = new WebGLRenderer();"""
        result = self.check("loop_and_visibility_hygiene", loop=bare)
        self.assertFalse(result["single_flight_raf"])
        self.assertFalse(result["hidden_pause"])
        demand = """let rafId;
function schedule() { if (rafId) return; rafId = requestAnimationFrame(draw); }
function onVisible() { if(document.hidden) cancelAnimationFrame(rafId); else schedule(); }
document.addEventListener('visibilitychange', onVisible);"""
        self.assertTrue(self.check("loop_and_visibility_hygiene", loop=demand)["pass"])
        self.assertFalse(self.check("loop_and_visibility_hygiene", "requestAnimationFrame(draw);")["pass"])

    def test_shadowed_dpr_constants_fail_closed(self):
        expr = "renderer.setPixelRatio(Math.min(MAX,window.devicePixelRatio));"
        for scoped in (f"function setup(MAX){{{expr}}} setup(2)",
                       f"const setup = MAX => {{{expr}}}; setup(2)",
                       f"const setup = ({{MAX}}) => {{{expr}}}; setup({{MAX:2}})",
                       f"try {{}} catch (MAX) {{{expr}}}",
                       f"function setup(){{let MAX=2; {expr}}} setup()",
                       f"function setup(){{const {{MAX}}=config; {expr}}} setup()"):
            with self.subTest(scoped=scoped):
                self.assertFalse(self.check("dpr_cap_1_5", "const MAX=1.5;" + scoped)["pass"])

    def test_regex_literal_does_not_swallow_renderer_or_misread_division(self):
        self.assertTrue(PERF.has_webgl_renderer(
            "<script>const p=/'/; const x=a/2; const renderer = new THREE.WebGLRenderer();</script>"))
        self.assertFalse(PERF.has_webgl_renderer(
            "<script>const p=/new WebGLRenderer\\(/;</script>"))

    def test_visibility_reenabled_and_literal_false_material_options(self):
        self.assertFalse(self.check("point_light_budget",
                         "const a=new PointLight(0,0); a.visible=false; a.visible=true;")["pass"])
        self.assertFalse(self.check("glazing_shader_hygiene",
                         "new MeshPhysicalMaterial({transmission:null,clearcoat:false})")["pass"])

    def test_demand_frame_docs_and_compound_guard(self):
        documented = """let rafId = 0;
function requestRender() {
  if (!rafId && !inTick) rafId = requestAnimationFrame(tick);
}
function cancelDemandFrame() { cancelAnimationFrame(rafId); rafId = 0; }
function tick() {
  rafId = 0;
  if ((keepGoing || needsRender) && !rafId && !document.hidden) rafId = requestAnimationFrame(tick);
}
document.addEventListener('visibilitychange', () => {
  if (document.hidden) cancelDemandFrame(); else requestRender();
});"""
        self.assertTrue(self.check("loop_and_visibility_hygiene", loop=documented)["pass"])
        self.assertFalse(self.check("loop_and_visibility_hygiene", loop=documented.replace(
            "!rafId && !inTick", "!rafId || !inTick"))["pass"])


class BIMPerfCLITests(unittest.TestCase):
    def call(self, js, *args):
        viewer = (
            "<!doctype html><canvas></canvas><select id='rebar-subfilter'></select>"
            + "".join(f"<input type='radio' name='layer' data-bim-layer='{name}'>"
                      for name in sorted(PERF.LAYERS))
            + "".join(f"<button data-bim-xray='{i}'></button>" for i in range(1, 8))
            + "<script>const mesh = new THREE.InstancedMesh(g,m,n); "
              "window.addEventListener('keydown', e => { if (e.altKey && e.key) switchMode(e.key); });"
            + js + "</script>"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "viewer.html"
            path.write_text(viewer, encoding="utf-8")
            result = subprocess.run([sys.executable, str(_PATH), "--html", str(path), "--json", *args],
                                    check=False, capture_output=True, text=True, timeout=20)
        return result.returncode, json.loads(result.stdout)

    def test_strict_advisory_automatic_and_disabled_modes(self):
        rc, report = self.call(LOOP, "--perf-gate", "--strict")
        self.assertEqual((rc, report["perf_gate"]["status"]), (0, "PASS"))
        slow = LOOP + "\nrenderer.setPixelRatio(window.devicePixelRatio);"
        for strict in (False, True):
            rc, report = self.call(slow, *(["--strict"] if strict else []))
            self.assertEqual((rc, report["status"], report["perf_gate"]["status"]),
                             (int(strict), "FAIL", "FAIL"))
            self.assertIn("dpr_cap_1_5", {item["rule"] for item in report["perf_gate"]["violations"]})
        rc, report = self.call(slow, "--no-perf-gate", "--strict")
        self.assertEqual(rc, 0)
        self.assertNotIn("perf_gate", report)
        rc, report = self.call("", "--strict")
        self.assertEqual(rc, 0)
        self.assertNotIn("perf_gate", report)
