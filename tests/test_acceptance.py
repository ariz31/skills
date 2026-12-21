"""Executable acceptance coverage for validation and packaging."""
import copy
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_registry import validate, deterministic_route, is_chatgpt_only


class AcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads((ROOT / "registry.json").read_text(encoding="utf-8"))
        cls.skills = {s["id"]: s for s in cls.registry["skills"]}

    def test_gemini_module_suffix_rejected_by_validator_and_stager(self):
        from package_skill import stage_skills

        key = "architecture-walkthrough"
        for suffix in (".mjs", ".CJS"):
            with self.subTest(suffix=suffix), tempfile.TemporaryDirectory() as td:
                root = Path(td) / "repo"
                shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
                registry = copy.deepcopy(self.registry)
                skill = next(s for s in registry["skills"] if s["id"] == key)
                bad = (root / skill["path"]).parent / "references" / ("bad" + suffix)
                # The disposable copy inherits the source directory modes in read-only CI.
                bad.parent.chmod(0o755)
                bad.write_text("// incompatible module suffix")
                issues = validate(root, registry)["errors"]
                self.assertTrue(any(e["rule"] == "V22" and e["skill_id"] == key for e in issues))
                skill["references"].append(bad.relative_to(root).as_posix())
                for platform in ("gemini-task", "portable", "codex"):
                    output = Path(td) / platform
                    with self.assertRaisesRegex(ValueError, "Gemini-disallowed"):
                        stage_skills(root, registry, [key], platform=platform, output_dir=output, revision="fixture")
                    self.assertFalse(output.exists())

    def test_gemini_walkthrough_archive_has_executable_commonjs_only(self):
        from package_skill import stage_skills

        with tempfile.TemporaryDirectory() as td:
            stage_skills(ROOT, self.registry, ["architecture-walkthrough"],
                         platform="gemini-task", output_dir=Path(td), fmt="zip")
            (archive,) = Path(td).glob("*.zip")
            with zipfile.ZipFile(archive) as zipped:
                names = zipped.namelist()
                self.assertFalse(any(n.lower().endswith((".mjs", ".cjs", ".yaml")) for n in names))
                (verifier,) = [n for n in names if n.endswith("/scripts/verify_walkthrough_template.js") or n == "scripts/verify_walkthrough_template.js"]
                self.assertEqual((zipped.getinfo(verifier).external_attr >> 16) & 0o777, 0o755)
                self.assertTrue(any(n.endswith("references/invariants.md") for n in names))

    def validate_copy(self, mutation=None, registry_mutation=None, **options):
        with tempfile.TemporaryDirectory() as td:
            copyroot = Path(td) / "repo"
            shutil.copytree(ROOT, copyroot, ignore=shutil.ignore_patterns(".git", "__pycache__", "dist"), copy_function=shutil.copyfile)
            for directory in [copyroot, *copyroot.rglob("*")]:
                if directory.is_dir():
                    directory.chmod(0o755)
            data = copy.deepcopy(self.registry)
            if mutation:
                mutation(copyroot)
            if registry_mutation:
                registry_mutation(data)
            return validate(copyroot, data, trigger_file=copyroot / "evaluations/triggers.json", **options)

    def test_release_version_and_catalog(self):
        # Release-wide metadata belongs here, not in historical skill regressions.
        self.assertEqual(self.registry["version"], "1.35.1")
        for key, version in {"3d": "2.7.2", "bim": "1.3.2", "architecture-walkthrough": "1.3.3",
                             "architecture-interior": "1.2.2", "2d": "1.0.1", "sim": "1.0.3",
                             "process": "1.0.2"}.items():
            self.assertEqual(self.skills[key]["version"], version)
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("## " + self.registry["version"] + "\n", changelog)
        active = [s for s in self.registry["skills"] if s["status"] == "active"]
        self.assertEqual(len(active), 57)
        self.assertEqual(len([s for s in self.registry["skills"] if s["status"] == "draft"]), 10)
        self.assertEqual(sum(not is_chatgpt_only(s) for s in active), 54)
        self.assertEqual({s["id"] for s in active if is_chatgpt_only(s)},
                         {"chatgpt-diff", "chatgpt-implement", "chatgpt-persist"})

    def test_hardening_description_and_standard_document_links(self):
        clean = validate(ROOT, self.registry, forbid_typographic_dashes=True)
        self.assertEqual(clean["errors"] + clean["warnings"], [])
        self.assertLessEqual(clean["codex_catalog_chars"], 6335)
        targets = {"max": 680, "ultra": 680, "ultra-max": 680, "msdeck": 647,
                   "mcq": 623, "handout": 607, "animate": 637, "3d": 658, "update": 689}
        for key, cap in targets.items():
            with self.subTest(skill=key):
                self.assertLessEqual(clean["word_counts"][key], cap)

        def drift_registry(data):
            next(s for s in data["skills"] if s["id"] == "pr-audit")["description"] += " Stale."

        def remove_links(root):
            path = root / self.skills["pr-audit"]["path"]
            text = path.read_text(encoding="utf-8")
            for relative in ("adapters/codex.md", "evaluations/SCENARIOS.md",
                             "references/audit-and-fixes-contract.md"):
                text = text.replace("(" + relative + ")", "(https://example.invalid/)")
            text += "\nBare path (adapters/codex.md) is not a link.\n"
            text += "<!-- [Hidden](evaluations/SCENARIOS.md) -->\n"
            text += "`[Sample](adapters/codex.md)` is not a link.\n"
            path.write_text(text, encoding="utf-8")

        bad = self.validate_copy(mutation=remove_links, registry_mutation=drift_registry)
        errors = [e for e in bad["errors"] if e.get("skill_id") == "pr-audit"]
        warnings = [e for e in bad["warnings"] if e.get("skill_id") == "pr-audit"]
        self.assertTrue(any(e["rule"] == "V7" for e in errors), errors)
        self.assertTrue(any(e["rule"] == "V21" and "audit-and-fixes-contract" in e["message"]
                            for e in errors), errors)
        self.assertEqual({e["message"].split(": ")[-1] for e in warnings if e["rule"] == "V21"},
                         {"adapters/codex.md", "evaluations/SCENARIOS.md"})

    def test_typographic_dash_guard_is_opt_in(self):
        def add_dashes(root):
            path = root / self.skills["pr-audit"]["path"]
            with path.open("a", encoding="utf-8") as handle:
                handle.write("\nTest phrase \u2013 detail \u2014 end.\n")

        self.assertFalse(any(e["rule"] == "V23" for e in self.validate_copy(mutation=add_dashes)["errors"]))
        checked = self.validate_copy(mutation=add_dashes, forbid_typographic_dashes=True)
        self.assertTrue(any(e["rule"] == "V23" and e.get("skill_id") == "pr-audit"
                            for e in checked["errors"]))

    def test_tenazas_hardening_contracts_and_word_budgets(self):
        checks = {
            "bim": ("1.3.2", 560, "references/audit-protocol.md",
                    ("activeXray === 0", "isolatedLayer", "0.05 m", "SHA-256")),
            "3d": ("2.7.2", 715, "references/rendering-delivery.md",
                   ("isHeadlessSoftwareRenderer", "py_compile", "emissive UV")),
            "minimalist-ui": ("1.0.1", 490, "references/ui-and-audit-contract.md",
                              ("Clean Viewport Shell", "RUNTIME_QA_OWNER", "95/100")),
            "infinite": ("1.0.1", 560, "references/infinite-contract.md",
                         ("15,000", "history.jsonl", "DIR-XX", "STOPPED")),
            "delegate": ("1.2.3", 600, "references/audit-contract.md",
                         ("peak budget", "close-up", "surgical patch")),
            "megacook": ("1.0.1", 590, "adapters/gemini-task.md",
                         ("RUNTIME_QA_OWNER", "patch specs", "task 07 alone")),
            "max": ("1.1.1", 740, "references/goal-audit-contract.md",
                    ("manifest SHA-256", "runtime non-regression")),
            "ultra": ("1.2.2", 736, "references/followup-contract.md",
                      ("suppress Ultra Phase 2", "DIR-XX")),
            "super-ultra-mega-max": ("1.1.1", 565, "references/loop-contract.md",
                                   ("campaign_state.py", "megacook_ready", "schedules:list")),
            "compact": ("1.0.2", 360, "references/output-contract-and-modes.md",
                        ("Campaign mode", "Section 4", "DIR-XX", "RUNTIME_QA_OWNER")),
        }
        for key, (version, cap, relative, tokens) in checks.items():
            with self.subTest(skill=key):
                skill = self.skills[key]
                self.assertEqual(skill["version"], version)
                path = ROOT / skill["path"]
                self.assertLessEqual(len(path.read_text(encoding="utf-8").split()), cap)
                contract = (path.parent / relative).read_text(encoding="utf-8")
                for token in tokens:
                    self.assertIn(token, contract)
        for key in ("3d", "bim", "minimalist-ui", "megacook"):
            adapter = ROOT / self.skills[key]["adapters"]["gemini-task"]
            self.assertIn("RUNTIME_QA_OWNER", adapter.read_text(encoding="utf-8"))

    def test_architecture_companion_ssot_contract(self):
        for key, protocol in (("architecture-walkthrough", "scene-and-ui-protocol.md"),
                              ("architecture-interior", "interior-protocol.md")):
            root = (ROOT / self.skills[key]["path"]).parent
            skill = (root / "SKILL.md").read_text()
            reference = (root / "references" / protocol).read_text()
            scenarios = (root / "evaluations/SCENARIOS.md").read_text()
            self.assertLessEqual(len(skill.split()), 750)
            for token in ("standalone HTML per skill", "plan_manifest.json/SPEC", "rebuild"):
                self.assertIn(token, skill)
            for token in ("plan_manifest.json", "stable", "millimeter precision", "same shared revision",
                          "mixed-revision", "native controls", "last valid revision", "walkableZones",
                          "interiorZones", "penetrations", "lintel"):
                self.assertIn(token, reference)
            for token in ("standalone HTML", "millimeter precision", "M1–M7", "BIM gates"):
                self.assertIn(token, scenarios)

    def test_infinite_explicit_modifier_contract(self):
        entry = self.skills["infinite"]
        self.assertEqual(entry["required_dependencies"], [])
        self.assertIn("infinite", self.registry["packs"]["core"]["skills"])
        self.assertIn("infinite", self.registry["policies"]["explicit_only"])
        self.assertFalse(entry["codex"]["allow_implicit_invocation"])
        for coordinator in ("delegate", "max", "ultra", "ultra-max", "super-ultra-mega-max", "persist", "improve"):
            self.assertIn("infinite", self.skills[coordinator]["optional_dependencies"])
        for platform in entry["platforms"]:
            for token in ("@INFINITE", "/infinite", "$infinite"):
                self.assertEqual(deterministic_route(token + " refine the draft", self.skills, platform), ("execute", ["infinite"]))
        for prompt in ("Explain an infinite series", "Why did this infinite loop hang?", "@infinite-loop", "ariz31/skills/infinite"):
            self.assertEqual(deterministic_route(prompt, self.skills), ("execute", []))
        self.assertEqual(deterministic_route("@ultra @infinite refine the draft", self.skills),
                         ("execute", ["delegate", "max", "compact", "ultra", "infinite"]))
        self.assertEqual(deterministic_route("What does @infinite do?", self.skills), ("ordinary_assistance", []))

    def test_auto_promotion_and_packaging(self):
        entry = self.skills["auto"]
        self.assertEqual(entry["version"], "1.0.0")
        self.assertFalse(entry["codex"]["allow_implicit_invocation"])
        self.assertIn("auto", self.registry["policies"]["explicit_only"])
        for command in ("@AUTO", "/auto", "$auto"):
            self.assertEqual(deterministic_route(command + " build", self.skills), ("execute", ["auto"]))
        for prompt in ("What does @auto do?", "Android Auto", "auto-save", "autocomplete"):
            self.assertNotIn("auto", deterministic_route(prompt, self.skills)[1])
        self.assertEqual(set(deterministic_route("@auto @ultra build", self.skills)[1]), {"auto", "ultra", "compact", "max", "delegate"})
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", "auto",
                            "--platform", "codex", "--format", "dir", "--bundle-invariants",
                            "--output-dir", tmp], check=True, capture_output=True)
            for path in entry["scripts"]:
                original = ROOT / path
                installed = Path(tmp) / "auto" / "scripts" / original.name
                self.assertEqual(hashlib.sha256(original.read_bytes()).digest(),
                                 hashlib.sha256(installed.read_bytes()).digest())
                self.assertTrue(installed.stat().st_mode & 0o100)

    def test_megacook_explicit_only_and_modifier_composition(self):
        entry = self.skills["megacook"]
        policy = self.registry["policies"]
        self.assertIn("megacook", policy["explicit_only"])
        self.assertFalse(entry["codex"]["allow_implicit_invocation"])
        self.assertEqual(entry["required_dependencies"], [])
        for platform in entry["platforms"]:
            for command in ("@MEGACOOK", "/megacook", "$megacook"):
                self.assertEqual(deterministic_route(command + " develop the draft", self.skills, platform),
                                 ("execute", ["megacook"]))
        for modifier in ("persist", "improve", "infinite"):
            self.assertIn("megacook", policy["contextual_composition"][modifier])
            self.assertIn(modifier, policy["contextual_composition"]["megacook"])
            mode, selected = deterministic_route("@megacook @" + modifier + " develop the draft", self.skills)
            self.assertEqual(mode, "execute")
            self.assertEqual(set(selected), {"megacook", modifier})

    def test_minima_promotion(self):
        entry = self.skills["minima"]
        self.assertEqual(entry["version"], "1.0.0")
        self.assertIn("minima", self.registry["packs"]["core"]["skills"])
        self.assertFalse(entry["codex"]["allow_implicit_invocation"])
        for coord in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertIn("minima", self.skills[coord]["optional_dependencies"])
            self.assertIn("minima", self.registry["policies"]["contextual_composition"][coord])
        for cmd in ("@minima", "/minima", "$minima"):
            self.assertEqual(deterministic_route(cmd + " edit a file", self.skills), ("execute", ["minima"]))
        self.assertEqual(deterministic_route("minimum width minimalist UI", self.skills), ("execute", []))
        body = (ROOT / entry["path"]).read_text()
        for needle in ("one bounded direct recovery", "Never skip mandatory", "do not spawn subagents", "current request", "audited workflow"):
            self.assertIn(needle.lower(), body.lower())
        self.assertTrue((ROOT / entry["path"]).parent.joinpath("evaluations/SCENARIOS.md").exists())
        for domain in ("3d", "architecture-walkthrough", "architecture-interior", "cad", "structural"):
            self.assertTrue({"bim", "render"} <= set(self.skills[domain]["optional_dependencies"]))

    def test_positive(self):
        result = self.validate_copy()
        self.assertEqual(result["status"], "pass", result)
        self.assertEqual(result["active_skills"], sum(s["status"]=="active" for s in self.registry["skills"]))
        self.assertTrue(all(n <= 800 for n in result["word_counts"].values()))

    def test_word_cap(self):
        def mutate(root):
            file = root / self.skills["ask"]["path"]
            with file.open("a", encoding="utf-8") as f:
                f.write("\n" + "word " * 850)
        result = self.validate_copy(mutate)
        self.assertEqual(result["status"], "fail")
        self.assertTrue(any(x["rule"] == "V8" for x in result["errors"]), result)

    def test_escaped_link(self):
        def mutate(root):
            file = root / self.skills["max"]["path"]
            with file.open("a", encoding="utf-8") as f:
                f.write("\n[bad](../delegate/SKILL.md)\n")
        result = self.validate_copy(mutate)
        self.assertTrue(any(x["rule"] == "V12" for x in result["errors"]), result)

    def test_missing_local_link(self):
        def mutate(root):
            file = root / self.skills["count"]["path"]
            with file.open("a", encoding="utf-8") as f:
                f.write("\n[bad](references/missing.md)\n")
        result = self.validate_copy(mutate)
        self.assertTrue(any(x["rule"] == "V12" for x in result["errors"]), result)

    def test_cycle(self):
        def mutate(data):
            next(s for s in data["skills"] if s["id"] == "delegate")["required_dependencies"] = ["max"]
        result = self.validate_copy(registry_mutation=mutate)
        self.assertTrue(any(x["rule"] == "V11" and "cycle" in x["message"] for x in result["errors"]), result)

    def test_optional_cycle_is_advisory(self):
        def mutate(data):
            next(s for s in data["skills"] if s["id"] == "delegate")["optional_dependencies"].append("ask")
        def prose_mutation(root):
            p = root / self.skills["delegate"]["path"]
            with p.open("a", encoding="utf-8") as f: f.write("\nUse ask in this synthetic fixture.\n")
        result = self.validate_copy(prose_mutation, mutate)
        self.assertEqual(result["status"], "pass", result)
        self.assertTrue(any(x["rule"] == "V11" and "cycle" in x["message"] for x in result["warnings"]), result)

    def test_protected_package_output(self):
        for folder in ("docs", "scripts", "tests", ".git"):
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", "estimate",
                 "--format", "zip", "--output-dir", str(ROOT / folder / "nested"), "--dry-run"],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("unsafe output path", result.stderr)

    def test_read_only_and_install_routing(self):
        self.assertEqual(deterministic_route("Use ariz31/skills @review audit code", self.skills),
                         ("execute", ["review"]))
        self.assertEqual(deterministic_route("install ariz31/skills estimate", self.skills),
                         ("install", ["estimate"]))
        self.assertEqual(deterministic_route("@delegate split this task", self.skills),
                         ("execute", ["delegate"]))
        self.assertEqual(deterministic_route("@ask @estimate price a house", self.skills),
                         ("clarify_first", ["ask", "estimate"]))

    def test_estimate_zip_determinism_and_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            args = [sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", "estimate",
                    "--platform", "gemini-task", "--format", "zip"]
            archives = []
            for dest in (out / "one", out / "two"):
                subprocess.run(args + ["--output-dir", str(dest)], cwd=ROOT, check=True, capture_output=True, text=True)
                archives.append(next(dest.glob("*.zip")))
            self.assertEqual(archives[0].read_bytes(), archives[1].read_bytes())
            with zipfile.ZipFile(archives[0]) as z:
                names = set(z.namelist())
                self.assertEqual(names, {"estimate/" + p for p in (
                    "SKILL.md", "adapters/gemini-task.md", "references/invariants.md",
                    "references/ph-compliance-and-vat.md", "references/reconciliation-and-audit.md",
                    "references/structural_model.v1.schema.json", "scripts/reconcile_boq.py",
                    "PACKAGE_MANIFEST.json")})
                manifest = json.loads(z.read("estimate/PACKAGE_MANIFEST.json"))
                self.assertEqual(manifest["required_dependencies"], [])
                for p, digest in manifest["files"].items():
                    self.assertEqual(digest, "sha256:" + hashlib.sha256(z.read("estimate/" + p)).hexdigest())

    def test_sim_structural_routes_and_contract(self):
        self.assertEqual(deterministic_route("@structural @sim frame", self.skills),
                         ("execute", ["structural", "sim"]))
        self.assertEqual(deterministic_route("/simulate oscillator", self.skills),
                         ("execute", ["sim"]))
        result=self.validate_copy()
        self.assertEqual(result["warnings"], [], result)
        with tempfile.TemporaryDirectory() as td:
            for platform in ("gemini-task","antigravity","codex","portable"):
                dest=Path(td)/platform
                subprocess.run([sys.executable,str(ROOT/"scripts/package_skill.py"),
                    "--skill","sim","--platform",platform,"--output-dir",str(dest)],
                    cwd=ROOT,check=True,capture_output=True,text=True)
                self.assertEqual((dest/"sim/references/structural_model.v1.schema.json").read_bytes(),
                                 (ROOT/"contracts/structural_model.v1.schema.json").read_bytes())

    def test_codex_catalog(self):
        result=self.validate_copy()
        self.assertLessEqual(result["codex_catalog_chars"],6400)

    def test_openai_metadata_parity(self):
        def mutate(root):
            p=root/self.skills["compact"]["codex"]["openai_yaml"]
            p.write_text(p.read_text().replace("false","true"))
        self.assertTrue(any(x["rule"]=="V15" for x in self.validate_copy(mutate)["errors"]))

    def test_catalog_limit(self):
        result=validate(ROOT,copy.deepcopy(self.registry),max_catalog_chars=1)
        self.assertTrue(any(x["rule"]=="V16" for x in result["errors"]))

    def test_dollar_routing(self):
        self.assertEqual(deterministic_route("$compact -> $review",self.skills),("execute",["compact"]))
        self.assertEqual(deterministic_route("install ariz31/skills $compact",self.skills),("install",["compact"]))
        self.assertEqual(deterministic_route("$100 $boq",self.skills),("execute",[]))

    def test_repo_root_reference(self):
        def mutate(root):
            p=root/self.skills["count"]["path"]
            p.write_text(p.read_text()+"\nUse `docs/INVARIANTS.md`.\n")
        self.assertTrue(any(x["rule"]=="V12" for x in self.validate_copy(mutate)["errors"]))

    def test_analyze_routes_and_packaging(self):
        for command in ("@analyze", "/analysis", "$analyze", "$analysis"):
            self.assertEqual(deterministic_route(command + " profile dataset", self.skills),
                             ("execute", ["analyze"]))
        self.assertEqual(deterministic_route("@analyze @sim fit and simulate", self.skills),
                         ("execute", ["analyze", "sim"]))
        self.assertEqual(deterministic_route("@ultra @analyze profile dataset", self.skills),
                         ("execute", ["delegate", "max", "compact", "ultra", "analyze"]))
        with tempfile.TemporaryDirectory() as td:
            for platform in ("gemini-task", "antigravity", "codex", "portable"):
                dest = Path(td) / platform
                subprocess.run([sys.executable, str(ROOT/"scripts/package_skill.py"), "--skill", "analyze",
                                "--platform", platform, "--bundle-invariants", "--output-dir", str(dest)],
                               check=True, capture_output=True)
                skill = dest / "analyze"
                self.assertEqual((skill/"references/invariants.md").read_bytes(),
                                 (ROOT/"docs/INVARIANTS.md").read_bytes())
                self.assertEqual((skill/"SKILL.md").read_text().count("Apply the bundled"), 1)
                self.assertEqual((skill/"agents/openai.yaml").exists(), platform in ("codex", "portable"))
                manifest = json.loads((skill/"PACKAGE_MANIFEST.json").read_text())
                self.assertEqual(manifest["id"], "analyze")
                self.assertEqual(manifest["version"], self.skills["analyze"]["version"])
                ui = "references/html-dashboard-ui.md"
                self.assertIn(ui, manifest["files"])
                canonical = ROOT / self.skills["analyze"]["path"]
                self.assertEqual((skill/ui).read_bytes(), (canonical.parent/ui).read_bytes())
                self.assertNotIn("evaluations/SCENARIOS.md", manifest["files"])
                for path, digest in manifest["files"].items():
                    self.assertEqual(digest, "sha256:" + hashlib.sha256((skill/path).read_bytes()).hexdigest())

    def test_handout_routes_and_packaging(self):
        for command in ("@handout", "/handout", "$handout"):
            self.assertEqual(deterministic_route(command + " create lecture handout", self.skills),
                             ("execute", ["handout"]))
        self.assertEqual(deterministic_route("@ask @handout build hydraulics packet", self.skills),
                         ("clarify_first", ["ask", "handout"]))
        self.assertEqual(deterministic_route("@structural @handout rc beam worked examples", self.skills),
                         ("execute", ["structural", "handout"]))
        self.assertEqual(deterministic_route("@review @handout audit existing handout", self.skills),
                         ("execute", ["review", "handout"]))
        self.assertEqual(deterministic_route("@ultra @handout steel design packet", self.skills),
                         ("execute", ["delegate", "max", "compact", "ultra", "handout"]))
        with tempfile.TemporaryDirectory() as td:
            for platform in ("gemini-task", "antigravity", "codex", "portable"):
                dest = Path(td) / platform
                subprocess.run([sys.executable, str(ROOT/"scripts/package_skill.py"), "--skill", "handout",
                                "--platform", platform, "--bundle-invariants", "--output-dir", str(dest)],
                               check=True, capture_output=True)
                skill = dest / "handout"
                self.assertEqual((skill/"references/invariants.md").read_bytes(),
                                 (ROOT/"docs/INVARIANTS.md").read_bytes())
                self.assertEqual((skill/"SKILL.md").read_text().count("Apply the bundled"), 1)
                self.assertEqual((skill/"agents/openai.yaml").exists(), platform in ("codex", "portable"))
                manifest = json.loads((skill/"PACKAGE_MANIFEST.json").read_text())
                self.assertEqual(manifest["id"], "handout")
                self.assertNotIn("evaluations/SCENARIOS.md", manifest["files"])
                for path, digest in manifest["files"].items():
                    self.assertEqual(digest, "sha256:" + hashlib.sha256((skill/path).read_bytes()).hexdigest())

    def test_architecture_interior_routes(self):
        key = "architecture-interior"
        entry = self.skills[key]
        self.assertEqual(entry["version"], "1.2.2")
        self.assertLessEqual(len(entry["description"]), 62)
        for alias in ("@", "/", "$"):
            self.assertEqual(deterministic_route(alias + key, self.skills), ("execute", [key]))
        for pack in ("ce", "teaching"):
            self.assertIn(key, self.registry["packs"][pack]["skills"])

    def test_workbook_routes_and_packaging(self):
        entry = self.skills["workbook"]
        self.assertEqual(entry["version"], "1.0.0")
        self.assertIn("workbook", self.registry["packs"]["teaching"]["skills"])
        self.assertTrue(entry["codex"]["allow_implicit_invocation"])
        for key in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertIn("workbook", self.skills[key]["optional_dependencies"])
            self.assertIn("workbook", self.registry["policies"]["contextual_composition"][key])
        for command in ("@workbook", "/workbook", "$workbook"):
            for host in entry["platforms"]:
                self.assertEqual(deterministic_route(command + " structural steel workbook", self.skills, platform=host),
                                 ("execute", ["workbook"]))
            self.assertEqual(deterministic_route("What is " + command + "?", self.skills),
                             ("ordinary_assistance", []))
        self.assertEqual(deterministic_route("@ask @workbook @analyze build hydraulics workbook", self.skills),
                         ("clarify_first", ["ask", "workbook", "analyze"]))
        self.assertEqual(deterministic_route("@ultra @workbook timber manual", self.skills),
                         ("execute", ["delegate", "max", "compact", "ultra", "workbook"]))
        self.assertEqual(deterministic_route("install ariz31/skills workbook", self.skills),
                         ("install", ["workbook"]))
        self.assertNotIn("workbook", deterministic_route("@handout 2-page statics formula sheet", self.skills)[1])
        with tempfile.TemporaryDirectory() as td:
            for platform in ("gemini-task", "antigravity", "codex", "portable"):
                dest = Path(td) / platform
                subprocess.run([sys.executable, str(ROOT/"scripts/package_skill.py"), "--skill", "workbook",
                                "--platform", platform, "--bundle-invariants", "--output-dir", str(dest)],
                               check=True, capture_output=True)
                skill = dest / "workbook"
                self.assertEqual((skill/"references/invariants.md").read_bytes(),
                                 (ROOT/"docs/INVARIANTS.md").read_bytes())
                self.assertTrue((skill/"scripts/verify_workbook_pdf.py").is_file())
                self.assertEqual((skill/"SKILL.md").read_text(encoding="utf-8").count("Apply the bundled"), 1)
                self.assertEqual((skill/"agents/openai.yaml").exists(), platform in ("codex", "portable"))
                manifest = json.loads((skill/"PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["id"], "workbook")
                self.assertNotIn("evaluations/SCENARIOS.md", manifest["files"])
                for path, digest in manifest["files"].items():
                    self.assertEqual(digest, "sha256:" + hashlib.sha256((skill/path).read_bytes()).hexdigest())

    def test_platform_packaging(self):
        with tempfile.TemporaryDirectory() as td:
            for platform in ("gemini-task","antigravity","codex","portable"):
                dest=Path(td)/platform
                subprocess.run([sys.executable,str(ROOT/"scripts/package_skill.py"),"--skill","compact","--platform",platform,"--output-dir",str(dest)],check=True,capture_output=True)
                skill=dest/"compact"
                self.assertEqual((skill/"agents/openai.yaml").exists(),platform in ("codex","portable"))
                self.assertEqual((skill/"references/invariants.md").exists(),platform!="portable")

    def test_compact_collision_safe(self):
        with tempfile.TemporaryDirectory() as td:
            args=[sys.executable,str(ROOT/"scripts/package_skill.py"),"--platform","antigravity","--output-dir",td,"--layout","plugin"]
            subprocess.run(args+["--all","--exclude","compact","--exclude","ultra","--exclude","ultra-max","--exclude","super-ultra-mega-max"],check=True,capture_output=True)
            subprocess.run(args+["--skill","compact","--rename","handoff-compact","--emit-openai-yaml"],check=True,capture_output=True)
            p=Path(td)/"skills"/"handoff-compact"
            self.assertFalse((p.parent/"compact").exists())
            self.assertEqual(json.loads((p/"PACKAGE_MANIFEST.json").read_text())["source_id"],"compact")
            self.assertIn("$handoff-compact",(p/"agents/openai.yaml").read_text())

    def test_ultra_requires_canonical_compact(self):
        result=subprocess.run([sys.executable,str(ROOT/"scripts/package_skill.py"),"--all","--exclude","compact","--dry-run"],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn("excluded required dependencies",result.stderr)

    def test_exclusion_cannot_break_required_dependency(self):
        result=subprocess.run([sys.executable,str(ROOT/"scripts/package_skill.py"),"--all","--exclude","delegate","--dry-run"],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn("excluded required dependencies",result.stderr)

    def test_optional_codex_yaml_generation(self):
        def mutate(root):
            (root/self.skills["compact"]["codex"]["openai_yaml"]).unlink()
        def metadata(data):
            next(s for s in data["skills"] if s["id"]=="compact")["codex"].pop("openai_yaml")
        self.assertEqual(self.validate_copy(mutate,metadata)["status"],"pass")

    def test_locally_modified_package_preserved(self):
        with tempfile.TemporaryDirectory() as td:
            args=[sys.executable,str(ROOT/"scripts/package_skill.py"),"--skill","compact","--output-dir",td]
            subprocess.run(args,check=True,capture_output=True)
            path=Path(td)/"compact"/"SKILL.md"
            path.write_text("local content")
            result=subprocess.run(args,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0)
            self.assertEqual(path.read_text(),"local content")

    def test_rename_and_dry_run(self):
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td) / "output"
            args = [sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", "threejs-modeling",
                    "--platform", "gemini-task", "--format", "dir", "--rename", "custom-model",
                    "--output-dir", str(dest)]
            subprocess.run(args + ["--dry-run"], cwd=ROOT, check=True, capture_output=True, text=True)
            self.assertFalse(dest.exists())
            subprocess.run(args, cwd=ROOT, check=True, capture_output=True, text=True)
            package = dest / "custom-model"
            manifest = json.loads((package / "PACKAGE_MANIFEST.json").read_text())
            self.assertEqual(manifest["source_id"], "3d")
            self.assertEqual(manifest["id"], "custom-model")
            self.assertIn("\nname: custom-model\n", (package / "SKILL.md").read_text())


    def test_pack_packaging_and_dependencies(self):
        args=[sys.executable,str(ROOT/"scripts/package_skill.py"),"--pack","core","--dry-run"]
        report=subprocess.run(args,check=True,capture_output=True,text=True)
        self.assertEqual({p["id"] for p in json.loads(report.stdout)["packages"]},{"ask","delegate","max","ultra","ultra-max","compact","review","interview","good-morning","plan","update","update-all","fast","minima","infinite","megacook","auto","concise","super-ultra-mega-max","persist","improve","intent","promote","create-skill"})
        bad=subprocess.run(args+["--exclude","delegate"],capture_output=True,text=True)
        self.assertNotEqual(bad.returncode,0)
        self.assertIn("excluded required dependencies",bad.stderr)
        bad=subprocess.run(args+["--rename","custom"],capture_output=True,text=True)
        self.assertNotEqual(bad.returncode,0)

    def test_skill_scripts_bundled_and_hashed(self):
        with tempfile.TemporaryDirectory() as td:
            for skill in self.skills.values():
                if not skill.get("scripts"): continue
                if is_chatgpt_only(skill):
                    for script in skill["scripts"]:
                        self.assertTrue((ROOT / script).is_file())
                    continue  # Live-only scripts are tested directly, never distributed.
                out=Path(td)/skill["id"]
                args=[sys.executable,str(ROOT/"scripts/package_skill.py"),"--skill",skill["id"],"--output-dir",str(out)]
                if skill["status"] == "draft": args.append("--include-drafts")
                subprocess.run(args,check=True,capture_output=True)
                subprocess.run(args+["--format","zip"],check=True,capture_output=True)
                with zipfile.ZipFile(next(out.glob("*.zip"))) as z:
                    manifest=json.loads(z.read(skill["id"]+"/PACKAGE_MANIFEST.json"))
                    for script in skill["scripts"]:
                        relative=Path(script).relative_to(Path(skill["path"]).parent).as_posix()
                        name=skill["id"]+"/"+relative
                        self.assertEqual(z.getinfo(name).external_attr>>16 & 0o777,0o755)
                        packaged = out / name
                        raw = z.read(name)
                        self.assertEqual(manifest["files"][relative],"sha256:"+hashlib.sha256(raw).hexdigest())
                        self.assertEqual(packaged.read_bytes(), raw)
                        self.assertEqual(raw, (ROOT / script).read_bytes())
                        self.assertEqual(packaged.stat().st_mode & 0o777, 0o755)
                        directory_manifest = json.loads((out / skill["id"] / "PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
                        self.assertEqual(directory_manifest["files"][relative], manifest["files"][relative])
                        if packaged.suffix == ".py":
                            interpreter = sys.executable
                        elif packaged.suffix == ".js":
                            interpreter = shutil.which("node")
                            self.assertIsNotNone(interpreter, "Node.js required for registered .js script verification")
                            subprocess.run([interpreter, "--check", str(packaged)], check=True, capture_output=True, timeout=20)
                        else:
                            self.fail(f"Unsupported registered script extension: {packaged.suffix}")
                        result = subprocess.run([interpreter, str(packaged), "--help"],
                                                capture_output=True, text=True, timeout=20)
                        self.assertEqual(result.returncode, 0, f"{name}: {result.stdout}{result.stderr}")
                        self.assertIn("usage", result.stdout.lower(), f"{name}: missing CLI usage")

    def test_v114_animate_and_3d_contracts(self):
        animate = self.skills["animate"]
        three_d = self.skills["3d"]
        self.assertEqual(animate["version"], "1.6.0")
        self.assertEqual(three_d["version"], "2.7.2")
        animate_dir = (ROOT / animate["path"]).parent
        three_d_dir = (ROOT / three_d["path"]).parent

        def assert_tokens(path, tokens):
            source = path.read_text(encoding="utf-8")
            for token in tokens:
                with self.subTest(path=path.relative_to(ROOT).as_posix(), token=token):
                    self.assertIn(token, source)

        assert_tokens(animate_dir / "SKILL.md", (
            "full-bleed shell", "pill-free", "movable sidebar", "--type-scale", "Video Export Studio"))
        assert_tokens(animate_dir / "references/presentation-ui.md", (
            "#floating-title", "#btn-sidebar", "#playback-bar", "#step-caption-popup",
            "#sidebar", "332", "0.85", "1.18", "1.35", "resetSidebarPosition()",
            "stepsHidden=true", "legendVisible=false", "captionsEnabled=true",
            "--type-scale", "pointer capture", "stopPropagation"))
        assert_tokens(animate_dir / "references/rendering-performance.md", (
            "sc = clamp((Math.min(w, h) / 1080) * typeScale, 0.52, 2.8)",
            "preserveDrawingBuffer", "try/finally", "zero pill/background rectangle"))
        assert_tokens(animate_dir / "references/audit-protocol.md", (
            ">=95", "pill-free", "gesture isolation", "type-scale"))
        auditor = three_d_dir / "scripts/zfighting_audit.py"
        self.assertIn(auditor.relative_to(ROOT).as_posix(), three_d["scripts"])
        self.assertTrue(auditor.is_file())
        assert_tokens(three_d_dir / "SKILL.md", ("Z-fighting", "wheel zoom", "cutaway"))
        assert_tokens(three_d_dir / "references/rendering-delivery.md", (
            "orbitZoomVel", "setShellVisibility", "logarithmicDepthBuffer"))
        assert_tokens(three_d_dir / "references/geometry-protocol.md", ("polygonOffset",))
        for coordinator in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertIn("architecture-walkthrough", self.skills[coordinator]["optional_dependencies"])
            self.assertIn("architecture-walkthrough", self.registry["policies"]["contextual_composition"][coordinator])

    def test_v114_registry_description_budgets(self):
        for skill in self.skills.values():
            if skill["status"] != "active":
                continue
            with self.subTest(skill=skill["id"]):
                self.assertLessEqual(len(skill["description"]), 220)
                codex = skill.get("codex", {})
                if "short_description" in codex:
                    self.assertLessEqual(len(codex["short_description"]), 64)

    def test_v140_new_skill_routes_and_packaging(self):
        ids=["process","zip-present","pr-audit","lit-review","manuscript","debug"]
        for key in ids:
            for command in ("@"+key,"/"+key,"$"+key):
                self.assertEqual(deterministic_route(command,self.skills),("execute",[key]))
        for alias,key in (("@zipresent","zip-present"),("/praudit","pr-audit"),("@litreview","lit-review")):
            self.assertEqual(deterministic_route(alias,self.skills),("execute",[key]))
        with tempfile.TemporaryDirectory() as td:
            args=[sys.executable,str(ROOT/"scripts/package_skill.py"),"--platform","codex","--output-dir",td]
            subprocess.run(args+sum((["--skill",key] for key in ids),[]),check=True,capture_output=True)
            for key in ids:
                self.assertTrue((Path(td)/key/"agents/openai.yaml").is_file())


    def test_v190_ultra_max_routes_contracts_and_packaging(self):
        expected = ["delegate", "max", "compact", "ultra-max"]
        for prefix in ("@", "/", "$"):
            self.assertEqual(deterministic_route(prefix + "ultra-max", self.skills), ("execute", expected))
        self.assertEqual(deterministic_route("@ULTRA-MAX @analyze", self.skills), ("execute", expected + ["analyze"]))
        self.assertEqual(deterministic_route("@interview @ultra-max", self.skills), ("clarify_first", ["interview"] + expected))
        self.assertEqual(deterministic_route("install ariz31/skills ultra-max", self.skills), ("install", expected))
        self.assertEqual(deterministic_route("@ultra", self.skills), ("execute", ["delegate", "max", "compact", "ultra"]))
        self.assertEqual(deterministic_route("What is the maximum ultra-wide resolution?", self.skills), ("execute", []))
        active = {k for k, s in self.skills.items() if s["status"] == "active"}
        self.assertEqual(len({k for k in active if not is_chatgpt_only(self.skills[k])}), 54)
        entry = self.skills["ultra-max"]
        self.assertEqual(set(entry["optional_dependencies"]) | set(entry["required_dependencies"]), active - {"ultra-max"} - {k for k in active if is_chatgpt_only(self.skills[k])})
        self.assertIn("ultra-max", self.registry["policies"]["explicit_only"])
        self.assertFalse(entry["codex"]["allow_implicit_invocation"])
        self.assertIn("ultra-max", self.skills["ultra"]["optional_dependencies"])
        body = (ROOT / entry["path"]).read_text(encoding="utf-8")
        contract = (ROOT / entry["references"][0]).read_text(encoding="utf-8")
        self.assertLessEqual(len(body.split()), 750)
        for needle in ("5-8 adaptive workers", "2 reserved independent auditor slots", "Pass 1-5", "10 minutes after the preceding pass completes (interval_minutes=10)", "Pass 3", "staged_external_actions", "NOT SCHEDULED", "explicit approval", "SELF-REVIEW"):
            self.assertIn(needle, body)
        self.assertIn('"interval_minutes": 10', contract)
        self.assertIn("Schedule after the prior pass completes at +interval_minutes", contract)
        self.assertIn("positive integer intervals", body)
        self.assertIn("honor host/user budgets", body)
        ultra_body = (ROOT / self.skills["ultra"]["path"]).read_text(encoding="utf-8")
        self.assertIn("Default delay 10 minutes after Phase 1 completion; honor user override.", ultra_body)
        self.assertLessEqual(len(ultra_body.split()), 750)
        for needle in ("LOCAL_ONLY_UNTIL_FINAL_APPROVAL", "PARTIAL_DEFERRED", "TOTAL_UNRECOVERABLE_BLOCKER", "GOAL_ACHIEVED", "dispatch_ledger", "manifest_sha256", "[ULTRA-MAX PASS k/N]", "remaining_actionable_gaps", "outer_remediation_rounds_used", "immutable completion checkpoint", "cycle_1_gate", "cycle_2_gate", "expected absence"):
            self.assertIn(needle, contract)
        for platform in ("codex", "gemini-task"):
            with tempfile.TemporaryDirectory() as td:
                subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", "ultra-max", "--platform", platform, "--format", "dir", "--output-dir", td], check=True, capture_output=True)
                package = Path(td) / "ultra-max"
                manifest = json.loads((package / "PACKAGE_MANIFEST.json").read_text())
                self.assertEqual(manifest["id"], "ultra-max")
                self.assertTrue((package / "references/campaign-contract.md").is_file())
                self.assertEqual((package / "agents/openai.yaml").is_file(), platform == "codex")
                for path, digest in manifest["files"].items():
                    self.assertEqual(digest, "sha256:" + hashlib.sha256((package / path).read_bytes()).hexdigest())

    def test_good_morning_conciseness_contract_and_packaging(self):
        entry = self.skills["good-morning"]
        self.assertEqual(entry["version"], "1.1.0")
        body = (ROOT / entry["path"]).read_text(encoding="utf-8")
        reference = (ROOT / entry["references"][0]).read_text(encoding="utf-8")
        self.assertLessEqual(len(body.split()), 750)
        self.assertLessEqual(len(entry["description"]), 220)
        for needle in ("## Output Formats", "zero Markdown headings", "0 tool calls",
                       "<= 20 words", "<= 5 words", "<= 60 words", "<= 30 words",
                       "<= 25 words", "details, breakdown, table, scores, audit, or full report",
                       "provisional <15", "NOT SCHEDULED", "explicit authorization",
                       "Good morning.", "next windows", "never change schedules without approval"):
            self.assertIn(needle, body)
        for needle in ("0.50*(FreshPeak(a)/max_FreshPeak)", "0.30*Cov(a)",
                       "0.20*Balance(a)", "Compare unrounded values",
                       "circular distance >= 1 hour AND score gain >= 0.03",
                       "keep the current anchor", "Existing Good Morning Anchor and Good Morning Recalibration schedules are preserved during sync"):
            self.assertIn(needle, reference)
        for platform in ("gemini-task", "antigravity", "codex", "portable"):
            with tempfile.TemporaryDirectory() as td:
                args = [sys.executable, str(ROOT / "scripts/package_skill.py"),
                        "--skill", "good-morning", "--platform", platform, "--format", "dir",
                        "--output-dir", td]
                subprocess.run(args, cwd=ROOT, check=True, capture_output=True, text=True)
                package = Path(td) / "good-morning"
                manifest = json.loads((package / "PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["version"], "1.1.0")
                self.assertIn("## Output Formats", (package / "SKILL.md").read_text(encoding="utf-8"))
                self.assertEqual((package / "references/window-optimization.md").read_text(encoding="utf-8"), reference)
                for relative, digest in manifest["files"].items():
                    self.assertEqual(digest, "sha256:" + hashlib.sha256((package / relative).read_bytes()).hexdigest())
                self.assertEqual((package / "agents/openai.yaml").is_file(), platform in ("codex", "portable"))
                if platform in ("codex", "portable"):
                    self.assertTrue(manifest["allow_implicit_invocation"])

    def test_v1100_fast_routes_contracts_and_packaging(self):
        # 1. Deterministic routing: explicit commands, composition, discovery, install, non-triggers.
        for prefix in ("@", "/", "$"):
            self.assertEqual(
                deterministic_route(prefix + "fast build unit converter", self.skills),
                ("execute", ["fast"]),
            )
        self.assertEqual(
            deterministic_route("@FAST @analyze profile dataset", self.skills),
            ("execute", ["fast", "analyze"]),
        )
        self.assertEqual(
            deterministic_route("@ask @fast compare 6 cloud databases", self.skills),
            ("clarify_first", ["ask", "fast"]),
        )
        self.assertEqual(
            deterministic_route("@interview @fast build multi-file report", self.skills),
            ("clarify_first", ["interview", "fast"]),
        )
        self.assertEqual(
            deterministic_route("install ariz31/skills fast", self.skills),
            ("install", ["fast"]),
        )
        self.assertEqual(
            deterministic_route("Implement a fast merge sort algorithm in Python", self.skills),
            ("execute", []),
        )
        self.assertEqual(
            deterministic_route("Run a fast-forward git merge and explain breakfast speed", self.skills),
            ("execute", []),
        )

        # 2. Registry, pack, policy, and V18 coordinator parity assertions.
        active = {k for k, s in self.skills.items() if s["status"] == "active"}
        self.assertEqual(len({k for k in active if not is_chatgpt_only(self.skills[k])}), 54)
        entry = self.skills["fast"]
        self.assertEqual(entry["version"], "1.1.0")
        self.assertEqual(entry["category"], "orchestration")
        self.assertEqual(entry["subcategory"], "execution")
        self.assertEqual(entry["required_dependencies"], [])
        self.assertEqual(entry["optional_dependencies"], ["delegate", "max"])
        self.assertIn("fast", self.registry["packs"]["core"]["skills"])
        self.assertIn("fast", self.registry["policies"]["explicit_only"])
        self.assertEqual(
            self.registry["policies"]["contextual_composition"].get("fast"),
            ["delegate", "max"],
        )
        self.assertFalse(entry["codex"]["allow_implicit_invocation"])
        self.assertIn("fast", self.skills["ultra"]["optional_dependencies"])
        self.assertIn("fast", self.skills["ultra-max"]["optional_dependencies"])
        self.assertIn("fast", self.registry["policies"]["contextual_composition"]["ultra"])
        self.assertIn("fast", self.registry["policies"]["contextual_composition"]["ultra-max"])

        # 3. Canonical SKILL.md word budget, description cap, and behavioral needles.
        body = (ROOT / entry["path"]).read_text(encoding="utf-8")
        contract = (ROOT / entry["references"][0]).read_text(encoding="utf-8")
        self.assertLessEqual(len(body.split()), 730)
        self.assertLessEqual(len(entry["description"]), 185)
        self.assertIn("description: " + entry["description"], body)
        self.assertEqual(len(entry["codex"]["short_description"]), 55)
        for needle in (
            "Speed-First Bypass Gate",
            "4-10",
            "coupled multi-file",
            "verbatim function signatures and parameter names",
            "array cardinalities",
            "one test-suite pass",
            "1 bounded direct coordinator patch",
            "zero worker retry waves",
            "Double-Emission Tax",
            "programmatically",
            "delegate",
            "max",
            "UNAUDITED / INCOMPLETE",
            "(references/fanout-contract.md)",
        ):
            self.assertIn(needle, body)
        for needle in ("1,000", "150-300", "Double-Emission", "sanity check", "coupled multi-file", "verbatim function signatures", "array cardinality", "one test-suite pass"):
            self.assertIn(needle, contract)

        # Exercise the actual reference snippet, including rejection of cardinality drift.
        snippet = next(part for part in contract.split("```python") if "def validate_slice" in part)
        import textwrap
        scope = {}
        exec(textwrap.dedent(snippet.split("```", 1)[0]), scope)
        validate = scope["validate_slice"]
        good = {"topic": "A", "items": [1, 2]}
        self.assertEqual(validate(good, {"topic", "items"}, {"items": 2}), good)
        for bad in ({**good, "extra": 1}, {"items": [1, 2]}, {"topic": "A", "items": [1, 2, 3]}, {"topic": "A", "items": "12"}):
            with self.assertRaises(ValueError):
                validate(bad, {"topic", "items"}, {"items": 2})

        self.assertEqual(
            deterministic_route("@fast Build a coupled three-file Python CLI with unittest", self.skills),
            ("execute", ["fast"]),
        )
        self.assertEqual(
            deterministic_route("Build a FastAPI service", self.skills),
            ("execute", []),
        )

        # 4. Cross-platform packaging, manifest digests, invariants, and openai.yaml gating.
        for platform in ("codex", "gemini-task", "antigravity", "chatgpt-work", "portable"):
            with tempfile.TemporaryDirectory() as td:
                subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "scripts/package_skill.py"),
                        "--skill", "fast",
                        "--platform", platform,
                        "--format", "dir",
                        "--output-dir", td,
                    ],
                    cwd=ROOT,
                    check=True,
                    capture_output=True,
                    text=True,
                )
                package = Path(td) / "fast"
                manifest = json.loads((package / "PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["id"], "fast")
                self.assertEqual(manifest["version"], entry["version"])
                self.assertEqual(manifest["required_dependencies"], [])
                self.assertTrue((package / "references/fanout-contract.md").is_file())
                self.assertEqual(
                    (package / "agents/openai.yaml").is_file(),
                    platform in ("codex", "portable"),
                )
                self.assertEqual(
                    (package / "references/invariants.md").is_file(),
                    platform in ("gemini-task", "antigravity", "codex"),
                )
                if platform in ("codex", "portable"):
                    self.assertFalse(manifest["allow_implicit_invocation"])
                self.assertNotIn("evaluations/SCENARIOS.md", manifest["files"])
                for rel_path, digest in manifest["files"].items():
                    self.assertEqual(
                        digest,
                        "sha256:" + hashlib.sha256((package / rel_path).read_bytes()).hexdigest(),
                    )

    def test_v1100_fast_negative_validator_regressions(self):
        # V13: Unconditional fallback verbatim in fast's codex adapter must fail.
        def mutate_v13(root):
            skill = self.skills["fast"]
            p = root / skill["adapters"]["codex"]
            with p.open("a", encoding="utf-8") as f:
                f.write("\n" + skill["capabilities"]["fallback"] + "\n")
        res_v13 = self.validate_copy(mutation=mutate_v13)
        self.assertTrue(
            any(e["rule"] == "V13" and e.get("skill_id") == "fast" for e in res_v13["errors"]),
            res_v13,
        )

        # V15: Flipping allow_implicit_invocation to true in fast's openai.yaml must fail.
        def mutate_v15(root):
            p = root / self.skills["fast"]["codex"]["openai_yaml"]
            p.write_text(p.read_text(encoding="utf-8").replace("false", "true"), encoding="utf-8")
        res_v15 = self.validate_copy(mutation=mutate_v15)
        self.assertTrue(
            any(e["rule"] == "V15" and e.get("skill_id") == "fast" for e in res_v15["errors"]),
            res_v15,
        )

        # V18: Removing "fast" from ultra-max optional_dependencies must fail V18.
        def mutate_v18(data):
            next(s for s in data["skills"] if s["id"] == "ultra-max")["optional_dependencies"].remove("fast")
            data["policies"]["contextual_composition"]["ultra-max"].remove("fast")
        res_v18 = self.validate_copy(registry_mutation=mutate_v18)
        self.assertTrue(
            any(e["rule"] == "V18" and e.get("skill_id") == "ultra-max" for e in res_v18["errors"]),
            res_v18,
        )

    def test_v1110_concise_routes_contracts_and_packaging(self):
        for prefix in ("@", "/", "$"):
            self.assertEqual(deterministic_route(prefix + "CoNcIsE enable terse mode", self.skills), ("execute", ["concise"]))
        self.assertEqual(deterministic_route("@concise @plan write a full plan", self.skills), ("execute", ["concise", "plan"]))
        self.assertEqual(deterministic_route("@ask @concise clarify requirements", self.skills), ("clarify_first", ["ask", "concise"]))
        self.assertEqual(deterministic_route("@concise @handout build a handout", self.skills), ("execute", ["concise", "handout"]))
        self.assertEqual(deterministic_route("install ariz31/skills concise", self.skills), ("install", ["concise"]))
        for text in ("What is a concise definition of Young's modulus?", "Write a concise email", "abc@concise.example", "@concise-extra"):
            self.assertEqual(deterministic_route(text, self.skills), ("execute", []))
        entry = self.skills["concise"]
        self.assertEqual(sum(s["status"] == "active" and not is_chatgpt_only(s) for s in self.skills.values()), 54)
        self.assertIn("concise", self.registry["packs"]["core"]["skills"])
        self.assertIn("concise", self.registry["policies"]["explicit_only"])
        self.assertFalse(entry["codex"]["allow_implicit_invocation"])
        self.assertEqual(entry["required_dependencies"], [])
        self.assertEqual(entry["optional_dependencies"], [])
        for coord in ("ultra", "ultra-max"):
            self.assertIn("concise", self.skills[coord]["optional_dependencies"])
            self.assertIn("concise", self.registry["policies"]["contextual_composition"][coord])
        body = (ROOT / entry["path"]).read_text(encoding="utf-8")
        self.assertLessEqual(len(body.split()), 750)
        self.assertLessEqual(len(entry["description"]), 220)
        for needle in ("1-3 crisp sentences", "3-5 tight bullets", "details", "expand", "more",
                       "normal", "verbose", "that turn only", "current conversation",
                       "chat-only formatting modifier", "quality gates", "citations and URLs",
                       "Do not claim durable cross-session storage", "material limitations and blockers"):
            self.assertIn(needle, body)
        for platform in ("codex", "gemini-task", "antigravity", "chatgpt-work", "portable"):
            with tempfile.TemporaryDirectory() as td:
                subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"),
                                "--skill", "concise", "--platform", platform, "--format", "dir",
                                "--output-dir", td], cwd=ROOT, check=True, capture_output=True, text=True)
                package = Path(td) / "concise"
                manifest = json.loads((package / "PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["id"], "concise")
                self.assertEqual(manifest["version"], "1.0.0")
                self.assertEqual(manifest["required_dependencies"], [])
                self.assertEqual((package / "agents/openai.yaml").is_file(), platform in ("codex", "portable"))
                self.assertEqual((package / "references/invariants.md").is_file(), platform in ("gemini-task", "antigravity", "codex"))
                if platform in ("codex", "portable"):
                    self.assertFalse(manifest["allow_implicit_invocation"])
                self.assertNotIn("evaluations/SCENARIOS.md", manifest["files"])
                for relative, digest in manifest["files"].items():
                    self.assertEqual(digest, "sha256:" + hashlib.sha256((package / relative).read_bytes()).hexdigest())

    def test_v1110_concise_negative_validator_regressions(self):
        # The real fallback contains an explicit conditional; create an
        # unconditional synthetic fallback in the copied registry and adapter.
        unconditional = "Apply ultra-terse formatting and remind the user to re-invoke @concise."
        def mutate_v13_registry(data):
            next(s for s in data["skills"] if s["id"] == "concise")["capabilities"]["fallback"] = unconditional
        def mutate_v13(root):
            skill = self.skills["concise"]
            with (root / skill["adapters"]["codex"]).open("a", encoding="utf-8") as f:
                f.write("\n" + unconditional + "\n")
        def mutate_v15(root):
            p = root / self.skills["concise"]["codex"]["openai_yaml"]
            p.write_text(p.read_text(encoding="utf-8").replace("false", "true"), encoding="utf-8")
        def mutate_v18(data):
            next(s for s in data["skills"] if s["id"] == "ultra-max")["optional_dependencies"].remove("concise")
            data["policies"]["contextual_composition"]["ultra-max"].remove("concise")
        def mutate_v19(root):
            p = root / "platforms/gemini-task.md"
            p.write_text("\n".join(l for l in p.read_text(encoding="utf-8").splitlines()
                                    if not l.startswith("| `concise` |")) + "\n", encoding="utf-8")
        for rule, skill, mutation, registry_mutation in (
            ("V13", "concise", mutate_v13, mutate_v13_registry),
            ("V15", "concise", mutate_v15, None),
            ("V18", "ultra-max", None, mutate_v18),
            ("V19", "concise", mutate_v19, None),
        ):
            with self.subTest(rule=rule):
                result = self.validate_copy(mutation=mutation, registry_mutation=registry_mutation)
                self.assertTrue(any(e["rule"] == rule and e.get("skill_id") == skill for e in result["errors"]), result)

    def test_v18_ultra_max_missing_active_skill(self):
        def mutation(data):
            next(s for s in data["skills"] if s["id"] == "ultra-max")["optional_dependencies"].remove("count")
            data["policies"]["contextual_composition"]["ultra-max"].remove("count")
        result = self.validate_copy(registry_mutation=mutation)
        self.assertTrue(any(e["rule"] == "V18" and e.get("skill_id") == "ultra-max" for e in result["errors"]), result)

    def test_v18_ultra_missing_active_skill(self):
        def mutation(data):
            next(s for s in data["skills"] if s["id"] == "ultra")["optional_dependencies"].remove("count")
            data["policies"]["contextual_composition"]["ultra"].remove("count")
        self.assertTrue(any(e["rule"] == "V18" for e in self.validate_copy(registry_mutation=mutation)["errors"]))

    def test_v19_gemini_task_matrix_drift(self):
        def mutation(root):
            p = root / "platforms/gemini-task.md"
            p.write_text("\n".join(l for l in p.read_text().splitlines() if not l.startswith("| " + chr(96) + "count" + chr(96) + " |")) + "\n")
        self.assertTrue(any(e["rule"] == "V19" for e in self.validate_copy(mutation)["errors"]))

    def test_v20_unreferenced_optional_dependency(self):
        def mutation(data):
            next(s for s in data["skills"] if s["id"] == "ask")["optional_dependencies"].append("manuscript")
        self.assertTrue(any(e["rule"] == "V20" for e in self.validate_copy(registry_mutation=mutation)["errors"]))

    def test_v21_orphaned_reference_and_bare_script(self):
        def mutation(root):
            p = root / self.skills["count"]["path"]
            p.write_text(p.read_text().replace("[scripts/render_overlay.py](scripts/render_overlay.py)", "render_overlay.py"))
        self.assertTrue(any(e["rule"] == "V21" for e in self.validate_copy(mutation)["errors"]))

    def test_v13_unconditional_adapter_fallback(self):
        def mutation(root):
            skill = self.skills["process"]
            p = root / skill["adapters"]["codex"]
            with p.open("a", encoding="utf-8") as f: f.write("\n" + skill["capabilities"]["fallback"] + "\n")
        self.assertTrue(any(e["rule"] == "V13" for e in self.validate_copy(mutation)["errors"]))

    def test_v17_pack_coverage(self):
        def mutation(data):
            data["packs"]["teaching"]["skills"].remove("count")
        self.assertTrue(any(e["rule"] == "V17" for e in self.validate_copy(registry_mutation=mutation)["errors"]))

    def test_trigger_suite_coverage_completeness(self):
        cases = json.loads((ROOT / "evaluations/triggers.json").read_text())["cases"]
        for k, skill in self.skills.items():
            if skill["status"] != "active": continue
            with self.subTest(skill=k):
                self.assertTrue(any(c["category"] == "explicit_command" and k in c["expected_skills"] for c in cases))
                self.assertTrue(any(c["category"] == "negative_non_trigger" and k in c["forbidden_skills"] for c in cases))
                for token in skill["triggers"]:
                    if token.startswith(("@", "/")):
                        pattern = r"(?<![\w@/$])" + re.escape(token) + r"(?![A-Za-z0-9_-])"
                        self.assertTrue(any(re.search(pattern, c["prompt"], re.I) for c in cases), token)

    def test_registry_purity_and_unknown_install(self):
        registry = copy.deepcopy(self.registry)
        registry["skills"][0]["scripts"] = None
        original = copy.deepcopy(registry)
        self.assertEqual(validate(ROOT, registry)["status"], "fail")
        self.assertEqual(registry, original)
        with self.assertRaisesRegex(ValueError, "unknown skill or alias"):
            deterministic_route("install ariz31/skills nonexistent-skill", self.skills)


    def test_v180_alignment(self):
        self.assertIn("cad", self.registry["packs"]["ce"]["skills"])
        self.assertIn("mcq", self.registry["packs"]["teaching"]["skills"])
        self.assertIn("cad", self.registry["policies"]["shared_contracts"]["contracts/structural_model.v1.schema.json"])
        for key in ("cad", "mcq"):
            self.assertIn(key, self.skills["ultra"]["optional_dependencies"])
            self.assertTrue((ROOT / self.skills[key]["codex"]["openai_yaml"]).is_file())
            for command in ("@" + key, "/" + key, "$" + key):
                mode, ids = deterministic_route(command, self.skills)
                self.assertEqual(ids, [key])
                self.assertEqual(mode, "execute")
        self.assertEqual(self.skills["ultra"]["version"], "1.2.2")
        for key in ("good-morning", "plan", "interview", "update"):
            self.assertIn(key, self.skills["ultra"]["optional_dependencies"])
            self.assertIn(key, self.registry["packs"]["core"]["skills"])
            self.assertTrue((ROOT / self.skills[key]["codex"]["openai_yaml"]).is_file())
            for command in ("@" + key, "/" + key, "$" + key):
                mode, ids = deterministic_route(command, self.skills)
                self.assertEqual(ids, [key])
                self.assertEqual(mode, "clarify_first" if key == "interview" else "execute")
        for key in ("good-morning", "plan", "update"):
            with tempfile.TemporaryDirectory() as td:
                subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"),
                                "--skill", key, "--platform", "gemini-task",
                                "--format", "dir", "--output-dir", td],
                               check=True, capture_output=True)
                manifests = list(Path(td).rglob("PACKAGE_MANIFEST.json"))
                self.assertEqual(len(manifests), 1)
                self.assertTrue((manifests[0].parent / "SKILL.md").is_file())
        ultra = (ROOT / self.skills["ultra"]["path"]).read_text()
        contract = (ROOT / self.skills["ultra"]["references"][0]).read_text()
        self.assertIn("5-8 adaptive", ultra)
        self.assertIn("2 reserved independent auditor slots", ultra)
        for field in ("ULTRA_RUN_ID", "cycle_1_roster", "FOLLOWUP_ROSTER", "SELF-REVIEW"):
            self.assertIn(field, contract)

    def test_v1120_adaptive_capacity_and_audit_order(self):
        ranges = {"delegate": "3-6", "max": "4-7", "ultra": "5-8", "ultra-max": "5-8"}
        for key, worker_range in ranges.items():
            entry = self.skills[key]
            body = (ROOT / entry["path"]).read_text(encoding="utf-8")
            contract = (ROOT / entry["references"][0]).read_text(encoding="utf-8")
            self.assertLessEqual(len(body.split()), 730, key)
            self.assertIn(worker_range, body)
            for token in ("Reserve auditor capacity before dispatch", "per-turn concurrency", "static pre-audit precedes"):
                self.assertIn(token, body)
            for token in ("Deduct reserved auditor capacity", "cumulative session", "Stage 1:", "Stage 2:", "Missing essential evidence vetoes PASS"):
                self.assertIn(token, contract, (key, token))
            for host in ("gemini-task", "antigravity", "codex"):
                adapter = ROOT / f"skills/orchestration/{key}/adapters/{host}.md"
                adapter_body = adapter.read_text(encoding="utf-8")
                self.assertIn("deduct them from available host capacity", adapter_body)
                self.assertIn("Stage 1 static/contract", adapter_body)
        ultra_max = (ROOT / self.skills["ultra-max"]["path"]).read_text(encoding="utf-8")
        campaign = (ROOT / self.skills["ultra-max"]["references"][0]).read_text(encoding="utf-8")
        for token in ("max_passes >= 5", "at least three full passes", "Pass 4, then Pass 5", "without mid-run prompts"):
            self.assertIn(token, ultra_max)
        for token in ("contiguous history", "k == 3", "max_passes >= 5", "audit_mode == INDEPENDENT", "run Pass 4 then Pass 5"):
            self.assertIn(token, campaign)
        mcq = (ROOT / self.skills["mcq"]["path"]).read_text(encoding="utf-8")
        self.assertLessEqual(len(mcq.split()), 730)

    def test_v1120_mcq_pdf_packaging(self):
        entry = self.skills["mcq"]
        template = ROOT / "skills/education/assessment/mcq/references/pdf-exam-template.html"
        self.assertEqual(entry["version"], "1.2.1")
        self.assertIn("skills/education/assessment/mcq/references/pdf-exam-template.html", entry["references"])
        for platform in ("gemini-task", "chatgpt-work", "antigravity", "codex", "portable"):
            with tempfile.TemporaryDirectory() as td:
                subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", "mcq", "--platform", platform, "--format", "zip", "--output-dir", td], check=True, capture_output=True)
                with zipfile.ZipFile(Path(td) / f"mcq-v{entry['version']}.zip") as archive:
                    matches = [n for n in archive.namelist() if n.endswith("references/pdf-exam-template.html")]
                    self.assertEqual(len(matches), 1)
                    self.assertEqual(archive.read(matches[0]), template.read_bytes())

    def test_chatgpt_namespace_native_install_sync_update_exclusion(self):
        reserved = {k for k, s in self.skills.items() if is_chatgpt_only(s)}
        self.assertTrue({"chatgpt-diff", "chatgpt-persist"} <= reserved)
        for host in (None, "chatgpt-chat", "gemini-chat", "gemini-task", "chatgpt-work", "codex", "antigravity", "unknown"):
            for key in reserved:
                for verb in ("install", "sync", "update"):
                    with self.subTest(host=host, key=key, verb=verb):
                        with self.assertRaises(ValueError):
                            deterministic_route(verb + " ariz31/skills " + key, self.skills, platform=host)
        mode, selected = deterministic_route("install ariz31/skills", self.skills)
        self.assertEqual(mode, "install")
        self.assertFalse(reserved & set(selected))
        for path in ("skills/orchestration/update/SKILL.md", "skills/orchestration/update/references/sync-safety.md", "docs/INSTALLATION.md", "ROUTER.md"):
            body = (ROOT / path).read_text(encoding="utf-8")
            self.assertIn("chatgpt-*", body)
            self.assertIn("live invocation only", body.lower())

    def test_persist_improve_investigate_integration(self):
        for key in ("persist", "improve", "investigate"):
            entry = self.skills[key]
            self.assertFalse(is_chatgpt_only(entry))
            for prefix in ("@", "/", "$"):
                self.assertEqual(deterministic_route(prefix + key, self.skills, platform="chatgpt-chat"), ("execute", [key]))
                self.assertEqual(deterministic_route(prefix + key, self.skills, platform="gemini-task"), ("execute", [key]))
            body = (ROOT / entry["path"]).read_text(encoding="utf-8")
            self.assertLessEqual(len(body.split()), 650)
            self.assertNotIn("\u2013", body)
            self.assertNotIn("\u2014", body)
            self.assertEqual(set(entry["adapters"]), {"gemini-task", "codex", "antigravity"})
            for path in entry["references"]:
                self.assertTrue((ROOT / path).is_file())
            self.assertEqual(entry["codex"]["allow_implicit_invocation"], key == "investigate")
        self.assertEqual(deterministic_route("@persist", self.skills), ("execute", ["persist"]))
        self.assertEqual(deterministic_route("@chatgpt-persist", self.skills), ("execute", ["chatgpt-persist"]))
        self.assertEqual(deterministic_route("Please improve this sentence", self.skills)[1], [])
        self.assertEqual(deterministic_route("Data should persist", self.skills)[1], [])
        self.assertTrue({"persist", "improve"} <= set(self.registry["packs"]["core"]["skills"]))
        self.assertIn("investigate", self.registry["packs"]["dev"]["skills"])
        for coordinator in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertTrue({"persist", "improve", "investigate"} <= set(self.skills[coordinator]["optional_dependencies"]))
        for key, threshold in (("persist", "9.7/10"), ("improve", "9.4/10")):
            body = (ROOT / self.skills[key]["path"]).read_text(encoding="utf-8")
            contract = (ROOT / self.skills[key]["references"][0]).read_text(encoding="utf-8")
            for phrase in (threshold, "SELF-REVIEW", "fresh", "five minutes"):
                self.assertIn(phrase, body)
            self.assertIn("continuation_id", contract)
            self.assertIn("steering_revision", contract)
            self.assertIn("No nested timers", contract)
        body = (ROOT / self.skills["investigate"]["path"]).read_text(encoding="utf-8")
        for lens in ("What happened", "Why it happened", "Issues found", "What can be improved", "What-ifs"):
            self.assertIn(lens, body)

    def test_persist_improve_hardening_contract(self):
        router = (ROOT / "ROUTER.md").read_text(encoding="utf-8")
        self.assertIn("single auditor is non-terminal", router)
        self.assertIn("two failed waves", router)
        for key, threshold in (("persist", "9.7"), ("improve", "9.4")):
            entry = self.skills[key]
            body = (ROOT / entry["path"]).read_text(encoding="utf-8")
            contract = (ROOT / entry["references"][0]).read_text(encoding="utf-8")
            self.assertEqual(entry["version"], "1.1.1" if key == "improve" else "1.1.0")
            self.assertIn("delegate", entry["optional_dependencies"])
            self.assertIn("delegate", self.registry["policies"]["contextual_composition"][key])
            self.assertLessEqual(len(body.split()), 650)
            self.assertLessEqual(len(entry["codex"]["short_description"]), 64)
            self.assertLessEqual(len(entry["description"]), 220)
            self.assertIn(">=" + threshold + "/10", body)
            self.assertIn("min(A, B, C) >= " + threshold, contract)
            for phrase in ("fast local pre-check", "2 + 1", "1 + 1 + 1", "any rejected spawn", "WAITING_FOR_SUBAGENTS", "two failed complete waves", "five minutes", "Delegate", "non-terminal"):
                self.assertIn(phrase, body)
            for phrase in ("max_waves_per_session=2", "wave_count_total", "latest_precheck", "composition_mode", "confirmed_worker_ids", "retired_worker_ids", "continuation_id", "steering_ledger", "No nested timers", "invalidate", "replay", "non-terminal", "previously fixed defects"):
                self.assertIn(phrase.lower(), contract.lower())
            self.assertEqual(set(deterministic_route("@" + key + " @delegate", self.skills)[1]), {key, "delegate"})
            for host, path in entry["adapters"].items():
                adapter = (ROOT / path).read_text(encoding="utf-8")
                for phrase in ("2 + 1", "WAITING_FOR_SUBAGENTS", "NOT SCHEDULED", "Delegate", "SELF-REVIEW"):
                    self.assertIn(phrase, adapter)
                if host == "gemini-task":
                    for phrase in ("conversations:list", "only_return_subagents=true", "schedules:list", "schedules:create_one_off"):
                        self.assertIn(phrase, adapter)
            scenarios = (ROOT / entry["path"]).parent / "evaluations/SCENARIOS.md"
            for phrase in ("Mid-wave rejection", "Inject offline CDN", "Second failed wave", "Existing matching pending continuation", "Delegate workers fix only"):
                self.assertIn(phrase, scenarios.read_text(encoding="utf-8"))
        self.assertEqual(set(deterministic_route("@persist @improve", self.skills)[1]), {"persist", "improve"})

    def test_minimalist_ui_and_bounded_composition(self):
        entry = self.skills["minimalist-ui"]
        self.assertIn("minimalist-ui", self.registry["policies"]["explicit_only"])
        self.assertIn("minimalist-ui", self.registry["packs"]["dev"]["skills"])
        self.assertFalse(entry["codex"]["allow_implicit_invocation"])
        for prefix in ("@", "/", "$"):
            self.assertEqual(deterministic_route(prefix + "minimalist-ui", self.skills), ("execute", ["minimalist-ui"]))
        self.assertEqual(deterministic_route("Make it minimal", self.skills)[1], [])
        body = (ROOT / entry["path"]).read_text(encoding="utf-8")
        self.assertLessEqual(len(body.split()), 740)
        for phrase in ("95/100", "375x812", "768x1024", "1280x720", "1440x900", "--type-scale", "aria-pressed", "getBoundingClientRect()", "prefers-reduced-motion", "STATIC ONLY", "Stage 1"):
            self.assertIn(phrase, body)
        for key in ("persist", "improve"):
            self.assertEqual(set(deterministic_route("@" + key + " @minimalist-ui", self.skills)[1]), {key, "minimalist-ui"})
            skill = self.skills[key]
            contract = (ROOT / skill["references"][0]).read_text(encoding="utf-8")
            for phrase in ("schema_version=2", "max_continuation_hops=3", "no_improvement_waves", "best_artifact_path", "defect_history", "extension_ledger", "external/spec blocker", "Phase 1", "Phase 2", "Ultra-Max", "Super-Ultra-Mega-Max", "Fast", "at most two Delegate workers", "95/100"):
                self.assertIn(phrase, contract)
        for key in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertIn("minimalist-ui", self.skills[key]["optional_dependencies"])

    def test_hardened_adapter_links_and_precheck_vetoes(self):
        for key in ("persist", "improve", "minimalist-ui"):
            entry = self.skills[key]
            for path in entry["adapters"].values():
                adapter = (ROOT / path).read_text(encoding="utf-8")
                self.assertNotIn("](../", adapter)
                self.assertIn("contract linked in SKILL.md", adapter)
            contract = (ROOT / entry["references"][0]).read_text(encoding="utf-8")
            if key in ("persist", "improve"):
                for phrase in ("zero hard vetoes before spawning", "unavailable mandatory check blocks dispatch", "NOT ACCEPTED", "outstanding reservation occupies capacity", "stricter frozen authorized threshold"):
                    self.assertIn(phrase, contract)
            else:
                self.assertIn("fixed four five-point checks", contract)
                self.assertIn("zero chrome intersection", contract.lower())
        result = validate(ROOT, copy.deepcopy(self.registry))
        self.assertLessEqual(result["codex_catalog_chars"], 6400)

    def test_promote_routing_contract_and_package(self):
        entry = self.skills["promote"]
        self.assertEqual(entry["version"], "1.0.0")
        self.assertEqual(entry["subcategory"], "planning")
        self.assertEqual(entry["required_dependencies"], [])
        self.assertEqual(set(entry["optional_dependencies"]), {"plan", "update", "concise"})
        self.assertIn("promote", self.registry["packs"]["core"]["skills"])
        self.assertTrue(entry["codex"]["allow_implicit_invocation"])
        self.assertLessEqual(len(entry["description"]), 220)
        self.assertLessEqual(len(entry["codex"]["short_description"]), 64)
        body = (ROOT / entry["path"]).read_text(encoding="utf-8")
        self.assertLessEqual(len(body.split()), 750)
        self.assertNotIn("\u2013", body)
        self.assertNotIn("\u2014", body)
        for needle in ("read-only planning", "never mutate GitHub", "No commits, pushes, PR creation", "one or two targeted clarifying questions", "all open PRs including drafts with pagination", "rather than propose a duplicate", "[UNVERIFIED - confirm locally]", "ten-section structure", "copyable execution handoff", "separate authorized task", "No co-active builder"):
            self.assertIn(needle, body)
        for prefix in ("@", "/", "$"):
            for host in entry["platforms"]:
                self.assertEqual(deterministic_route(prefix + "promote", self.skills, platform=host), ("execute", ["promote"]))
        self.assertEqual(deterministic_route("What is @promote?", self.skills), ("ordinary_assistance", []))
        for prompt in ("promote my blog post on LinkedIn", "How do I get promoted at work?"):
            self.assertEqual(deterministic_route(prompt, self.skills)[1], [])
        self.assertEqual(set(deterministic_route("@promote @plan @update @concise", self.skills)[1]), {"promote", "plan", "update", "concise"})
        for coordinator in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertIn("promote", self.skills[coordinator]["optional_dependencies"])
        for platform in ("gemini-task", "antigravity", "codex", "chatgpt-work", "portable"):
            with self.subTest(platform=platform), tempfile.TemporaryDirectory() as td:
                subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"),
                                "--skill", "promote", "--platform", platform, "--format", "dir",
                                "--output-dir", td], cwd=ROOT, check=True, capture_output=True, text=True)
                package = Path(td) / "promote"
                manifest = json.loads((package / "PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["id"], "promote")
                self.assertEqual(manifest["version"], "1.0.0")
                self.assertEqual((package / "agents/openai.yaml").is_file(), platform in ("codex", "portable"))
                self.assertNotIn("evaluations/SCENARIOS.md", manifest["files"])
                for relative, digest in manifest["files"].items():
                    self.assertEqual(digest, "sha256:" + hashlib.sha256((package / relative).read_bytes()).hexdigest())

    def test_create_skill_routing_contract_and_package(self):
        entry = self.skills["create-skill"]
        self.assertEqual(entry["version"], "1.0.0")
        self.assertEqual((entry["category"], entry["subcategory"]), ("core", "discovery"))
        self.assertEqual(entry["required_dependencies"], [])
        self.assertEqual(set(entry["optional_dependencies"]), {"ask", "compact", "promote", "update"})
        self.assertIn("create-skill", self.registry["policies"]["explicit_only"])
        self.assertIn("create-skill", self.registry["packs"]["core"]["skills"])
        self.assertFalse(entry["codex"]["allow_implicit_invocation"])
        self.assertLessEqual(len(entry["description"]), 220)
        self.assertLessEqual(len(entry["codex"]["short_description"]), 64)
        body = (ROOT / entry["path"]).read_text(encoding="utf-8")
        self.assertLessEqual(len(body.split()), 750)
        self.assertNotIn("\u2013", body)
        self.assertNotIn("\u2014", body)
        for needle in ("Never read, modify, or overwrite system:*", "already_exists", "explicit update confirmation", "portable fallback", "Never mutate remote repositories", "strip credentials", "verify the exact target"):
            self.assertIn(needle, body)
        for prefix in ("@", "/", "$"):
            for host in entry["platforms"]:
                self.assertEqual(deterministic_route(prefix + "create-skill", self.skills, platform=host), ("execute", ["create-skill"]))
        self.assertEqual(deterministic_route("What is @create-skill?", self.skills), ("ordinary_assistance", []))
        for prompt in ("what skills do I have?", "how do I improve my coding skills?", "promote this skill to ariz31/skills"):
            self.assertNotIn("create-skill", deterministic_route(prompt, self.skills)[1])
        mode, selected = deterministic_route("@create-skill @ask @compact", self.skills)
        self.assertEqual(mode, "clarify_first")
        self.assertEqual(set(selected), {"create-skill", "ask", "compact"})
        for coordinator in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertIn("create-skill", self.skills[coordinator]["optional_dependencies"])
            self.assertIn("create-skill", self.registry["policies"]["contextual_composition"][coordinator])
        for platform in ("gemini-task", "antigravity", "codex", "chatgpt-work", "portable"):
            with self.subTest(platform=platform), tempfile.TemporaryDirectory() as td:
                subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"),
                                "--skill", "create-skill", "--platform", platform, "--format", "dir",
                                "--output-dir", td], cwd=ROOT, check=True, capture_output=True, text=True)
                package = Path(td) / "create-skill"
                manifest = json.loads((package / "PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["id"], "create-skill")
                self.assertEqual(manifest["version"], "1.0.0")
                self.assertTrue((package / "references/quality-checklist.md").is_file())
                self.assertEqual((package / "agents/openai.yaml").is_file(), platform in ("codex", "portable"))
                self.assertNotIn("evaluations/SCENARIOS.md", manifest["files"])
                for relative, digest in manifest["files"].items():
                    self.assertEqual(digest, "sha256:" + hashlib.sha256((package / relative).read_bytes()).hexdigest())

    def test_new_visualization_skills(self):
        for key, version in {"2d": "1.0.1", "how-it-works": "1.0.0"}.items():
            entry = self.skills[key]
            self.assertEqual(entry["version"], version)
            self.assertLessEqual(len((ROOT / entry["path"]).read_text().split()), 740)
            for prefix in ("@", "/", "$"):
                self.assertEqual(deterministic_route(prefix + key, self.skills), ("execute", [key]))
            self.assertIn(key, self.registry["packs"]["teaching"]["skills"])
            for host in ("gemini-task", "codex", "antigravity", "chatgpt-work", "portable"):
                with self.subTest(key=key, host=host), tempfile.TemporaryDirectory() as td:
                    subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"),
                                    "--skill", key, "--platform", host, "--format", "dir",
                                    "--output-dir", td], cwd=ROOT, check=True, capture_output=True, text=True)
                    self.assertTrue((Path(td) / key / "SKILL.md").is_file())
        self.assertIn("2d", self.registry["packs"]["ce"]["skills"])
        for key in ("animate", "audio", "sim", "structural"):
            self.assertIn("2d", self.skills[key]["optional_dependencies"])
        for name in ("presentation-ui", "rendering-performance", "audit-protocol"):
            body = (ROOT / "skills/visualization/animation/animate/references" / (name + ".md")).read_text()
            for token in ("solveLeaderLabels", "phaseFocusEnabled", "portrait"):
                self.assertIn(token.lower(), body.lower())

    def test_infographic_promotion_and_packaging(self):
        entry = self.skills["infographic"]
        required = ["how-it-works", "animate", "audio"]
        self.assertEqual(entry["version"], "1.0.0")
        self.assertEqual(entry["required_dependencies"], required)
        self.assertEqual(set(entry["optional_dependencies"]), {"3d", "2d", "sim", "delegate", "improve"})
        self.assertIn("infographic", self.registry["packs"]["teaching"]["skills"])
        self.assertTrue(entry["codex"]["allow_implicit_invocation"])
        self.assertEqual(set(entry["platforms"]), set(self.skills["animate"]["platforms"]))
        for key in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertIn("infographic", self.skills[key]["optional_dependencies"])
            self.assertIn("infographic", self.registry["policies"]["contextual_composition"][key])
        ordered = required + ["infographic"]
        for prefix in ("@", "/", "$"):
            for alias in ("infographic", "infographics"):
                for host in entry["platforms"]:
                    self.assertEqual(deterministic_route(prefix + alias, self.skills, platform=host), ("execute", ordered))
                self.assertEqual(deterministic_route("What is " + prefix + alias + "?", self.skills), ("ordinary_assistance", []))
        for prompt in ("Create a static chart", "Create a poster infographic", "Create a slide deck", "Summarize this"):
            self.assertNotIn("infographic", deterministic_route(prompt, self.skills)[1])
        self.assertEqual(deterministic_route("install ariz31/skills infographics", self.skills), ("install", ordered))
        self.assertEqual(set(deterministic_route("@infographics @3d @improve", self.skills)[1]),
                         set(ordered + ["3d", "improve"]))
        directory = (ROOT / entry["path"]).parent
        body = (directory / "SKILL.md").read_text()
        blueprint = (directory / "references/craft-blueprint.md").read_text()
        self.assertLessEqual(len(body.split()), 550)
        for needle in ("95/100", "9/10", "9.4/10", "Z-fighting", "blender-video", "No averaging"):
            self.assertIn(needle, body)
        for needle in ("GLB", "9:16", "16:9", "1.00x", "0.10 s", "full sweep", "EEVEE Next", "faster-whisper", "safeInsets"):
            self.assertIn(needle, blueprint)
        for platform in ("gemini-task", "codex", "antigravity", "chatgpt-work", "portable"):
            with self.subTest(platform=platform), tempfile.TemporaryDirectory() as td:
                subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"),
                                "--skill", "infographic", "--platform", platform, "--format", "dir",
                                "--output-dir", td], cwd=ROOT, check=True, capture_output=True, text=True)
                package = Path(td) / "infographic"
                manifest = json.loads((package / "PACKAGE_MANIFEST.json").read_text())
                self.assertEqual(manifest["version"], "1.0.0")
                self.assertTrue((package / "references/craft-blueprint.md").is_file())
                self.assertEqual((package / "agents/openai.yaml").is_file(), platform in ("codex", "portable"))
                self.assertNotIn("evaluations/SCENARIOS.md", manifest["files"])
                for relative, digest in manifest["files"].items():
                    self.assertEqual(digest, "sha256:" + hashlib.sha256((package / relative).read_bytes()).hexdigest())

    def test_audio_intent_routing_and_contracts(self):
        for key in ("audio", "intent"):
            entry = self.skills[key]
            self.assertEqual(entry["version"], "1.1.0" if key == "audio" else "1.0.0")
            self.assertIn(key, self.registry["policies"]["explicit_only"])
            self.assertFalse(entry["codex"]["allow_implicit_invocation"])
            self.assertEqual(entry["required_dependencies"], [])
            self.assertEqual(set(entry["adapters"]), {"gemini-task", "antigravity", "codex"})
            body = (ROOT / entry["path"]).read_text(encoding="utf-8")
            self.assertLessEqual(len(body.split()), 650)
            self.assertNotIn("\u2013", body)
            self.assertNotIn("\u2014", body)
            self.assertFalse(list((ROOT / entry["path"]).parent.rglob("*.mjs")))
            for prefix in ("@", "/", "$"):
                self.assertEqual(deterministic_route(prefix + key, self.skills), ("execute", [key]))
                for host in entry["platforms"]:
                    self.assertEqual(deterministic_route(prefix + key, self.skills, platform=host), ("execute", [key]))
            self.assertEqual(deterministic_route("What is @" + key + "?", self.skills), ("ordinary_assistance", []))
        for prompt in ("Explain audio compression", "What is the intent of this design"):
            self.assertEqual(deterministic_route(prompt, self.skills)[1], [])
        for domain in ("animate", "3d", "sim"):
            self.assertIn("audio", self.skills[domain]["optional_dependencies"])
            self.assertIn("audio", self.registry["policies"]["contextual_composition"][domain])
            self.assertEqual(set(deterministic_route("@" + domain + " @audio", self.skills)[1]), {domain, "audio"})
        self.assertEqual(set(self.skills["audio"]["optional_dependencies"]), {"animate", "3d", "sim", "fast", "delegate", "2d"})
        self.assertEqual(set(self.skills["intent"]["optional_dependencies"]), {"ask", "interview"})
        self.assertIn("intent", self.registry["packs"]["core"]["skills"])
        for pack in ("teaching", "ce"):
            self.assertIn("audio", self.registry["packs"][pack]["skills"])
        for coordinator in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertTrue({"audio", "intent"} <= set(self.skills[coordinator]["optional_dependencies"]))
        self.assertEqual(deterministic_route("@intent @animate", self.skills), ("execute", ["intent", "animate"]))
        for discovery in ("ask", "interview"):
            mode, keys = deterministic_route("@intent @" + discovery, self.skills)
            self.assertEqual(mode, "clarify_first")
            self.assertEqual(set(keys), {"intent", discovery})
        for command in ("@intent sticky", "@intent off"):
            self.assertEqual(deterministic_route(command, self.skills), ("execute", ["intent"]))
        audio = (ROOT / self.skills["audio"]["path"]).read_text(encoding="utf-8")
        reference = (ROOT / self.skills["audio"]["references"][0]).read_text(encoding="utf-8")
        for needle in ("1.00x", "no atempo", "base64", "ducking", "2.5x", "Include Audio", "vp9,opus", "vp8,opus", "wall-clock", "omit the audio track"):
            self.assertIn(needle, audio)
        for needle in ("ffmpeg", "ffprobe", "volumedetect", "createMediaStreamDestination", "captureStream", "MediaRecorder.isTypeSupported", "cold offline", "generation token"):
            self.assertIn(needle, reference)
        intent = (ROOT / self.skills["intent"]["path"]).read_text(encoding="utf-8")
        for needle in ("3-5 concise lines", "Goal:", "Deliverable:", "Assumptions:", "Scope Guard:", "@intent sticky", "@intent off", "no question marks", "End the turn", "latest pending revision", "defer the entire preflight", "not separate external-write"):
            self.assertIn(needle, intent)
        router = (ROOT / "ROUTER.md").read_text(encoding="utf-8")
        self.assertIn("Fast and other builders cannot bypass the explicit pause", router)
        self.assertIn("no duplicate checkpoint", router)

    def test_audio_intent_package_parity(self):
        for platform in ("gemini-task", "antigravity", "codex", "chatgpt-work", "portable"):
            for key in ("audio", "intent"):
                with self.subTest(platform=platform, key=key), tempfile.TemporaryDirectory() as td:
                    subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"),
                                    "--skill", key, "--platform", platform, "--format", "dir",
                                    "--output-dir", td], cwd=ROOT, check=True, capture_output=True, text=True)
                    package = Path(td) / key
                    manifest = json.loads((package / "PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
                    self.assertEqual(manifest["id"], key)
                    self.assertEqual(manifest["version"], "1.1.0" if key == "audio" else "1.0.0")
                    self.assertFalse(list(package.rglob("*.mjs")))
                    self.assertEqual((package / "agents/openai.yaml").is_file(), platform in ("codex", "portable"))
                    if platform in ("codex", "portable"):
                        self.assertFalse(manifest["allow_implicit_invocation"])
                    if key == "audio":
                        self.assertTrue((package / "references/audio-pipeline-and-export.md").is_file())
                    self.assertNotIn("evaluations/SCENARIOS.md", manifest["files"])
                    for relative, digest in manifest["files"].items():
                        self.assertEqual(digest, "sha256:" + hashlib.sha256((package / relative).read_bytes()).hexdigest())

    def test_chatgpt_persist_routing_and_namespace(self):
        key = "chatgpt-persist"
        entry = self.skills[key]
        self.assertTrue(is_chatgpt_only(entry))
        self.assertEqual(entry["platforms"], ["chatgpt-chat", "chatgpt-work"])
        self.assertIn(key, self.registry["policies"]["explicit_only"])
        self.assertNotIn(key, self.registry["policies"]["pack_exempt"])
        self.assertFalse(any(key in p["skills"] for p in self.registry["packs"].values()))
        for token in ("@chatgpt-persist", "/chatgpt-persist", "$chatgpt-persist"):
            for host in ("chatgpt-chat", "chatgpt-work"):
                self.assertEqual(deterministic_route(token, self.skills, platform=host), ("execute", [key]))
            for host in ("gemini-chat", "gemini-task", "codex", "antigravity", "unknown"):
                with self.assertRaises(ValueError):
                    deterministic_route(token, self.skills, platform=host)
        self.assertEqual(deterministic_route("What is @persist?", self.skills), ("ordinary_assistance", []))
        self.assertEqual(deterministic_route("@ask @chatgpt-persist", self.skills), ("clarify_first", ["ask", key]))
        with self.assertRaises(ValueError):
            deterministic_route("install ariz31/skills " + key, self.skills)
        from package_skill import stage_skills
        with tempfile.TemporaryDirectory() as td:
            for host in ("portable", "codex", "gemini-task", "chatgpt-work", "antigravity"):
                with self.assertRaisesRegex(ValueError, "ChatGPT-only"):
                    stage_skills(ROOT, self.registry, [key], platform=host, output_dir=td)

    def test_chatgpt_persist_completion_gate(self):
        helper = ROOT / self.skills["chatgpt-persist"]["scripts"][0]
        def check(items, **kwargs):
            payload = dict(requirements=items, scope_confirmed=True, gates_verified=True, **kwargs)
            p = subprocess.run([sys.executable, str(helper)], input=json.dumps(payload),
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)
        verified = {"id": "R1", "status": "verified", "evidence": ["CI run 123 for exact SHA"]}
        self.assertEqual(check([verified])["verdict"], "YES")
        for row in (dict(verified, evidence=[]), dict(verified, status="pending"),
                    dict(verified, status="blocked"), dict(verified, status="unverified")):
            result = check([row])
            self.assertEqual(result["verdict"], "NO")
            self.assertEqual(result["verified_percent"], 0)
        result = check([verified, {"id": "R2", "status": "pending", "evidence": []}])
        self.assertEqual(result["verified_percent"], 50)
        self.assertEqual(result["remaining"], ["R2"])
        self.assertEqual(check([])["verdict"], "NO")
        for payload in (
            {"requirements": [verified], "scope_confirmed": False, "gates_verified": True},
            {"requirements": [verified], "scope_confirmed": True, "gates_verified": False},
            {"requirements": [verified, verified], "scope_confirmed": True, "gates_verified": True},
        ):
            p = subprocess.run([sys.executable, str(helper)], input=json.dumps(payload),
                               capture_output=True, text=True)
            if len(payload["requirements"]) == 2:
                self.assertNotEqual(p.returncode, 0)
            else:
                self.assertEqual(p.returncode, 0)
                self.assertEqual(json.loads(p.stdout)["verdict"], "NO")

    def test_chatgpt_diff_only_pr_diff_handoff(self):
        key = "chatgpt-diff"
        entry = self.skills[key]
        self.assertEqual(entry["platforms"], ["chatgpt-chat", "chatgpt-work"])
        self.assertNotIn("codex", entry)
        self.assertTrue(is_chatgpt_only(entry))
        self.assertNotIn(key, self.registry["policies"]["pack_exempt"])  # automatic, not per-ID
        self.assertFalse(any(key in p["skills"] for p in self.registry["packs"].values()))
        for token in ("@chatgpt-diff", "@chat-gpt-diff", "/pr-diffs", "$pr-diffs"):
            for host in ("chatgpt-chat", "chatgpt-work"):
                self.assertEqual(deterministic_route(token, self.skills, platform=host), ("execute", [key]))
            for host in ("gemini-chat", "gemini-task", "antigravity", "codex", "unknown"):
                with self.assertRaises(ValueError):
                    deterministic_route(token, self.skills, platform=host)
        with self.assertRaises(ValueError):
            deterministic_route("install ariz31/skills chatgpt-diff", self.skills, platform="chatgpt-chat")
        for host in ("portable", "codex", "gemini-task", "chatgpt-work", "antigravity"):
            result = subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", key, "--platform", host, "--dry-run"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)

    def test_chatgpt_implement_routing_and_namespace(self):
        key = "chatgpt-implement"
        entry = self.skills[key]
        self.assertEqual(entry["platforms"], ["chatgpt-chat", "chatgpt-work"])
        self.assertNotIn("codex", entry)
        self.assertTrue(is_chatgpt_only(entry))
        self.assertNotIn(key, self.registry["policies"]["pack_exempt"])  # automatic, not per-ID
        self.assertFalse(any(key in p["skills"] for p in self.registry["packs"].values()))
        self.assertIn(key, self.registry["policies"]["explicit_only"])
        for token in ("@chatgpt-implement", "/chatgpt-implement", "$chatgpt-implement", "@chat-gpt-implement"):
            for host in ("chatgpt-chat", "chatgpt-work"):
                self.assertEqual(deterministic_route(token, self.skills, platform=host), ("execute", [key]))
            for host in ("gemini-chat", "gemini-task", "antigravity", "codex", "unknown"):
                with self.assertRaises(ValueError):
                    deterministic_route(token, self.skills, platform=host)
        with self.assertRaises(ValueError):
            deterministic_route("install ariz31/skills chatgpt-implement", self.skills, platform="chatgpt-chat")
        for host in ("portable", "codex", "gemini-task", "chatgpt-work", "antigravity"):
            result = subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", key, "--platform", host, "--dry-run"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)

    def test_chatgpt_namespace_future_skill_exemption(self):
        key = "chatgpt-fixture"
        path = "skills/software-engineering/implementation/" + key
        def write_fixture(root):
            directory = root / path
            (directory / "evaluations").mkdir(parents=True)
            (directory / "SKILL.md").write_text(
                "---\nname: chatgpt-fixture\ndescription: ChatGPT-only fixture.\n---\n# Fixture\n\n[Scenarios](evaluations/SCENARIOS.md)\n", encoding="utf-8")
            (directory / "evaluations/SCENARIOS.md").write_text("# Fixture\n", encoding="utf-8")
        def add_fixture(data, platform="chatgpt-work"):
            entry = copy.deepcopy(self.skills["chatgpt-diff"])
            entry.update(id=key, name="ChatGPT Fixture", description="ChatGPT-only fixture.", path=path + "/SKILL.md",
                         triggers=["@" + key], platforms=["chatgpt-chat", platform], references=[], scripts=[])
            data["skills"].append(entry)
        self.assertEqual(self.validate_copy(write_fixture, add_fixture)["status"], "pass")
        bad = self.validate_copy(write_fixture, lambda data: add_fixture(data, "codex"))
        self.assertTrue(any(e["rule"] == "V13" and e.get("skill_id") == key for e in bad["errors"]))
        def leak_pack(data):
            add_fixture(data)
            data["packs"]["dev"]["skills"].append(key)
        self.assertTrue(any(e["rule"] == "V17" for e in self.validate_copy(write_fixture, leak_pack)["errors"]))
        def leak_dependency(data):
            add_fixture(data)
            next(s for s in data["skills"] if s["id"] == "debug")["optional_dependencies"].append(key)
        self.assertTrue(any(e["rule"] == "V9" for e in self.validate_copy(write_fixture, leak_dependency)["errors"]))
        data = copy.deepcopy(self.registry)
        add_fixture(data)
        skills = {s["id"]: s for s in data["skills"]}
        self.assertTrue(is_chatgpt_only(skills[key]))
        self.assertEqual(deterministic_route("@" + key, skills, platform="chatgpt-chat"), ("execute", [key]))
        with self.assertRaises(ValueError):
            deterministic_route("@" + key, skills, platform="gemini-chat")
        with self.assertRaises(ValueError):
            deterministic_route("install ariz31/skills " + key, skills)
        from package_skill import stage_skills
        with tempfile.TemporaryDirectory() as td:
            for host in ("portable", "codex", "gemini-task", "chatgpt-work", "antigravity"):
                with self.assertRaisesRegex(ValueError, "ChatGPT-only"):
                    stage_skills(ROOT, data, [key], platform=host, output_dir=td)

    def test_chatgpt_diff_diff_zip_byte_integrity(self):
        import hashlib
        helper = ROOT / self.skills["chatgpt-diff"]["scripts"][0]
        diff = "diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -1 +1 @@\n-old\n+Unicode: café  "
        record = {"number": 17, "diff": diff, "sha256": hashlib.sha256(diff.encode("utf-8")).hexdigest()}
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "input.json"
            output = Path(td) / "diffs.zip"
            def run(payload, *extra):
                source.write_text(json.dumps(payload), encoding="utf-8")
                return subprocess.run([sys.executable, str(helper), str(source), str(output), *extra],
                                      capture_output=True, text=True)
            self.assertNotEqual(run({"expected_prs": [17, 18], "diffs": [record]}).returncode, 0)
            self.assertFalse(output.exists())
            self.assertNotEqual(run({"expected_prs": [17], "diffs": [dict(record, sha256="bad")]}).returncode, 0)
            self.assertNotEqual(run({"expected_prs": [17], "diffs": [record, record]}).returncode, 0)
            self.assertNotEqual(run({"expected_prs": [17], "diffs": [dict(record, diff="", sha256=hashlib.sha256(b"").hexdigest())]}).returncode, 0)
            result = run({"expected_prs": [17, 18], "diffs": [record]}, "--partial")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["missing"], [18])
            self.assertEqual(json.loads(result.stdout)["status"], "PARTIAL")
            with zipfile.ZipFile(output) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(archive.namelist(), ["PR-17.diff"])
                self.assertEqual(archive.read("PR-17.diff"), diff.encode("utf-8"))
            before = output.read_bytes()
            self.assertNotEqual(run({"expected_prs": [17], "diffs": [record]}).returncode, 0)
            self.assertEqual(output.read_bytes(), before)
            output.unlink()
            result = run({"expected_prs": [17], "diffs": [record]})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "COMPLETE_BYTES_ONLY")

    def test_super_ultra_mega_max_routes_and_contract(self):
        key = "super-ultra-mega-max"
        expected = ["delegate", "max", "compact", "ultra", key]
        for prefix in ("@", "/", "$"):
            self.assertEqual(deterministic_route(prefix + key, self.skills), ("execute", expected))
        self.assertEqual(deterministic_route("install ariz31/skills " + key, self.skills), ("install", expected))
        self.assertEqual(deterministic_route("What is super-ultra-mega-max?", self.skills), ("execute", []))
        entry = self.skills[key]
        active = {k for k, s in self.skills.items() if s["status"] == "active"}
        self.assertEqual(set(entry["required_dependencies"] + entry["optional_dependencies"]), active - {key} - {k for k in active if is_chatgpt_only(self.skills[k])})
        self.assertIn(key, self.registry["packs"]["core"]["skills"])
        self.assertIn(key, self.registry["policies"]["explicit_only"])
        self.assertFalse(entry["codex"]["allow_implicit_invocation"])
        body = (ROOT / entry["path"]).read_text(encoding="utf-8")
        contract = (ROOT / entry["references"][0]).read_text(encoding="utf-8")
        self.assertLessEqual(len(body.split()), 520)
        self.assertLessEqual(len(contract.split()), 1500)
        for token in ("max_passes", "interval_minutes", "SELF-REVIEW", "STOPPED_BY_USER", "PAUSED", "NOT SCHEDULED", "external_write_ledger"):
            self.assertIn(token, body)
        router = (ROOT / "ROUTER.md").read_text(encoding="utf-8")
        self.assertIn("10 minutes after prior completion by default", router)
        self.assertNotIn("90 minutes after prior completion", router)
        self.assertNotIn("30-minute follow-up inside the campaign", router)
        self.assertIn("never run a gate-waived pass as verified", router)
        for token in ('"max_passes": 15', '"extension_increment": 10', '"interval_minutes": 10', "canonical packet digest", "STOPPED_BY_USER", "PAUSED", "PARTIAL_DEFERRED", "TEMP_ALL_BLOCKED", "external_write_ledger", "compare-and-set", "no external writes or scheduler calls", "approve them separately", "committed generation", "READ_ONLY_OR_STAGE", "write intent", "zero regressions", "verified no-op", "marker k to equal"):
            self.assertIn(token, contract)
        for platform in ("gemini-task", "chatgpt-work", "antigravity", "codex", "portable"):
            with tempfile.TemporaryDirectory() as td:
                subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", key, "--platform", platform, "--format", "zip", "--output-dir", td], check=True, capture_output=True)
                with zipfile.ZipFile(Path(td) / (key + "-v" + entry["version"] + ".zip")) as archive:
                    self.assertTrue(any(n.endswith("references/loop-contract.md") for n in archive.namelist()))

    def test_summ_pass_cap_contract(self):
        entry = self.skills["super-ultra-mega-max"]
        body = (ROOT / entry["path"]).read_text(encoding="utf-8")
        contract = (ROOT / entry["references"][0]).read_text(encoding="utf-8")
        self.assertEqual(entry["version"], "1.1.1")
        for token in ("max_passes: 15", "extension_increment: 10", "PAUSED_AT_PASS_CAP", "+10", "No score-based early stop"):
            self.assertIn(token, body)
        for token in ('"max_passes": 15', '"extension_increment": 10', "cap_extension_ledger", "cap_revision", "15 -> 25 -> 35", "No Pass 16", "strictly above the completed count", "extension acceptance + authorized interval", "never reserve or schedule beyond", "no automatic extension", "legacy campaign", "no active or ambiguous claim/reservation", "never as authorization for an extension"):
            self.assertIn(token, contract)
        for platform in ("gemini-task", "antigravity", "codex"):
            adapter = (ROOT / entry["adapters"][platform]).read_text(encoding="utf-8")
            for token in ("max_passes 15", "extension_increment 10", "PAUSED_AT_PASS_CAP", "below the cap"):
                self.assertIn(token, adapter)

    def test_window_steering_contracts(self):
        for key, version in (("ultra", "1.2.2"), ("ultra-max", "1.1.1"), ("super-ultra-mega-max", "1.1.1")):
            with self.subTest(skill=key):
                entry = self.skills[key]
                self.assertEqual(entry["version"], version)
                body = (ROOT / entry["path"]).read_text(encoding="utf-8")
                contract = (ROOT / entry["references"][0]).read_text(encoding="utf-8")
                self.assertLessEqual(len(body.split()), 750)
                self.assertIn("window steering", body)
                for token in ("monotonic steering_revision", "immutable completed checkpoint", "atomically captures", "after claim", "original due time and task ID", "manual handoff", "cancellation/revocation", "invalidate only affected evidence"):
                    self.assertIn(token, contract)
        summ = self.skills["super-ultra-mega-max"]
        summ_contract = (ROOT / summ["references"][0]).read_text(encoding="utf-8")
        for token in ("GOAL_DRIFT", "strictly preempt", "Pre-Pass Steering Sweep", "DEFERRED_OVERFLOW", "USER_PREEMPT", "effective requirements digest", "original external-write purpose", "immutable canonical packet", "after claim", "prior deferral", "PASS k+2", "original due time and task ID", "conditional updates", "historical evidence", "stricter frozen-goal"):
            self.assertIn(token, summ_contract)
        summ_gemini = (ROOT / summ["adapters"]["gemini-task"]).read_text(encoding="utf-8")
        for token in ("schedules:update_one_off", "Pre-Pass Steering Sweep", "outside the immutable canonical packet", "conditional update", "Ephemeral disk"):
            self.assertIn(token, summ_gemini)
        for key in ("ultra", "ultra-max"):
            other = (ROOT / self.skills[key]["references"][0]).read_text(encoding="utf-8")
            self.assertNotIn("GOAL_DRIFT", other)
            self.assertNotIn("DEFERRED_OVERFLOW", other)
        android = self.skills["android"]
        self.assertEqual(android["version"], "1.1.0")
        contract = (ROOT / android["references"][0]).read_text(encoding="utf-8")
        for token in ("Reuse confirmed Intent Check", "rebuild/reverify", "stale APK", "manual handoff"):
            self.assertIn(token, contract)

    def test_android_skill_contract(self):
        key = "android"
        entry = self.skills[key]
        for prefix in ("@", "/", "$"):
            self.assertEqual(deterministic_route(prefix + key + " build an app", self.skills), ("execute", [key]))
        self.assertEqual(deterministic_route("install ariz31/skills android", self.skills), ("install", [key]))
        self.assertEqual(deterministic_route("What is @android?", self.skills), ("ordinary_assistance", []))
        self.assertEqual(deterministic_route("What is the difference between onPause and onStop in Android?", self.skills), ("execute", []))
        self.assertEqual(deterministic_route("@fast @android compile APK", self.skills), ("execute", ["fast", key]))
        self.assertEqual(deterministic_route("@ask @android build app", self.skills), ("clarify_first", ["ask", key]))
        self.assertIn(key, self.registry["packs"]["dev"]["skills"])
        self.assertNotIn(key, self.registry["policies"]["explicit_only"])
        self.assertTrue(entry["codex"]["allow_implicit_invocation"])
        self.assertEqual(entry["required_dependencies"], [])
        active = {k for k, s in self.skills.items() if s["status"] == "active"}
        for coord in ("ultra", "ultra-max", "super-ultra-mega-max"):
            self.assertEqual(set(self.skills[coord]["required_dependencies"] + self.skills[coord]["optional_dependencies"]), active - {coord} - {k for k in active if is_chatgpt_only(self.skills[k])})
            self.assertIn(key, self.registry["policies"]["contextual_composition"][coord])
        body = (ROOT / entry["path"]).read_text(encoding="utf-8")
        reference = (ROOT / entry["references"][0]).read_text(encoding="utf-8")
        self.assertLess(len(body.split()), 750)
        self.assertEqual(entry["version"], "1.1.0")
        self.assertEqual(len(entry["references"]), 2)
        patterns = (ROOT / entry["references"][1]).read_text(encoding="utf-8")
        self.assertIn("references/architecture-and-ui-patterns.md", body)
        for token in ("Okabe-Ito", "hc*", "companion object", ".isFinite()", "FakeContext", "InMemorySharedPreferences", "AudioTrack", "Color.parseColor", "String.format", "pointer IDs"):
            self.assertIn(token, patterns)
        for token in ("testDebugUnitTest assembleDebug", "junit:junit:4.13.2", "isReturnDefaultValues = true", "zero Kotlin compiler warnings", "TEST-*.xml", "ZIP_DEFLATED", "testzip()", "exit 141", "five most recent verified releases"):
            self.assertIn(token, reference)
        for token in ("Intent Check", "95/100", "apksigner", "aapt2", "ZIP_STORED", "SOURCE-ONLY (APK BUILD UNEXECUTED)", "Gradle 9.6.0", "JDK 17", "AGP 9.5.0", "targetSdk/compileSdk 36", "Build Tools 36.0.0"):
            self.assertIn(token, body + reference)
        for token in ("distributionSha256Sum", "gradle-wrapper.jar", "zero unverified essential requirements", "Never write /etc", "source manifest", "read-only permissions"):
            self.assertIn(token, reference)
        for platform in ("gemini-task", "chatgpt-work", "antigravity", "codex", "portable"):
            with tempfile.TemporaryDirectory() as td:
                archives = []
                for label in ("first", "second"):
                    out = Path(td) / label
                    subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", key, "--platform", platform, "--format", "zip", "--output-dir", str(out)], check=True, capture_output=True)
                    archive = out / (key + "-v" + entry["version"] + ".zip")
                    with zipfile.ZipFile(archive) as z:
                        self.assertTrue(any(n.endswith("references/toolchain-and-audit-contract.md") for n in z.namelist()))
                        self.assertTrue(any(n.endswith("references/architecture-and-ui-patterns.md") for n in z.namelist()))
                    archives.append(archive.read_bytes())
                self.assertEqual(archives[0], archives[1])

    def test_distribution_pack_identity_and_determinism(self):
        from build_dist import build, zip_tree
        with tempfile.TemporaryDirectory() as td:
            temp = Path(td)
            archives = []
            for label in ("first", "second"):
                root = temp / label
                build(root, "portable", self.registry["version"], "fixture-revision", "teaching", registry=self.registry)
                manifest = json.loads((root / "BUNDLE_MANIFEST.json").read_text())
                self.assertEqual(manifest["pack"], "teaching")
                self.assertEqual(json.loads((root / ".codex-plugin/plugin.json").read_text())["name"], "ariz31-skills-teaching")
                self.assertTrue((root / "skills/count/SKILL.md").is_file())
                archive = temp / (label + ".zip")
                zip_tree(root, archive)
                archives.append(archive)
            self.assertEqual(archives[0].read_bytes(), archives[1].read_bytes())
            (temp / "first" / "unsafe-link").symlink_to(temp / "second", target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "symlink"):
                zip_tree(temp / "first", temp / "blocked.zip")

    def test_package_root_protected(self):
        for output in (ROOT, ROOT / "tmp-output"):
            result = subprocess.run([sys.executable, str(ROOT / "scripts/package_skill.py"), "--skill", "ask",
                "--dry-run", "--output-dir", str(output)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("unsafe output path", result.stderr)

if __name__ == "__main__":
    unittest.main()
