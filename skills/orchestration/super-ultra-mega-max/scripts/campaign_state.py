#!/usr/bin/env python3
"""Local campaign ledger; never schedules, dispatches or performs external writes.

Only a trusted host may attest user authorization, task identity and audit evidence.
Every mutation uses an exclusive workspace lock and an expected state generation.
"""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

ENGINES = {"delegate", "max", "ultra"}
STATUSES = {"RUNNING", "PAUSED", "PAUSED_AT_PASS_CAP", "STOPPED_BY_USER"}
DESTRUCTIVE_OPERATIONS = {
    "delete", "destroy", "drop", "force-push", "force_push", "protected-force-push",
    "billing", "payment", "send-message", "send-email", "contact", "revoke",
}
# Explicit non-destructive operation vocabulary; unfamiliar operations fail closed.
SAFE_OPERATIONS = {"create-pr", "update-pr", "merge-pr", "push", "create-file",
                   "update-file", "create-branch", "update-record", "publish"}
SECRET = re.compile(
    r"-----BEGIN [^-\n]*PRIVATE KEY-----[\s\S]*?-----END [^-\n]*PRIVATE KEY-----"
    r"|(?:gh[pousr]_|github_pat_|sk-|AIza|AKIA)[A-Za-z0-9_\-]{8,}"
    r"|Bearer\s+[^\s,;]+"
    r"|\b(?:api[_-]?key|key|token|secret|password)\s*[:=]\s*(?:\"[^\"]*\"|'[^']*'|[^\s,;]+)",
    re.I,
)
HEX = re.compile(r"[0-9a-f]{64}\Z")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integer(value, name, minimum=0):
    require(type(value) is int and value >= minimum, f"invalid {name}")
    return value


def redact(value):
    if isinstance(value, str):
        return SECRET.sub("[REDACTED]", value)
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, dict):
        result = {}
        for key, val in value.items():
            clean = redact(key)
            require(clean not in result, "redacted key collision")
            result[clean] = ("[REDACTED]" if re.fullmatch(
                r"(?:api[_-]?key|password|secret|access[_-]?token|refresh[_-]?token|authorization)", key, re.I
            ) else redact(val))
        return result
    return value


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def fingerprint(path):
    path = Path(path)
    require(not path.is_symlink() and (path.is_file() or path.is_dir()), "missing or unsafe candidate")
    if path.is_file():
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()
    entries = []
    for child in sorted(path.rglob("*")):
        require(not child.is_symlink(), "candidate contains symlink")
        if child.is_file():
            entries.append([child.relative_to(path).as_posix(), fingerprint(child)])
        else:
            require(child.is_dir(), "candidate contains special file")
    return digest(entries)


