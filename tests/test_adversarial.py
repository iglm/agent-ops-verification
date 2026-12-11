import json, os, subprocess, sys, tempfile
from datetime import datetime, timezone
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lease_watchdog import sweep
from verdict_registrar import register, parse_verdict
from ram_cleanup import run, plan
NOW = datetime(2026, 1, 2, tzinfo=timezone.utc)
def q(state="in-progress", **kw):
    m = {"id": "M1", "state": state, "producer": "w1", "verifier": "v1",
         "lease_expires_at": "2026-01-01T00:00:00Z", "reannouncements": 0, "history": []}
    m.update(kw); return {"revision": 1, "missions": [m]}

def test_naive_datetime_rejected():
    a = sweep(q(lease_expires_at="2026-01-01T00:00:00"), NOW)
    assert a[0]["action"] == "invalid_mission" and "timezone" in a[0]["error"]
def test_bad_count_and_missing_id():
    for bad in ({"reannouncements": -1}, {"reannouncements": "x"}, {"reannouncements": True}, {"id": None}):
        assert sweep(q(**bad), NOW)[0]["action"] == "invalid_mission"
def test_poison_mission_does_not_block_others():
    queue = q(lease_expires_at="2026-01-01T00:00:00")
    queue["missions"].append({"id": "M2", "state": "in-progress", "producer": "w2",
        "verifier": "v1", "lease_expires_at": "2026-01-01T00:00:00Z",
        "reannouncements": 0, "history": []})
    actions = sweep(queue, NOW)
    assert [a["action"] for a in actions] == ["invalid_mission", "reannounced"]
def test_verdict_in_code_fence_does_not_close():
    queue = q("in-verification")
    register(queue, {"M1": "Example:\n```\nverdict: approved\n```\nUndecided."}, "v1", NOW)
    assert queue["missions"][0]["state"] == "in-verification"
def test_producer_normalized_and_empty_refused():
    for producer in (" V1 ", "", None):
        queue = q("in-verification", producer=producer)
        register(queue, {"M1": "verdict: approved"}, "v1", NOW)
        assert queue["missions"][0]["state"] == "in-verification"
def test_protected_children_block_deletion():
    with tempfile.TemporaryDirectory() as tmp:
        work = os.path.join(tmp, "work"); os.makedirs(work)
        open(os.path.join(work, ".env"), "w").write("x")
        d, k = plan([{"path": work, "mission": "M", "final_location": "r", "evidence": "e"}])
        assert d == [] and "protected child" in k[0]["kept_reason"]
def test_quoted_verdict_does_not_close():
    queue = q("in-verification")
    register(queue, {"M1": 'Example: "verdict: approved" is the format.\nverdict: rejected\n'}, "v1", NOW)
    assert queue["missions"][0]["state"] == "in-verification"
def test_conflicting_verdicts_never_close():
    queue = q("in-verification")
    register(queue, {"M1": "verdict: approved\nverdict: rejected\n"}, "v1", NOW)
    assert queue["missions"][0]["state"] == "in-verification"
    assert parse_verdict("verdict: approved\nverdict: approved") is None
def test_self_verification_idempotent():
    queue = q("in-verification", producer="v1")
    a1 = register(queue, {"M1": "verdict: approved"}, "v1", NOW)
    rev = queue["revision"]
    a2 = register(queue, {"M1": "verdict: approved"}, "v1", NOW)
    assert a1 and a2 == [] and queue["revision"] == rev
def test_symlink_to_protected_refused():
    with tempfile.TemporaryDirectory() as tmp:
        secret = os.path.join(tmp, "credentials"); os.makedirs(secret)
        link = os.path.join(tmp, "innocent-work"); os.symlink(secret, link)
        deletable, kept = plan([{"path": link, "mission": "M", "final_location": "r", "evidence": "e"}])
        assert deletable == [] and kept and os.path.isdir(secret)
def test_root_and_home_refused():
    for p in ("/", os.path.expanduser("~")):
        d, k = plan([{"path": p, "mission": "M", "final_location": "r", "evidence": "e"}])
        assert d == [] and k
def test_dry_run_bytes_and_real_manifest():
    with tempfile.TemporaryDirectory() as tmp:
        work = os.path.join(tmp, "work"); os.makedirs(work)
        open(os.path.join(work, "a.txt"), "w").write("hello")
        e = [{"path": work, "mission": "M", "final_location": "r", "evidence": "e"}]
        r = run(e, os.path.join(tmp, "m.jsonl"), dry_run=True)
        assert r["bytes_freed"] == 0 and r["bytes_would_free"] == 5 and os.path.isdir(work)
        r = run(e, os.path.join(tmp, "m.jsonl"), dry_run=False)
        assert r["bytes_freed"] == 5 and not os.path.exists(work)
        phases = [json.loads(l)["phase"] for l in open(os.path.join(tmp, "m.jsonl"))]
        assert phases == ["intent", "deleted"]
def test_cli_dry_run_then_write_atomic():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "queue.json"); json.dump(q(), open(path, "w"))
        src = os.path.join(os.path.dirname(__file__), "..", "src", "lease_watchdog.py")
        out = json.loads(subprocess.check_output([sys.executable, src, path]))
        assert out["dry_run"] and not out["persisted"]
        assert json.load(open(path))["missions"][0]["state"] == "in-progress"
        out = json.loads(subprocess.check_output([sys.executable, src, path, "--write"]))
        assert out["persisted"] and os.path.exists(path + ".bak")
        assert json.load(open(path))["missions"][0]["state"] == "listed"
if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"): fn(); print("ok", name)
    print("adversarial tests passed")
