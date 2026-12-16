<p align="center"><a href="README.md"><strong>README (original)</strong></a> · <a href="README.es.md">Español</a> · <a href="README.en.md">English</a></p>

<p align="center"><img src="assets/readme-hero.svg" alt="Agent Ops Verification — Lucas Mateo Tabares Franco" width="100%"></p>

<p align="center">[![License: MIT](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE) [![CI](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml/badge.svg)](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-0f3d24?style=flat-square&logo=python&logoColor=white)](https://github.com/iglm/agent-ops-verification) [![Last commit](https://img.shields.io/github/last-commit/iglm/agent-ops-verification?style=flat-square&color=f59e0b)](https://github.com/iglm/agent-ops-verification/commits) [![Author](https://img.shields.io/badge/author-Lucas%20Mateo%20Tabares%20Franco-7c4a12?style=flat-square)](https://lucasmateo.cloud)</p>

<p align="center"><strong>Español</strong> · <a href="https://lucasmateo.cloud">lucasmateo.cloud</a> · <a href="https://github.com/iglm">Perfil de Lucas Mateo Tabares Franco</a></p>

# Agent Ops Verification

Watchdogs, leases, veredictos firmados y patrones anti-estancamiento para sistemas multiagente que deben declarar su estado con evidencia: **emparejado ≠ despierta ≠ reclama ≠ entrega ≠ verificado**.

## Arquitectura en una mirada

```mermaid
flowchart LR
  A["📥 Misión reclamada"] --> B["⏱️ Lease + heartbeat"]
  B -->|vence| C["🔔 Reanuncio ≤3"]
  C --> D["⛔ Bloqueo visible"]
  B --> E["📄 Reporte en workspace"]
  E --> F["🧑‍⚖️ Verificador distinto"]
  F -->|veredicto firmado| G["✅ Cierre idempotente"]
  F -->|rechazo| H["↩️ Corrección"]
```

## Qué incluye

| Pieza | Garantía |
|---|---|
| `lease_watchdog.py` | Vencimiento visible, máximo 3 reanuncios y bloqueo declarado |
| `verdict_registrar.py` | Solo cierra un veredicto firmado; productor ≠ verificador |
| `ram_cleanup.py` | Intermedios fuera solo con manifiesto y destino final |
| Protocolo anti-estancamiento | Heartbeat, TTL por tamaño, checkpoints y fencing |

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

## 🔀 Flujos de trabajo

Tres diagramas para leer el repositorio sin abrir el código: qué pieza vigila qué, cómo avanza una misión sana y qué compuerta separa una entrega de un cierre válido.

### 1. Arquitectura

```mermaid
flowchart TB
  A["Misión reclamada"] --> B["lease_watchdog: lease y heartbeat"]
  A --> C["Protocolo anti-estancamiento"]
  B --> D["Reanuncio limitado y bloqueo visible"]
  A --> E["Reporte del productor con evidencia"]
  E --> F["verdict_registrar: veredicto firmado"]
  F --> G["Cierre idempotente"]
  G --> H["ram_cleanup: intermedios solo con manifiesto"]
```

### 2. Flujo de trabajo / uso paso a paso

```mermaid
flowchart LR
  A["1. Reclamar la misión"] --> B["2. Renovar heartbeat mientras se trabaja"]
  B --> C["3. Entregar reporte en el workspace"]
  C --> D["4. Un verificador distinto emite veredicto"]
  D --> E["5. El registrador cierra una sola vez"]
  E --> F["6. Limpiar intermedios con manifiesto"]
```

### 3. Verificación y calidad

```mermaid
flowchart TB
  A["Productor declara terminado"] --> B{"¿El veredicto lo firma otro agente?"}
  B -->|No| C["Autoverificación rechazada"]
  C --> A
  B -->|Sí| D["Compuertas mecánicas: formato, conteos, campos"]
  D --> E{"¿Evidencia suficiente y sin conflictos?"}
  E -->|Sí| F["Cierre válido e idempotente"]
  E -->|No| G["Rechazo con motivo y corrección"]
  G --> A
```

<!-- donaciones-lucas-mateo -->
## Apoya este proyecto

Este proyecto es gratuito y de código abierto bajo su licencia, y seguirá siéndolo. Si te resulta útil y quieres apoyar el trabajo de Lucas Mateo Tabares Franco, puedes hacer una donación voluntaria. Donar no es requisito para usarlo, no compra funciones ni soporte, y no cambia la licencia.

- **Binance Pay ID (UID de Binance):** `73300140`

<details>
<summary>Donación con criptomonedas</summary>

- **USDT (red BEP20 / BNB Smart Chain):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (red Bitcoin):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (red Tron / TRC20; depósito mínimo >0,99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Usa únicamente la red indicada para cada activo; enviar por otra red puede causar la pérdida de los fondos.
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

*Cierre (revisión 2026-12-13): activo y en mantenimiento por la casa. Uso: seguir Quick start; las piezas se prueban aisladas antes de conectarlas a un sistema multiagente real. Sin claves, tokens ni datos privados en este README; los secretos viven fuera del repositorio, en el almacén seguro. Autor: Lucas Mateo Tabares Franco.*