def validate(s):
    require(isinstance(s, dict) and type(s.get("schema_version")) is int and s["schema_version"] == 1,
            "schema version must be integer 1")
    for key in ("campaign_id", "pinned_commit", "goal", "authorized_workspace"):
        require(isinstance(s.get(key), str) and bool(s[key].strip()), f"missing {key}")
    require(re.fullmatch(r"[0-9a-f]{40,64}", s["pinned_commit"]) is not None, "invalid pin")
    for key in ("pass_index", "extension_increment", "interval_minutes"):
        integer(s.get(key), key, 1)
    for key in ("state_generation", "cap_revision", "goal_revision", "steering_revision",
                "applied_steering_revision", "consecutive_stall_count"):
        integer(s.get(key), key)
    require(s["applied_steering_revision"] <= s["steering_revision"], "invalid steering revision")
    require("max_passes" in s, "missing cap")
    cap = s["max_passes"]
    if cap is not None:
        integer(cap, "max_passes", 1)
        require(s["pass_index"] <= cap + 1, "pass exceeds cap")
        require(s["status"] != "RUNNING" or s["pass_index"] <= cap, "running beyond cap")
    else:
        require(s.get("unbounded_authorized") is True, "unbounded cap needs explicit authority")
    require(s.get("status") in STATUSES, "invalid status")
    require(s.get("engine_policy") in {"ADAPTIVE", *ENGINES}, "invalid engine policy")
    require(s.get("external_write_policy") in {"READ_ONLY_OR_STAGE", "AUTONOMOUS_IN_SCOPE"}, "invalid write policy")
    require(all(type(s.get(k)) is bool for k in ("ultra_max_composed", "scheduling_authority", "unbounded_authorized")), "invalid authorization flag")
    require(not s["ultra_max_composed"] or s["external_write_policy"] == "READ_ONLY_OR_STAGE", "Ultra-Max is stage only")
    for key in ("frozen_budgets", "consumed_budgets"):
        require(isinstance(s.get(key), dict), f"invalid {key}")
        for val in s[key].values():
            integer(val, key)
    for key, value in s["consumed_budgets"].items():
        require(key in s["frozen_budgets"] and value <= s["frozen_budgets"][key], "budget exceeded")
    for key in ("pass_history", "dispatch_ledger", "milestones", "steering_ledger",
                "cap_extension_ledger", "external_write_ledger", "deferred_external_writes",
                "authorized_external_targets", "frozen_requirements", "effective_requirements",
                "active_skills", "improvement_backlog", "protected_invariants", "logged_blockers"):
        require(isinstance(s.get(key), list), f"invalid {key}")
    require(all(isinstance(x, dict) and set(x) == {"target", "operation"}
                and all(isinstance(v, str) and v for v in x.values()) for x in s["authorized_external_targets"]), "invalid external targets")
    require(bool(s["active_skills"]) and all(isinstance(k, str) for k in s["active_skills"])
            and len(set(s["active_skills"])) == len(s["active_skills"]), "invalid active skills")
    require([integer(p.get("pass"), "history pass", 1) for p in s["pass_history"]]
            == list(range(1, s["pass_index"])), "noncontiguous pass history")
    active = []
    seen = set()
    for d in s["dispatch_ledger"]:
        require(d["status"] in {"RESERVED", "CONFIRMED", "CLAIMED", "COMPLETED", "CANCELLED"}, "invalid dispatch")
        require(isinstance(d["reservation_id"], str) and d["reservation_id"] not in seen, "duplicate reservation")
        seen.add(d["reservation_id"])
        integer(d["pass"], "dispatch pass", 1)
        if d["status"] in {"RESERVED", "CONFIRMED", "CLAIMED"}:
            active.append(d)
            require(d["pass"] == s["pass_index"], "stale active dispatch")
    require(len(active) <= 1, "multiple active dispatches")
    for key, id_field in (("external_write_ledger", "write_id"), ("steering_ledger", "event_id"),
                          ("cap_extension_ledger", "event_id")):
        ids = [r[id_field] for r in s[key]]
        require(all(isinstance(i, str) and i for i in ids) and len(set(ids)) == len(ids), f"duplicate {key}")
    if s.get("candidate_sha256") is not None:
        require(isinstance(s["candidate_sha256"], str) and HEX.fullmatch(s["candidate_sha256"]), "invalid candidate digest")
    return s


def initial(config):
    s = dict(schema_version=1, pass_index=1, max_passes=15, extension_increment=10,
             interval_minutes=10, state_generation=0, cap_revision=0, goal_revision=0,
             steering_revision=0, applied_steering_revision=0, consecutive_stall_count=0,
             status="RUNNING", engine_policy="ADAPTIVE", external_write_policy="READ_ONLY_OR_STAGE",
             ultra_max_composed=False, scheduling_authority=False, unbounded_authorized=False,
             frozen_budgets={}, consumed_budgets={}, candidate_sha256=None, candidate_path=None,
             effective_goal=None, active_skills=["delegate", "max", "compact", "ultra", "super-ultra-mega-max"])
    for k in ("pass_history", "dispatch_ledger", "milestones", "steering_ledger", "cap_extension_ledger",
              "external_write_ledger", "deferred_external_writes", "authorized_external_targets",
              "frozen_requirements", "effective_requirements", "improvement_backlog",
              "protected_invariants", "logged_blockers"):
        s[k] = []
    configurable = {"campaign_id", "pinned_commit", "goal", "authorized_workspace", "max_passes",
                    "extension_increment", "interval_minutes", "engine_policy", "external_write_policy",
                    "ultra_max_composed", "scheduling_authority", "unbounded_authorized",
                    "frozen_budgets", "authorized_external_targets", "frozen_requirements",
                    "protected_invariants", "active_skills"}
    require(set(config) <= configurable, "unexpected initial fields")
    s.update(config)
    s["effective_goal"] = s["goal"]
    s["effective_requirements"] = s["frozen_requirements"][:]
    if s["ultra_max_composed"] or "ultra-max" in s["active_skills"]:
        s["ultra_max_composed"] = True
        s["external_write_policy"] = "READ_ONLY_OR_STAGE"
    return validate(redact(s))


