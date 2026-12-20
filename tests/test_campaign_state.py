"""Adversarial local CLI/state tests; no host scheduling or external actions."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/orchestration/super-ultra-mega-max/scripts/campaign_state.py"
spec = importlib.util.spec_from_file_location("campaign_state", SCRIPT)
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)


class CampaignStateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.w = Path(self.tmp.name)
        self.artifact = self.w / "artifact"
        self.artifact.write_text("candidate")
        self.board = self.w / "board.md"
        self.board.write_text("board")
        self.config = dict(campaign_id="campaign", pinned_commit="a"*40, goal="goal", authorized_workspace=str(self.w),
                           scheduling_authority=True, frozen_budgets={"tools":100},
                           external_write_policy="AUTONOMOUS_IN_SCOPE",
                           authorized_external_targets=[dict(target="repo", operation="merge-pr")])
        self.init()

    def init(self, **extra):
        self.s = cs.initial(dict(self.config, **extra))
        cs.atomic_write(self.w/"state.json", self.s)

    def mutate(self, command, **kwargs):
        result = cs.mutate(self.w, self.s["state_generation"], command, kwargs)
        self.s = result["state"]
        return result["result"]

    def reserve(self, **kwargs):
        self.checkpoint = self.s
        self.packet = dict(schema_version=1, campaign_id=self.s["campaign_id"], pinned_commit=self.s["pinned_commit"],
                           pass_index=self.s["pass_index"], interval_minutes=self.s["interval_minutes"],
                           active_skills=self.s["active_skills"], cap_revision=self.s["cap_revision"],
                           max_passes=self.s["max_passes"], candidate_sha256=self.s["candidate_sha256"],
                           state_sha256=cs.digest(self.s), next_engine=cs.select_engine(self.s, kwargs))
        self.rid = "r" + str(self.s["state_generation"])
        self.mutate("reserve", authorized=True, reservation_id=self.rid, packet=self.packet, **kwargs)

    def confirm(self):
        self.mutate("confirm", reservation_id=self.rid, task_id="task", verified=True)

    def claim(self, **extra):
        p = dict(reservation_id=self.rid, task_id="task", verified=True,
                 packet=self.packet, checkpoint=self.checkpoint, marker_pass=self.s["pass_index"], sweep_complete=True)
        p.update(extra)
        return self.mutate("claim-pass", **p)

    def start(self, **kwargs):
        self.reserve(**kwargs)
        self.confirm()
        self.claim()

    def evidence(self):
        sha = cs.fingerprint(self.artifact)
        audit = dict(score=10, independent=True, candidate_sha256=sha, stage1=True, stage2=True,
                     engine=True, domain=True, no_regressions=True, no_critical_defects=True, no_essential_gaps=True)
        return dict(reservation_id=self.rid, candidate_path=str(self.artifact), candidate_sha256=sha,
                    audit=audit, board_path=str(self.board), board_sha256=cs.fingerprint(self.board))

    def test_strict_schema(self):
        for key, value in (("max_passes",True),("max_passes",0),("max_passes",None),("interval_minutes",1.5),("extension_increment",False)):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                cs.initial(dict(self.config, **{key:value}))
        for key in ("state_generation","pass_index","goal_revision","cap_revision","steering_revision","consecutive_stall_count"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                cs.validate(dict(self.s, **{key:True}))
        with self.assertRaises(ValueError):
            cs.validate(dict(self.s, pass_index=3))

    def test_cli_help_mode_and_readonly(self):
        self.assertEqual(SCRIPT.stat().st_mode & 0o555, 0o555)
        result = subprocess.run([sys.executable,str(SCRIPT),"--help"],capture_output=True,text=True)
        self.assertEqual(result.returncode,0)
        self.assertIn("usage",result.stdout)
        self.assertEqual(len(result.stdout.split("{")[1].split("}")[0].split(",")),14)
        result = subprocess.run([sys.executable,str(SCRIPT),"--workspace",str(self.w),"validate"],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_cas_and_lock_fail_closed(self):
        self.reserve()
        before = (self.w/"state.json").read_bytes()
        with self.assertRaises(ValueError):
            cs.mutate(self.w,0,"stop",{"authorized":True})
        with cs.lock(self.w), self.assertRaises(ValueError):
            self.mutate("stop",authorized=True)
        self.assertEqual((self.w/"state.json").read_bytes(),before)

    def test_claim_binding_replay_and_reconcile(self):
        self.reserve()
        self.confirm()
        with self.assertRaises(ValueError):
            self.claim(packet=dict(self.packet, pass_index=99))
        with self.assertRaises(ValueError):
            self.claim(marker_pass=True)
        self.claim()
        with self.assertRaises(ValueError):
            self.claim()
        original_rid=self.rid
        with self.assertRaises(ValueError):
            self.reserve()
        self.mutate("reconcile",reservation_id=original_rid,verified=True,outcome="CANCELLED",no_inflight_operations=True)
        self.start()

    def test_visual_megacook_adaptation_preserves_explicit_locks_and_prerequisites(self):
        plan = dict(major_pivot=True, multi_subsystem_visual=True,
                    megacook_authorized=True, megacook_ready=True)
        self.assertEqual(cs.select_engine(self.s, plan), "ultra")
        pinned = dict(self.s, active_skills=[*self.s["active_skills"], "megacook"])
        self.assertEqual(cs.select_engine(pinned, plan), "megacook")
        for blocked in plan:
            fallback = cs.select_engine(pinned, {**plan, blocked: False})
            self.assertNotEqual(fallback, "megacook", blocked)
        self.assertEqual(cs.select_engine(dict(pinned, engine_policy="max"), plan), "max")

    def test_engine_adaptive_and_locked(self):
        self.assertEqual(cs.select_engine(self.s,{"heavy":True}),"ultra")
        self.assertEqual(cs.select_engine(self.s,{}),"max")
        self.assertEqual(cs.select_engine(dict(self.s,consecutive_stall_count=2),{}),"ultra")
        self.assertEqual(cs.select_engine(dict(self.s,engine_policy="delegate"),{"heavy":True}),"delegate")
        self.start()
        self.mutate("complete-pass",**self.evidence(),goal_achieved=True,directives_verified=True)
        self.assertEqual(cs.select_engine(self.s,{"focused":True}),"delegate")

    def test_milestone_requires_independence_and_exact_digest(self):
        self.start()
        p=self.evidence()
        p["audit"]["independent"]=False
        self.mutate("complete-pass",**p,goal_achieved=True,directives_verified=True)
        self.assertEqual(self.s["milestones"],[])
        self.start()
        self.mutate("complete-pass",**self.evidence(),goal_achieved=True,directives_verified=True)
        self.assertEqual(len(self.s["milestones"]),1)
        self.assertEqual(self.s["status"],"RUNNING")

    def test_scope_write_digest_and_replay(self):
        self.start()
        p=dict(self.evidence(),operation="merge-pr",target="repo",write_id="w",gates_passed=True,
               revision_verified=True,expected_revision="rev",authority_verified=True)
        for change in ({"operation":"delete"},{"target":"other"},{"candidate_sha256":"0"*64},{"gates_passed":False}):
            with self.subTest(change=change),self.assertRaises(ValueError):
                self.mutate("authorize-write",**dict(p,**change))
        self.mutate("authorize-write",**p)
        with self.assertRaises(ValueError):
            self.mutate("authorize-write",**p)
        with self.assertRaises(ValueError):
            self.mutate("complete-pass",**self.evidence())
        self.mutate("complete-pass",**self.evidence(),write_outcomes={"w":{"verified":True,"status":"SUCCEEDED"}})
        self.assertEqual(self.s["external_write_ledger"][0]["status"],"SUCCEEDED")

    def test_ultra_max_defers_and_no_drift(self):
        self.init(ultra_max_composed=True)
        self.mutate("steer",authenticated=True,campaign_id="campaign",intent_type="GOAL_DRIFT",
                    event_id="one",direction="new goal",in_scope=True)
        self.assertEqual(self.s["steering_ledger"][0]["disposition"],"DEFERRED")
        self.start()
        with self.assertRaises(ValueError):
            self.mutate("authorize-write",**self.evidence(),operation="merge-pr",target="repo",write_id="w",
                        gates_passed=True,revision_verified=True,expected_revision="rev",authority_verified=True)

    def test_cap_extension_and_budget_preservation(self):
        self.init(max_passes=1)
        self.start()
        self.mutate("complete-pass",**self.evidence(),consumed_budgets={"tools":5})
        self.assertEqual(self.s["status"],"PAUSED_AT_PASS_CAP")
        with self.assertRaises(ValueError):
            self.reserve()
        self.mutate("extend-cap",event_id="continue",authorized=True,prerequisites_verified=True,actionable_work=True)
        self.assertEqual(self.s["max_passes"],11)
        self.assertEqual(self.s["consumed_budgets"],{"tools":5})
        self.assertEqual(self.s["pass_index"],2)
        self.assertEqual(self.s["cap_revision"],1)

    def test_steering_redaction_handoff_and_capture(self):
        self.reserve()
        self.confirm()
        self.mutate("steer",authenticated=True,campaign_id="campaign",intent_type="GOAL_DRIFT",event_id="one",
                    direction="token=ghp_abcdef0123456789",in_scope=True,effective_goal="updated",effective_requirements=["r"])
        self.claim()
        self.assertEqual(self.s["goal_revision"],1)
        self.assertEqual(self.s["effective_goal"],"updated")
        self.assertNotIn("ghp_",(self.w/"state.json").read_text())
        result=subprocess.run([sys.executable,str(SCRIPT),"--workspace",str(self.w),"handoff"],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(result.stdout)["schedule_status"],"NOT SCHEDULED")
        self.assertNotIn("ghp_",result.stdout)

    def test_terminal_stop_lockout(self):
        self.start()
        self.mutate("stop",authorized=True)
        self.assertEqual(self.s["status"],"STOPPED_BY_USER")
        for cmd in ("reserve","claim-pass","authorize-write","extend-cap","steer","complete-pass"):
            with self.subTest(cmd=cmd), self.assertRaises(ValueError):
                self.mutate(cmd)
        self.mutate("reconcile",reservation_id=self.rid,verified=True,outcome="CANCELLED",no_inflight_operations=True)
        self.assertEqual(self.s["status"],"STOPPED_BY_USER")


if __name__=="__main__":
    unittest.main()
