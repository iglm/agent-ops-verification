"""Verdict registrar: a signed verification verdict closes a mission.
Safe unattended: only in-verification, named verifier, producer != verifier,
exactly one anchored `verdict:` line, conflict never closes, idempotent by
mission + verdict hash (including refused self-verification, recorded once).
"""
from __future__ import annotations
import hashlib, re
from datetime import datetime, timezone
VERDICT_LINE = re.compile(
    r"^verdict:[ \t]*(approved|approved-with-observations|rejected|fix-before-applying|do-not-close)[ \t]*$",
    re.I | re.M)
CLOSING = {"approved", "approved-with-observations"}

def verdict_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def parse_verdict(text: str) -> str | None:
    """The single anchored verdict outside code fences, or None."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    found = [m.group(1).lower() for m in VERDICT_LINE.finditer(text)]
    if len(found) != 1:
        return None
    return found[0]

def register(queue: dict, verdicts: dict[str, str], verifier: str,
             now: datetime | None = None) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    rev = queue.get("revision", 0)
    if isinstance(rev, bool) or not isinstance(rev, int) or rev < 0:
        raise ValueError(f"revision must be int >= 0, got {rev!r}")
    ids = [m.get("id") for m in queue.get("missions", []) if isinstance(m, dict)]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate mission ids in queue")
    actions = []; changed = False
    for m in queue.get("missions", []):
        text = verdicts.get(m.get("id"))
        if text is None or m.get("state") != "in-verification" or m.get("verifier") != verifier:
            continue
        digest = verdict_hash(text); history = m.setdefault("history", [])
        if any(e.get("verdict_sha256") == digest for e in history):
            continue
        producer = str(m.get("producer") or "").strip().lower()
        if not producer or not str(verifier).strip() or producer == str(verifier).strip().lower():
            history.append({"event": "refused_self_verification", "at": now.isoformat(),
                            "verdict_sha256": digest})
            actions.append({"mission": m["id"], "action": "refused_self_verification"})
            changed = True; continue
        verdict = parse_verdict(text)
        if verdict not in CLOSING:
            history.append({"event": "verdict_not_closing", "at": now.isoformat(),
                            "verdict_sha256": digest, "verdict": verdict})
            actions.append({"mission": m["id"], "action": "kept_in_verification", "verdict": verdict})
            changed = True; continue
        m["state"] = "done"
        history.append({"event": "completed_assisted", "at": now.isoformat(),
                        "verdict_sha256": digest, "verdict": verdict,
                        "note": "closed by verdict registrar; no claim faked"})
        actions.append({"mission": m["id"], "action": "closed", "verdict_sha256": digest})
        changed = True
    if changed:
        queue["revision"] = rev + 1
    return actions

if __name__ == "__main__":
    import sys; print("library module: no CLI; import register()"); sys.exit(2)