def atomic_write(path, value):
    path = Path(path)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=".campaign-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(canonical(value) + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


@contextlib.contextmanager
def lock(workspace):
    # O_EXCL protects CAS even across processes. A crash before unlock fails closed;
    # a trusted operator must establish no writer remains before clearing the lock.
    p = Path(workspace) / ".campaign.lock"
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ValueError("campaign locked; reconcile active/crashed writer before retry") from exc
    try:
        os.write(fd, str(os.getpid()).encode())
        yield
    finally:
        os.close(fd)
        p.unlink()


def load(workspace):
    return validate(json.loads((Path(workspace) / "state.json").read_text()))


def mutate(workspace, generation, command, payload):
    with lock(workspace):
        s = load(workspace)
        require(integer(generation, "expected generation") == s["state_generation"], "generation conflict")
        result = transition(s, command, redact(payload))
        s["state_generation"] += 1
        s = validate(redact(s))
        atomic_write(Path(workspace) / "state.json", s)
        return {"state": s, "result": redact(result)}


def active_dispatch(s):
    return next((d for d in s["dispatch_ledger"] if d["status"] in {"RESERVED", "CONFIRMED", "CLAIMED"}), None)


def select_engine(s, p):
    if s["engine_policy"] != "ADAPTIVE":
        return s["engine_policy"]
    if ("megacook" in s["active_skills"]
            and all(p.get(key) is True for key in ("major_pivot", "multi_subsystem_visual",
                                                   "megacook_authorized", "megacook_ready"))):
        return "megacook"
    if (s["pass_index"] == 1 and p.get("heavy") is True) or p.get("major_pivot") is True or s["consecutive_stall_count"] >= 2:
        return "ultra"
    if p.get("focused") is True and s["pass_history"] and s["pass_history"][-1].get("clean") is True:
        return "delegate"
    return "max"


def current_candidate(s, p):
    raw = Path(p["candidate_path"])
    require(not raw.is_symlink(), "candidate symlink")
    path = raw.resolve(strict=True)
    require(path.is_relative_to(Path(s["authorized_workspace"]).resolve(strict=True)), "candidate outside workspace")
    actual = fingerprint(path)
    require(actual == p.get("candidate_sha256"), "candidate digest mismatch")
    return str(path), actual


def gates(p, engine, sha):
    audit = p.get("audit", {})
    score = audit.get("score")
    return (type(score) in (int, float) and (9 if engine == "delegate" else 10) <= score <= 10
            and audit.get("candidate_sha256") == sha and audit.get("independent") is True
            and all(audit.get(k) is True for k in ("stage1", "stage2", "engine", "domain", "no_regressions",
                                                    "no_critical_defects", "no_essential_gaps")))


def reconcile_writes(s, outcomes):
    for record in s["external_write_ledger"]:
        if record["status"] == "INTENT":
            outcome = outcomes.get(record["write_id"], {})
            require(outcome.get("verified") is True and outcome.get("status") in {"SUCCEEDED", "FAILED", "CANCELLED"}, "unreconciled write")
            record.update(status=outcome["status"], result_revision_or_url=outcome.get("result_revision_or_url"))


def budgets_available(s):
    return all(s["consumed_budgets"].get(k, 0) < v for k, v in s["frozen_budgets"].items())


