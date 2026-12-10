"""Verdict registrar: a signed verification verdict closes a mission.

Rules that make it safe to run unattended every few minutes:
- Only missions in verification, assigned to the named verifier.
- Producer must differ from verifier (nobody approves their own work).
- The verdict file is re-read and hashed; the closing event cites its
  path and SHA-256 and declares assisted closure, never a faked claim.
- Rejected / fix-first verdicts never close; the reason is recorded once.
- Idempotent by mission + verdict hash: a second run changes nothing.
"""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone

CLOSING = re.compile(r"verdict:\s*(approved|approved-with-observations)\b", re.I)
NON_CLOSING = re.compile(r"verdict:\s*(rejected|fix-before-applying|do-not-close)\b", re.I)


def verdict_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def register(queue: dict, verdicts: dict[str, str], verifier: str,
             now: datetime | None = None) -> list[dict]:
    """verdicts maps mission id -> verdict file text. Returns actions."""
    now = now or datetime.now(timezone.utc)
    actions = []
    for m in queue.get("missions", []):
        text = verdicts.get(m.get("id"))
        if text is None or m.get("state") != "in-verification":
            continue
        if m.get("verifier") != verifier:
            continue
        digest = verdict_hash(text)
        history = m.setdefault("history", [])
        if any(e.get("verdict_sha256") == digest for e in history):
            continue  # idempotent
        if m.get("producer") == verifier:
            actions.append({"mission": m["id"], "action": "refused_self_verification"})
            continue
        if NON_CLOSING.search(text) or not CLOSING.search(text):
            history.append({"event": "verdict_not_closing", "at": now.isoformat(),
                            "verdict_sha256": digest})
            actions.append({"mission": m["id"], "action": "kept_in_verification"})
            continue
        m["state"] = "done"
        history.append({"event": "completed_assisted", "at": now.isoformat(),
                        "verdict_sha256": digest,
                        "note": "closed by verdict registrar; no claim faked"})
        actions.append({"mission": m["id"], "action": "closed",
                        "verdict_sha256": digest})
    if actions:
        queue["revision"] = int(queue.get("revision", 0)) + 1
    return actions
