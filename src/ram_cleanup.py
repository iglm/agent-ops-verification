"""RAM cleanup: delete intermediates of completed, verified work.
Safety: registered mission/final/evidence required; protected patterns checked
on the path AND its realpath; symlinks, filesystem root and home refused;
manifest intent line fsynced before deletion, completion line after;
dry-run by default and reports bytes_would_free. When in doubt, keep.
"""
from __future__ import annotations
import json, os, re, shutil
from datetime import datetime, timezone
PROTECTED = re.compile(r"(credential|credencial|secret|token|private[-_]?key|\.env(\.|$)|memory|deliverable|id_rsa|id_ed25519|\.pem$|\.key$|(^|/)\.git(/|$)|(^|/)\.ssh(/|$))", re.I)

def _kept_reason(e: dict) -> str | None:
    path = e.get("path", "")
    if not isinstance(path, str) or not path.strip():
        return "missing path"
    real = os.path.realpath(path)
    if PROTECTED.search(path) or PROTECTED.search(real):
        return "protected pattern"
    if os.path.islink(path):
        return "symlink refused"
    parent = os.path.dirname(os.path.abspath(path))
    while parent != os.path.dirname(parent):
        if os.path.islink(parent):
            return "symlinked parent refused"
        parent = os.path.dirname(parent)
    if os.path.isdir(path):
        for r, dirs, files in os.walk(path):
            for name in dirs + files:
                child = os.path.join(r, name)
                if os.path.islink(child) or PROTECTED.search(child):
                    return "protected child inside"
    elif os.path.lexists(path) and not os.path.isfile(path):
        return "special file refused"
    if real == os.path.sep or real == os.path.realpath(os.path.expanduser("~")):
        return "root/home refused"
    if not all(isinstance(e.get(k), str) and e[k].strip() for k in ("mission", "final_location", "evidence")):
        return "missing mission/final/evidence"
    if not os.path.lexists(path):
        return "already gone"
    return None

def plan(entries: list[dict]) -> tuple[list[dict], list[dict]]:
    deletable, kept = [], []
    for e in entries:
        reason = _kept_reason(e)
        (kept.append({**e, "kept_reason": reason}) if reason else deletable.append(e))
    return deletable, kept

def _size(path: str) -> int:
    if os.path.isdir(path) and not os.path.islink(path):
        return sum(os.path.getsize(os.path.join(r, f)) for r, _, files in os.walk(path)
                   for f in files if not os.path.islink(os.path.join(r, f)))
    return os.path.getsize(path)

def _manifest(path: str, record: dict) -> None:
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n"); fh.flush(); os.fsync(fh.fileno())

def run(entries: list[dict], manifest_path: str, dry_run: bool = True) -> dict:
    if os.path.islink(manifest_path):
        raise ValueError("refusing symlinked manifest")
    deletable, kept = plan(entries); deleted = []
    mreal = os.path.realpath(manifest_path)
    for e in list(deletable):
        real = os.path.realpath(e["path"])
        fin = e.get("final_location", "")
        if mreal == real or mreal.startswith(real + os.sep):
            deletable.remove(e); kept.append({**e, "kept_reason": "manifest inside deletable"})
        elif os.path.isabs(fin) and (os.path.realpath(fin) == real or os.path.realpath(fin).startswith(real + os.sep)):
            deletable.remove(e); kept.append({**e, "kept_reason": "final location inside deletable"})
    for e in deletable:
        # Re-check at deletion time (TOCTOU guard).
        if _kept_reason(e):
            kept.append({**e, "kept_reason": "changed before deletion"}); continue
        record = {"at": datetime.now(timezone.utc).isoformat(), "path": e["path"],
                  "realpath": os.path.realpath(e["path"]), "bytes": _size(e["path"]),
                  "mission": e["mission"], "final_location": e["final_location"],
                  "evidence": e["evidence"], "dry_run": dry_run}
        if not dry_run:
            _manifest(manifest_path, {**record, "phase": "intent"})
            shutil.rmtree(e["path"]) if os.path.isdir(e["path"]) else os.remove(e["path"])
            _manifest(manifest_path, {**record, "phase": "deleted"})
        deleted.append(record)
    total = sum(d["bytes"] for d in deleted)
    return {"deleted": deleted, "kept": kept, "dry_run": dry_run,
            "bytes_freed": 0 if dry_run else total,
            "bytes_would_free": total if dry_run else 0}

if __name__ == "__main__":
    import sys; print("library module: no CLI; import run() (dry-run default)"); sys.exit(2)
