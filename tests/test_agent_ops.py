import copy
import os
import sys
import tempfile
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lease_watchdog import sweep
from verdict_registrar import register
from ram_cleanup import run

NOW = datetime(2026, 1, 2, tzinfo=timezone.utc)


def queue():
    return {"revision": 1, "missions": [
        {"id": "M1", "state": "in-progress", "producer": "w1",
         "verifier": "v1", "lease_expires_at": "2026-01-01T00:00:00Z",
         "reannouncements": 0, "history": []},
        {"id": "M2", "state": "in-verification", "producer": "w2",
         "verifier": "v1", "lease_expires_at": None,
         "reannouncements": 0, "history": []}]}


def test_watchdog_reannounces_then_blocks():
    q = queue()
    assert sweep(q, NOW)[0]["action"] == "reannounced"
    q["missions"][0].update(state="in-progress", reannouncements=3,
                            lease_expires_at="2026-01-01T00:00:00Z")
    assert sweep(q, NOW)[0]["action"] == "blocked"
    assert q["missions"][0]["state"] == "blocked"


def test_registrar_closes_idempotently_and_refuses_rejected():
    q = queue()
    actions = register(q, {"M2": "verdict: approved"}, "v1", NOW)
    assert actions[0]["action"] == "closed"
    assert q["missions"][1]["state"] == "done"
    before = copy.deepcopy(q)
    register(q, {"M2": "verdict: approved"}, "v1", NOW)
    assert q == before
    q2 = queue()
    register(q2, {"M2": "verdict: rejected"}, "v1", NOW)
    assert q2["missions"][1]["state"] == "in-verification"


def test_registrar_refuses_self_verification():
    q = queue()
    q["missions"][1]["producer"] = "v1"
    actions = register(q, {"M2": "verdict: approved"}, "v1", NOW)
    assert actions[0]["action"] == "refused_self_verification"


def test_ram_cleanup_dry_run_and_protected():
    with tempfile.TemporaryDirectory() as tmp:
        work = os.path.join(tmp, "work")
        os.makedirs(work)
        with open(os.path.join(work, "a.txt"), "w") as fh:
            fh.write("x")
        entries = [
            {"path": work, "mission": "M1", "final_location": "repo",
             "evidence": "commit abc"},
            {"path": os.path.join(tmp, "credentials"), "mission": "M1",
             "final_location": "repo", "evidence": "commit abc"}]
        result = run(entries, os.path.join(tmp, "manifest.jsonl"), dry_run=True)
        assert len(result["deleted"]) == 1 and os.path.exists(work)
        assert result["kept"][0]["kept_reason"] == "protected pattern"


if __name__ == "__main__":
    test_watchdog_reannounces_then_blocks()
    test_registrar_closes_idempotently_and_refuses_rejected()
    test_registrar_refuses_self_verification()
    test_ram_cleanup_dry_run_and_protected()
    print("4/4 tests passed")
