#!/usr/bin/env python3
"""Summarize a supplied requirement ledger; does not independently verify evidence."""
import json
import sys


def evaluate(payload):
    for field in ("scope_confirmed", "gates_verified"):
        if type(payload.get(field)) is not bool:
            raise ValueError(f"{field} must be boolean")
    items = payload.get("requirements")
    if not isinstance(items, list):
        raise ValueError("requirements must be a list")
    seen = set()
    verified = []
    remaining = []
    for row in items:
        if not isinstance(row, dict):
            raise ValueError("invalid requirement")
        rid = row.get("id")
        if not isinstance(rid, str) or not rid.strip() or rid in seen:
            raise ValueError("invalid or duplicate requirement ID")
        seen.add(rid)
        status = row.get("status")
        if status not in ("verified", "pending", "blocked", "unverified"):
            raise ValueError("invalid requirement status")
        evidence = row.get("evidence")
        if not isinstance(evidence, list) or any(not isinstance(x, str) or not x.strip() for x in evidence):
            raise ValueError("invalid evidence references")
        (verified if status == "verified" and evidence else remaining).append(rid)
    known = payload["scope_confirmed"]
    passed = bool(items) and known and payload["gates_verified"] and not remaining
    return {
        "verdict": "YES" if passed else "NO",
        "verified": len(verified),
        "total": len(items) if known else None,
        "verified_percent": round(100 * len(verified) / len(items), 1) if known and items else None,
        "remaining": remaining,
        "scope_confirmed": known,
        "gates_verified": payload["gates_verified"],
        "verification_mode": "SUPPLIED_LEDGER_ONLY",
    }


if __name__ == "__main__":
    try:
        print(json.dumps(evaluate(json.load(sys.stdin))))
    except (ValueError, TypeError, AttributeError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
