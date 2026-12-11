"""3-minute demo: watchdog re-announces, verdict closes, cleanup dry-runs."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from datetime import datetime, timezone
from lease_watchdog import sweep
from verdict_registrar import register
from ram_cleanup import run
now = datetime(2026, 1, 2, tzinfo=timezone.utc)
queue = json.load(open(os.path.join(os.path.dirname(__file__), "queue.example.json")))
print("watchdog:", sweep(queue, now))
verdict = open(os.path.join(os.path.dirname(__file__), "verdict.example.md")).read()
print("registrar:", register(queue, {"M-example-2": verdict}, "verifier-1", now))
print("queue:", json.dumps(queue["missions"], indent=2))
with tempfile.TemporaryDirectory() as tmp:
    work = os.path.join(tmp, "intermediates"); os.makedirs(work)
    open(os.path.join(work, "scratch.txt"), "w").write("synthetic")
    print("cleanup dry-run:", run([{"path": work, "mission": "M-example-2",
          "final_location": "examples/verdict.example.md", "evidence": "demo"}],
          os.path.join(tmp, "manifest.jsonl"), dry_run=True))