def transition(s, cmd, p):
    d = active_dispatch(s)
    if cmd == "stop":
        require(p.get("authorized") is True, "stop requires authenticated user")
        require(s["status"] != "STOPPED_BY_USER", "already stopped")
        s["status"] = "STOPPED_BY_USER"
        return {"pending_reconciliation": d}
    if cmd == "reconcile":
        if p.get("outcome") == "RESUME":
            require(s["status"] == "PAUSED" and d is None and p.get("verified") is True
                    and p.get("authorized") is True and p.get("actionable_work") is True
                    and budgets_available(s), "resume requires verified authority and prerequisites")
            s["status"] = "RUNNING"
            return {"status": "RUNNING"}
        require(d is not None and p.get("reservation_id") == d["reservation_id"], "no matching active reservation")
        require(p.get("verified") is True and p.get("outcome") in {"CANCELLED", "CONFIRMED"}, "verified host outcome required")
        if p["outcome"] == "CONFIRMED":
            require(s["status"] == "RUNNING" and d["status"] == "RESERVED" and p.get("task_id"), "cannot confirm")
            d.update(status="CONFIRMED", task_id=p["task_id"])
        else:
            require(p.get("no_inflight_operations") is True, "reconcile in-flight operations first")
            reconcile_writes(s, p.get("write_outcomes", {}))
            d["status"] = "CANCELLED"
        return d
    require(s["status"] != "STOPPED_BY_USER", "terminal stop")
    if cmd == "extend-cap":
        require(s["status"] == "PAUSED_AT_PASS_CAP" and d is None and p.get("authorized") is True
                and p.get("prerequisites_verified") is True and p.get("actionable_work") is True and budgets_available(s),
                "cap extension requires verified authorization and prerequisites")
        event = p["event_id"]
        require(event and not any(x["event_id"] == event for x in s["cap_extension_ledger"]), "duplicate extension")
        old = s["max_passes"]
        new = p.get("max_passes", old + s["extension_increment"])
        if new is None:
            require(p.get("unbounded_authorized") is True, "unbounded must be authorized")
            s["unbounded_authorized"] = True
        else:
            integer(new, "new cap", s["pass_index"])
        if s["candidate_sha256"]:
            require(fingerprint(s["candidate_path"]) == s["candidate_sha256"], "candidate drift")
        s["max_passes"] = new
        for k in ("interval_minutes", "extension_increment"):
            if k in p:
                s[k] = integer(p[k], k, 1)
        s["cap_revision"] += 1
        s["cap_extension_ledger"].append(dict(event_id=event, old_cap=old, new_cap=new,
                                              cap_revision=s["cap_revision"], interval_minutes=s["interval_minutes"]))
        s["status"] = "RUNNING"
        return {"max_passes": new}
    if cmd == "steer":
        require(p.get("authenticated") is True and p.get("campaign_id") == s["campaign_id"], "untrusted steering")
        require(isinstance(p.get("event_id"), str) and p["event_id"], "missing event")
        require(not any(x["event_id"] == p["event_id"] for x in s["steering_ledger"]), "duplicate steering")
        kind = p.get("intent_type")
        require(kind in {"FEATURE_IDEA", "BUG_REPORT", "GOAL_DRIFT", "PRIORITY_OVERRIDE"}, "invalid intent")
        accepted = p.get("in_scope") is True and not (kind == "GOAL_DRIFT" and s["ultra_max_composed"])
        s["steering_revision"] += 1
        event = dict(event_id=p["event_id"], revision=s["steering_revision"], direction=p["direction"],
                     intent_type=kind, disposition="ACCEPTED" if accepted else "DEFERRED",
                     target_pass=s["pass_index"] + int(d is not None and d["status"] == "CLAIMED"),
                     priority="USER_PREEMPT", requirement_ids=p.get("requirement_ids", []))
        if accepted and kind == "GOAL_DRIFT":
            require(isinstance(p.get("effective_goal"), str) and isinstance(p.get("effective_requirements"), list), "missing revised goal")
            event.update(effective_goal=p["effective_goal"], effective_requirements=p["effective_requirements"])
        s["steering_ledger"].append(event)
        return event
    require(s["status"] == "RUNNING", "campaign not running")
    if cmd in {"reserve", "claim-pass", "authorize-write"}:
        require(budgets_available(s), "budget exhausted")
    if cmd == "reserve":
        require(d is None and (s["max_passes"] is None or s["pass_index"] <= s["max_passes"]), "active dispatch or cap")
        require(p.get("authorized") is True, "reservation needs authority")
        mode = p.get("mode", "SCHEDULED")
        require(mode in {"SCHEDULED", "LOCAL"}, "invalid reservation mode")
        require(mode == "LOCAL" or s["scheduling_authority"] is True, "no scheduling authority")
        packet = p["packet"]
        require(type(packet.get("schema_version")) is int and packet["schema_version"] == 1
                and packet["campaign_id"] == s["campaign_id"] and packet["pinned_commit"] == s["pinned_commit"]
                and integer(packet["pass_index"], "packet pass", 1) == s["pass_index"]
                and packet["interval_minutes"] == s["interval_minutes"] and packet["active_skills"] == s["active_skills"]
                and packet.get("cap_revision") == s["cap_revision"] and packet.get("max_passes") == s["max_passes"]
                and packet.get("candidate_sha256") == s["candidate_sha256"], "packet mismatch")
        engine = select_engine(s, p)
        require(packet.get("next_engine") == engine, "engine mismatch")
        checkpoint = digest(s)
        require(packet.get("state_sha256") == checkpoint, "checkpoint mismatch")
        rid = p["reservation_id"]
        require(isinstance(rid, str) and rid and not any(x["reservation_id"] == rid for x in s["dispatch_ledger"]), "duplicate reservation")
        d = dict(reservation_id=rid, pass_=s["pass_index"], status="RESERVED", engine=engine,
                 mode=mode, packet_sha256=digest(packet), checkpoint_sha256=checkpoint, checkpoint_generation=s["state_generation"])
        d["pass"] = d.pop("pass_")
        s["dispatch_ledger"].append(d)
        return d
    require(d is not None and p.get("reservation_id") == d["reservation_id"], "no matching reservation")
    if cmd == "confirm":
        require(d["status"] == "RESERVED" and p.get("verified") is True and isinstance(p.get("task_id"), str) and p["task_id"], "invalid confirmation")
        d.update(status="CONFIRMED", task_id=p["task_id"])
        return d
    if cmd == "claim-pass":
        require(d["status"] == "CONFIRMED" and p.get("verified") is True and p.get("task_id") == d["task_id"],
                "unconfirmed/replayed/reconciliation required")
        require(digest(p["packet"]) == d["packet_sha256"] and digest(p["checkpoint"]) == d["checkpoint_sha256"], "binding mismatch")
        require(integer(p.get("marker_pass"), "marker pass", 1) == s["pass_index"] and p.get("sweep_complete") is True, "marker/steering sweep required")
        if s["candidate_sha256"]:
            require(fingerprint(s["candidate_path"]) == s["candidate_sha256"], "candidate drift")
        if s.get("board_sha256"):
            require(fingerprint(s["board_path"]) == s["board_sha256"], "board drift")
        captured = s["applied_steering_revision"]
        for event in s["steering_ledger"]:
            if event["target_pass"] <= s["pass_index"]:
                captured = max(captured, event["revision"])
            if (event["disposition"] == "ACCEPTED" and s["applied_steering_revision"] < event["revision"]
                    and event["target_pass"] <= s["pass_index"] and "effective_goal" in event):
                s["effective_goal"] = event["effective_goal"]
                s["effective_requirements"] = event["effective_requirements"]
                s["goal_revision"] += 1
        s["applied_steering_revision"] = captured
        d.update(status="CLAIMED", applied_steering_revision=captured, goal_revision=s["goal_revision"],
                 effective_requirements_sha256=digest(s["effective_requirements"]))
        return d
    require(d["status"] == "CLAIMED", "pass not claimed")
    path, sha = current_candidate(s, p)
    if cmd == "authorize-write":
        operation = p["operation"]
        target = p["target"]
        require(s["external_write_policy"] == "AUTONOMOUS_IN_SCOPE" and not s["ultra_max_composed"]
                and operation in SAFE_OPERATIONS and operation not in DESTRUCTIVE_OPERATIONS
                and {"target": target, "operation": operation} in s["authorized_external_targets"]
                and p.get("gates_passed") is True and gates(p, d["engine"], sha)
                and p.get("revision_verified") is True and p.get("expected_revision")
                and p.get("authority_verified") is True, "external write denied")
        wid = p["write_id"]
        require(isinstance(wid, str) and wid and not any(x["write_id"] == wid for x in s["external_write_ledger"]), "duplicate write")
        record = dict(write_id=wid, target=target, operation=operation, candidate_sha256=sha,
                      expected_revision=p["expected_revision"], pass_index=s["pass_index"], engine=d["engine"], status="INTENT")
        s["external_write_ledger"].append(record)
        return record
    require(cmd == "complete-pass", "unknown transition")
    board = Path(p["board_path"]).resolve(strict=True)
    require(board.is_file() and board.is_relative_to(Path(s["authorized_workspace"]).resolve(strict=True))
            and fingerprint(board) == p.get("board_sha256"), "board digest mismatch")
    # A ledger intent is not proof of an external outcome. Require explicit reconciliation.
    reconcile_writes(s, p.get("write_outcomes", {}))
    passed = gates(p, d["engine"], sha)
    audit = p.get("audit", {})
    clean = passed and p.get("blockers", []) == []
    for k, v in p.get("consumed_budgets", {}).items():
        require(integer(v, k) >= s["consumed_budgets"].get(k, 0), "budget reset")
        s["consumed_budgets"][k] = v
    s["pass_history"].append(dict(pass_=s["pass_index"], engine=d["engine"], clean=clean,
                                 candidate_sha256=sha, goal_revision=d["goal_revision"], audit=audit,
                                 applied_steering_revision=d["applied_steering_revision"]))
    s["pass_history"][-1]["pass"] = s["pass_history"][-1].pop("pass_")
    if clean and audit["score"] == 10 and p.get("goal_achieved") is True and p.get("directives_verified") is True:
        if not any(m["candidate_sha256"] == sha and m["goal_revision"] == d["goal_revision"] for m in s["milestones"]):
            s["milestones"].append(dict(candidate_sha256=sha, goal_revision=d["goal_revision"],
                                        pass_index=s["pass_index"], engine=d["engine"]))
    s["consecutive_stall_count"] = s["consecutive_stall_count"] + 1 if d["engine"] == "max" and (not clean or p.get("stalled") is True) else 0
    s.update(candidate_path=path, candidate_sha256=sha, board_sha256=p["board_sha256"], board_path=str(board),
             improvement_backlog=p.get("improvement_backlog", [])[:5], logged_blockers=p.get("blockers", []))
    d["status"] = "COMPLETED"
    s["pass_index"] += 1
    if s["max_passes"] is not None and s["pass_index"] > s["max_passes"]:
        s["status"] = "PAUSED_AT_PASS_CAP"
    elif p.get("pause") is True or not budgets_available(s) or (p.get("no_actionable_work") is True):
        s["status"] = "PAUSED"
    return {"gate_passed": passed, "status": s["status"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, help="caller-owned private state directory")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "select-engine", "reserve", "confirm", "claim-pass", "complete-pass", "reconcile",
                 "steer", "authorize-write", "extend-cap", "stop"):
        child = sub.add_parser(name)
        child.add_argument("--input", required=True, type=Path, help="trusted JSON input")
        if name not in {"init", "select-engine"}:
            child.add_argument("--generation", required=True, type=int)
    sub.add_parser("validate")
    f = sub.add_parser("fingerprint")
    f.add_argument("path", type=Path)
    sub.add_parser("handoff")
    args = parser.parse_args()
    try:
        if args.command == "fingerprint":
            result = {"candidate_sha256": fingerprint(args.path)}
        else:
            require(args.workspace is not None and args.workspace.is_dir(), "workspace directory required")
            w = args.workspace.resolve()
            require(not w.is_relative_to(Path(__file__).resolve().parents[1]), "never write into skill package")
            p = json.loads(args.input.read_text()) if hasattr(args, "input") else {}
            if args.command == "init":
                with lock(w):
                    require(not (w / "state.json").exists(), "campaign already exists")
                    result = initial(p)
                    atomic_write(w / "state.json", result)
            elif args.command == "validate":
                result = load(w)
            elif args.command == "select-engine":
                result = {"engine": select_engine(load(w), p)}
            elif args.command == "handoff":
                s = load(w)
                result = {"continuation_mode": "DEFERRED-HANDOFF", "schedule_status": "NOT SCHEDULED",
                          "campaign_id": s["campaign_id"], "pass_index": s["pass_index"],
                          "state_sha256": digest(s), "candidate_sha256": s["candidate_sha256"],
                          "status": s["status"], "goal": s["effective_goal"],
                          "improvement_backlog": s["improvement_backlog"]}
            else:
                result = mutate(w, args.generation, args.command, p)
        print(canonical(redact(result)).decode())
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f"campaign rejected: {redact(str(exc))}\n")


if __name__ == "__main__":
    main()
