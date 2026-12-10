"""RAM cleanup: delete intermediates of completed, verified work.

Like RAM, the working folder is freed after use; the final result lives
elsewhere (version control, object storage, a published artifact).
Safety rules:
- Only entries registered with mission, final location and evidence.
- Protected patterns (credentials, keys, memory, deliverables) never go.
- A manifest line records every deletion. Dry-run by default.
- When in doubt, keep.
"""
from __future__ import annotations

import json
import os
import re
import shutil
from datetime import datetime, timezone

PROTECTED = re.compile(
    r"(credential|secret|token|private[-_]?key|\.env$|memory|deliverable)",
    re.I)


def plan(entries: list[dict]) -> tuple[list[dict], list[dict]]:
    """Split registry entries into (deletable, kept_with_reason)."""
    deletable, kept = [], []
    for e in entries:
        path = e.get("path", "")
        if PROTECTED.search(path):
            kept.append({**e, "kept_reason": "protected pattern"})
        elif not (e.get("mission") and e.get("final_location") and e.get("evidence")):
            kept.append({**e, "kept_reason": "missing mission/final/evidence"})
        elif not os.path.exists(path):
            kept.append({**e, "kept_reason": "already gone"})
        else:
            deletable.append(e)
    return deletable, kept


def run(entries: list[dict], manifest_path: str, dry_run: bool = True) -> dict:
    deletable, kept = plan(entries)
    deleted = []
    for e in deletable:
        size = sum(os.path.getsize(os.path.join(r, f))
                   for r, _, files in os.walk(e["path"]) for f in files) \
            if os.path.isdir(e["path"]) else os.path.getsize(e["path"])
        record = {"at": datetime.now(timezone.utc).isoformat(),
                  "path": e["path"], "bytes": size, "mission": e["mission"],
                  "final_location": e["final_location"],
                  "evidence": e["evidence"], "dry_run": dry_run}
        if not dry_run:
            shutil.rmtree(e["path"]) if os.path.isdir(e["path"]) \
                else os.remove(e["path"])
            with open(manifest_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(record) + "\n")
        deleted.append(record)
    return {"deleted": deleted, "kept": kept,
            "bytes_freed": sum(d["bytes"] for d in deleted)}
