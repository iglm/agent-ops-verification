# Agent Ops Verification

Watchdogs, leases, signed verification verdicts and anti-stall patterns for
multi-agent systems that must not silently stall.

By **Lucas Mateo Tabares Franco** (2026). MIT licensed.

## The problem

Multi-agent systems fail quietly. An agent claims a task, its turn ends,
nobody notices for hours, and the queue still says "in progress". A verifier
is assigned but never wakes up. Intermediate folders pile up forever.
"Connected" gets announced when only pairing was proven:
paired ≠ wakes ≠ claims ≠ delivers ≠ verified.

This repository packages the mechanisms that fixed those failures in a real
production agent system, generalized with synthetic examples. No private
infrastructure, credentials or client data are included.

## The pieces

| Piece | What it does |
|---|---|
| `src/lease_watchdog.py` | Expired leases are re-announced at most 3 times, then the mission is declared blocked, visibly. Never silently stuck. |
| `src/verdict_registrar.py` | A signed verification verdict file closes a mission automatically and idempotently, citing the verdict path and SHA-256. Rejected verdicts never close. Producer can never verify their own work. |
| `src/ram_cleanup.py` | Intermediate work folders are deleted automatically once a mission is completed and verified, with a manifest recording what was deleted and where the final result lives. Like RAM: freed after use. |
| `docs/anti-stall-protocol.md` | Heartbeats, TTL by task size, checkpoints, fencing against zombie deliveries, distinct verifier. |
| `docs/mission-contract-template.md` | A mission contract with objective stopping condition, deliverables and evidence. |
| `docs/pre-delivery-checklist.md` | Anti-error checklist before delivering anything. |
| `docs/harvested-guides.md` | Field guides harvested from real failures: connector diagnostics from logs, persistence probes, expired-lease re-announcement, server reports with verdict, declared repair prompts, agent-system failure audits. |

## Quick start

Standard library only, Python 3.10+.

```bash
python3 tests/test_agent_ops.py && python3 tests/test_adversarial.py
python3 examples/demo.py
python3 src/lease_watchdog.py examples/queue.example.json          # dry-run, writes nothing
python3 src/lease_watchdog.py examples/queue.example.json --write  # atomic persist + .bak
```

Each module is small, deterministic and fail-loud: a mechanism that cannot
prove what it did says so instead of pretending.

## Design rules

1. **Producer ≠ verifier ≠ decider.** Nobody approves their own work.
2. **Mechanical gates first, judgment second.** Counts, uniqueness and
   required fields are checked by code before any opinion.
3. **Never fake a claim.** If a step was assisted or manual, the record
   says so.
4. **Idempotent closers.** Running a closer twice changes nothing the
   second time.
5. **Delete intermediates only with evidence** of where the final result
   lives. When in doubt, keep.
6. **Declare the stage proven.** Paired, wakes, claims, delivers and
   verified are five different claims.

## Status

Honest status: **in observation, not perfect.** These mechanisms run in
production and have closed real verifications automatically, but a clean
end-to-end probe (wake → claim → deliver → verify with no human prompt in
between) is still the bar for calling any agent fully automatic.

## Related

- Companion MCP server for missions, gates and evidence:
  https://github.com/iglm/gembridge-companion
- The agent operating system architecture document lives in that
  companion repository under `docs/agent-operating-system.md`.

## License

MIT. See [LICENSE](LICENSE).

## Safety hardening (1.1.0, local pending publication)
- Naive datetimes, invalid reannouncement counts and missing mission ids fail loud.
- A verdict closes only as exactly one anchored `verdict:` line; quoted or
  conflicting verdicts never close. Self-verification refusal is idempotent.
- Cleanup refuses symlinks, filesystem root and home, checks protected
  patterns against the real path, and fsyncs manifest intent before deletion.
