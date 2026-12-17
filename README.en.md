<p align="center"><a href="README.md">Español</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">中文简体</a> · <a href="README.pt.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.ru.md">Русский</a> · <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><img src="assets/readme-hero.svg" alt="Agent Ops Verification — Lucas Mateo Tabares Franco" width="100%"></p>

<p align="center">[![License: MIT](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE) [![CI](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml/badge.svg)](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-0f3d24?style=flat-square&logo=python&logoColor=white)](https://github.com/iglm/agent-ops-verification) [![Last commit](https://img.shields.io/github/last-commit/iglm/agent-ops-verification?style=flat-square&color=f59e0b)](https://github.com/iglm/agent-ops-verification/commits) [![Author](https://img.shields.io/badge/author-Lucas%20Mateo%20Tabares%20Franco-7c4a12?style=flat-square)](https://lucasmateo.cloud)</p>

<p align="center"><strong>English</strong> · <a href="https://lucasmateo.cloud">lucasmateo.cloud</a> · <a href="https://github.com/iglm">Profile of Lucas Mateo Tabares Franco</a></p>

# Agent Ops Verification

Watchdogs, leases, signed verdicts and anti-stall patterns for multi-agent systems that must declare their state with evidence: **paired ≠ wakes ≠ claims ≠ delivers ≠ verified**.

## Architecture at a glance

```mermaid
flowchart LR
  A["📥 Mission claimed"] --> B["⏱️ Lease + heartbeat"]
  B -->|expires| C["🔔 Re-announcement ≤3"]
  C --> D["⛔ Visible block"]
  B --> E["📄 Report in workspace"]
  E --> F["🧑‍⚖️ Distinct verifier"]
  F -->|signed verdict| G["✅ Idempotent close"]
  F -->|rejection| H["↩️ Correction"]
```

## What's included

| Piece | Guarantee |
|---|---|
| `lease_watchdog.py` | Visible expiry, at most 3 re-announcements and a declared block |
| `verdict_registrar.py` | Only a signed verdict closes; producer ≠ verifier |
| `ram_cleanup.py` | Intermediates out only with a manifest and a final destination |
| Anti-stall protocol | Heartbeat, TTL by size, checkpoints and fencing |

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

## 🔀 Workflows

Three diagrams to read the repository without opening the code: which piece watches what, how a healthy mission advances, and which gate separates a delivery from a valid close.

### 1. Architecture

```mermaid
flowchart TB
  A["Mission claimed"] --> B["lease_watchdog: lease and heartbeat"]
  A --> C["Anti-stall protocol"]
  B --> D["Limited re-announcement and visible block"]
  A --> E["Producer report with evidence"]
  E --> F["verdict_registrar: signed verdict"]
  F --> G["Idempotent close"]
  G --> H["ram_cleanup: intermediates only with a manifest"]
```

### 2. Workflow / step-by-step use

```mermaid
flowchart LR
  A["1. Claim the mission"] --> B["2. Renew the heartbeat while working"]
  B --> C["3. Deliver the report in the workspace"]
  C --> D["4. A distinct verifier issues a verdict"]
  D --> E["5. The registrar closes exactly once"]
  E --> F["6. Clean up intermediates with a manifest"]
```

### 3. Verification and quality

```mermaid
flowchart TB
  A["Producer declares done"] --> B{"Does another agent sign the verdict?"}
  B -->|No| C["Self-verification rejected"]
  C --> A
  B -->|Yes| D["Mechanical gates: format, counts, fields"]
  D --> E{"Sufficient evidence, no conflicts?"}
  E -->|Yes| F["Valid, idempotent close"]
  E -->|No| G["Rejection with reason and correction"]
  G --> A
```

<!-- donaciones-lucas-mateo -->
## Support this project

This project is free and open source under its license, and it will stay that way. If you find it useful and want to support the work of Lucas Mateo Tabares Franco, you may make a voluntary donation. Donating is not required to use it, does not buy features or support, and does not change the license.

- **Binance Pay ID (Binance UID):** `73300140`

<details>
<summary>Cryptocurrency donation</summary>

- **USDT (BEP20 / BNB Smart Chain network):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (Bitcoin network):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (Tron / TRC20 network; minimum deposit >0.99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Use only the network shown for each asset; sending on another network may cause loss of funds.
</details>

## License

MIT. See [LICENSE](LICENSE).

## Safety hardening (1.1.0)
- Naive datetimes, invalid reannouncement counts and missing mission ids fail loud.
- A verdict closes only as exactly one anchored `verdict:` line; quoted or
  conflicting verdicts never close. Self-verification refusal is idempotent.
- Cleanup refuses symlinks, filesystem root and home, checks protected
  patterns against the real path, and fsyncs manifest intent before deletion.

---

*Closing (review 2026-12-13): active and maintained by the house. Use: follow Quick start; the pieces are tested in isolation before being connected to a real multi-agent system. No keys, tokens or private data in this README; secrets live outside the repository, in the secure vault. Author: Lucas Mateo Tabares Franco.*
