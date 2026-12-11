# Contributing
Producer, verifier and decider stay distinct. Every change needs a failing
test first, synthetic examples only, no credentials or private data, and a
verdict from someone other than the producer before merge.
Run: `python3 tests/test_agent_ops.py && python3 tests/test_adversarial.py`
