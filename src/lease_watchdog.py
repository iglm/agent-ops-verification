"""Lease watchdog: expired leases re-announce at most N times, then block.

Generalized pattern. A mission queue is a JSON document:
{"revision": int, "missions": [ {id, state, assignee, producer,
  lease_expires_at (ISO-8601 UTC or null), reannouncements, history: []} ]}

States: listed, in-progress, in-verification, done, blocked.
The watchdog only touches in-progress missions whose lease has expired.
It never invents progress and never closes work.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone

MAX_REANNOUNCEMENTS = 3


def _parse(ts):
    if not ts:
        return None
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def sweep(queue: dict, now: datetime | None = None) -> list[dict]:
    """Mutate queue in place; return the actions taken."""
    now = now or datetime.now(timezone.utc)
    actions = []
    for m in queue.get("missions", []):
        if m.get("state") != "in-progress":
            continue
        expires = _parse(m.get("lease_expires_at"))
        if expires is None or expires > now:
            continue
        count = int(m.get("reannouncements", 0))
        if count >= MAX_REANNOUNCEMENTS:
            m["state"] = "blocked"
            m["blocker"] = "B-LEASE-EXPIRED"
            event = {"event": "blocked_declared", "at": now.isoformat(),
                     "reason": "lease expired after max reannouncements"}
            actions.append({"mission": m["id"], "action": "blocked"})
        else:
            m["reannouncements"] = count + 1
            m["state"] = "listed"
            m["lease_expires_at"] = None
            event = {"event": "reannounced", "at": now.isoformat(),
                     "reannouncement": count + 1}
            actions.append({"mission": m["id"], "action": "reannounced",
                            "reannouncement": count + 1})
        m.setdefault("history", []).append(event)
    if actions:
        queue["revision"] = int(queue.get("revision", 0)) + 1
    return actions


if __name__ == "__main__":
    path = sys.argv[1]
    with open(path, encoding="utf-8") as fh:
        queue = json.load(fh)
    print(json.dumps(sweep(queue), indent=2))
