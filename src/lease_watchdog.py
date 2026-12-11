"""Lease watchdog: expired leases re-announce at most N times, then block.

Queue JSON: {"revision": int, "missions": [{id, state, producer,
lease_expires_at (ISO-8601 with timezone or null), reannouncements, history}]}
States: listed, in-progress, in-verification, done, blocked.
CLI is dry-run by default and says so; --write persists atomically with backup.
Fail-loud: naive datetimes, bad counts and missing ids raise ValueError.
"""
from __future__ import annotations
import argparse, json, os, shutil, sys, tempfile
from datetime import datetime, timezone
MAX_REANNOUNCEMENTS = 3

def _parse(ts):
    if ts is None:
        return None
    if not isinstance(ts, str) or not ts.strip():
        raise ValueError(f"lease_expires_at must be ISO-8601 string or null: {ts!r}")
    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError(f"lease_expires_at lacks timezone (naive datetime rejected): {ts!r}")
    return dt

def _validate(m):
    if not isinstance(m, dict) or not m.get("id"):
        raise ValueError(f"mission missing id: {m!r}")
    c = m.get("reannouncements", 0)
    if isinstance(c, bool) or not isinstance(c, int) or c < 0:
        raise ValueError(f"mission {m['id']}: reannouncements must be int >= 0, got {c!r}")
    if not isinstance(m.get("history", []), list):
        raise ValueError(f"mission {m['id']}: history must be a list")
    return c

def sweep(queue: dict, now: datetime | None = None) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    if not isinstance(queue, dict) or not isinstance(queue.get("missions", []), list):
        raise ValueError("queue must be an object with missions list")
    rev = queue.get("revision", 0)
    if isinstance(rev, bool) or not isinstance(rev, int) or rev < 0:
        raise ValueError(f"revision must be int >= 0, got {rev!r}")
    actions = []
    for m in queue.get("missions", []):
        if not isinstance(m, dict) or m.get("state") != "in-progress":
            continue
        try:
            count = _validate(m)
            expires = _parse(m.get("lease_expires_at"))
        except ValueError as exc:  # poison mission must not block the queue
            actions.append({"mission": m.get("id"), "action": "invalid_mission", "error": str(exc)})
            continue
        if expires is None or expires > now:
            continue
        if count >= MAX_REANNOUNCEMENTS:
            m["state"] = "blocked"; m["blocker"] = "B-LEASE-EXPIRED"
            event = {"event": "blocked_declared", "at": now.isoformat(),
                     "reason": "lease expired after max reannouncements"}
            actions.append({"mission": m["id"], "action": "blocked"})
        else:
            m["reannouncements"] = count + 1; m["state"] = "listed"; m["lease_expires_at"] = None
            event = {"event": "reannounced", "at": now.isoformat(), "reannouncement": count + 1}
            actions.append({"mission": m["id"], "action": "reannounced", "reannouncement": count + 1})
        m.setdefault("history", []).append(event)
    if any(a["action"] != "invalid_mission" for a in actions):
        queue["revision"] = rev + 1
    return actions

def write_atomic(path: str, queue: dict) -> str:
    """Backup then atomic replace + fsync; re-parse to prove. Returns backup path."""
    if os.path.islink(path) or os.path.islink(path + ".bak"):
        raise ValueError("refusing to write through symlinked queue or backup")
    backup = path + ".bak"
    shutil.copyfile(path, backup)
    mode = os.stat(path).st_mode & 0o777
    d = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".queue-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(queue, fh, indent=2); fh.write("\n"); fh.flush(); os.fsync(fh.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
        dfd = os.open(d, os.O_DIRECTORY); os.fsync(dfd); os.close(dfd)
        with open(path, encoding="utf-8") as fh:
            json.load(fh)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return backup

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Expired-lease watchdog (dry-run unless --write)")
    p.add_argument("queue"); p.add_argument("--write", action="store_true",
                   help="persist atomically with .bak backup; default is dry-run")
    a = p.parse_args(argv)
    with open(a.queue, encoding="utf-8") as fh:
        queue = json.load(fh)
    actions = sweep(queue)
    out = {"dry_run": not a.write, "actions": actions}
    if a.write and actions:
        out["backup"] = write_atomic(a.queue, queue); out["persisted"] = True
    elif a.write:
        out["persisted"] = False; out["note"] = "no actions; file untouched"
    else:
        out["persisted"] = False; out["note"] = "dry-run: nothing written; pass --write to persist"
    print(json.dumps(out, indent=2))
    return 2 if any(a["action"] == "invalid_mission" for a in actions) else 0

if __name__ == "__main__":
    sys.exit(main())
