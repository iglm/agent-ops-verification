<p align="center"><a href="README.md">Español</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">中文简体</a> · <a href="README.pt.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.ru.md">Русский</a> · <a href="README.hi.md">हिन्दी</a></p>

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

## El problema

Los sistemas multiagente fallan en silencio. Un agente reclama una tarea, su turno termina, nadie lo nota por horas y la cola sigue diciendo «en progreso». Se asigna un verificador que nunca despierta. Las carpetas intermedias se acumulan para siempre. Se anuncia «conectado» cuando solo se probó el emparejamiento: emparejado ≠ despierta ≠ reclama ≠ entrega ≠ verificado.

Este repositorio empaqueta los mecanismos que corrigieron esos fallos en un sistema de agentes real en producción, generalizados con ejemplos sintéticos. No se incluye infraestructura privada, credenciales ni datos de clientes.

## Las piezas

| Pieza | Qué hace |
|---|---|
| `src/lease_watchdog.py` | Los leases vencidos se reanuncian máximo 3 veces; luego la misión se declara bloqueada, de forma visible. Nunca queda atascada en silencio. |
| `src/verdict_registrar.py` | Un archivo de veredicto de verificación firmado cierra una misión de forma automática e idempotente, citando la ruta del veredicto y su SHA-256. Los veredictos rechazados nunca cierran. El productor jamás puede verificar su propio trabajo. |
| `src/ram_cleanup.py` | Las carpetas intermedias de trabajo se borran automáticamente cuando una misión está completa y verificada, con un manifiesto que registra qué se borró y dónde vive el resultado final. Como la RAM: se libera tras el uso. |
| `docs/anti-stall-protocol.md` | Heartbeats, TTL por tamaño de tarea, checkpoints, fencing contra entregas zombi, verificador distinto. |
| `docs/mission-contract-template.md` | Un contrato de misión con condición objetiva de parada, entregables y evidencia. |
| `docs/pre-delivery-checklist.md` | Lista anti-errores antes de entregar cualquier cosa. |
| `docs/harvested-guides.md` | Guías de campo cosechadas de fallos reales: diagnóstico de conectores desde registros, sondas de persistencia, reanuncio de leases vencidos, reportes de servidor con veredicto, prompts de reparación declarados, auditorías de fallos de sistemas de agentes. |

## Inicio rápido

Solo biblioteca estándar, Python 3.10+.

```bash
python3 tests/test_agent_ops.py && python3 tests/test_adversarial.py
python3 examples/demo.py
python3 src/lease_watchdog.py examples/queue.example.json          # dry-run, writes nothing
python3 src/lease_watchdog.py examples/queue.example.json --write  # atomic persist + .bak
```

Cada módulo es pequeño, determinista y falla en voz alta: un mecanismo que no puede probar lo que hizo lo dice, en vez de fingir.

## Reglas de diseño

1. **Productor ≠ verificador ≠ decisor.** Nadie aprueba su propio trabajo.
2. **Primero las compuertas mecánicas, después el juicio.** Los conteos, la unicidad y los campos requeridos los revisa el código antes que cualquier opinión.
3. **Nunca fingir una afirmación.** Si un paso fue asistido o manual, el registro lo dice.
4. **Cierres idempotentes.** Correr un cierre dos veces no cambia nada la segunda vez.
5. **Borrar intermedios solo con evidencia** de dónde vive el resultado final. Ante la duda, conservar.
6. **Declarar la etapa probada.** Emparejado, despierta, reclama, entrega y verificado son cinco afirmaciones distintas.

## Estado

Estado honesto: **en observación, no perfecto.** Estos mecanismos corren en producción y han cerrado verificaciones reales de forma automática, pero una sonda limpia de punta a punta (despierta → reclama → entrega → verifica, sin ningún prompt humano en el medio) sigue siendo la vara para llamar a un agente totalmente automático.

## Relacionados

- Servidor MCP compañero para misiones, compuertas y evidencia:
  https://github.com/iglm/gembridge-companion
- El documento de arquitectura del sistema operativo de agentes vive en ese
  repositorio compañero, en `docs/agent-operating-system.md`.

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

Este proyecto es gratuito y de código abierto bajo su licencia, y así seguirá. Si te resulta útil y quieres apoyar el trabajo de Lucas Mateo Tabares Franco, puedes hacer una donación voluntaria. Donar no es requisito para usarlo, no compra funciones ni soporte y no cambia la licencia.

- **ID de Binance Pay (UID de Binance):** `73300140`

<details>
<summary>Donación en criptomonedas</summary>

- **USDT (red BEP20 / BNB Smart Chain):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (red Bitcoin):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (red Tron / TRC20; depósito mínimo >0.99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Usa solo la red indicada para cada activo; enviar por otra red puede causar la pérdida de los fondos.
</details>

## Licencia

MIT. Véase [LICENSE](LICENSE).

## Endurecimiento de seguridad (1.1.0)
- Las fechas sin zona horaria, los conteos de reanuncio inválidos y los identificadores de misión ausentes fallan en voz alta.
- Un veredicto cierra solo como exactamente una línea anclada `verdict:`; los veredictos citados o en conflicto nunca cierran. El rechazo de la autoverificación es idempotente.
- La limpieza rechaza enlaces simbólicos, la raíz del sistema de archivos y el directorio personal, revisa los patrones protegidos contra la ruta real y hace fsync de la intención del manifiesto antes de borrar.

---

*Cierre (revisión 2026-12-13): activo y en mantenimiento por la casa. Uso: seguir Inicio rápido; las piezas se prueban aisladas antes de conectarlas a un sistema multiagente real. Sin claves, tokens ni datos privados en este README; los secretos viven fuera del repositorio, en el almacén seguro. Autor: Lucas Mateo Tabares Franco.*
