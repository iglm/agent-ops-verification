<p align="center"><a href="README.md">Español</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">中文简体</a> · <a href="README.pt.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.ru.md">Русский</a> · <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><img src="assets/readme-hero.svg" alt="Agent Ops Verification — Lucas Mateo Tabares Franco" width="100%"></p>

<p align="center">[![License: MIT](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE) [![CI](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml/badge.svg)](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-0f3d24?style=flat-square&logo=python&logoColor=white)](https://github.com/iglm/agent-ops-verification) [![Last commit](https://img.shields.io/github/last-commit/iglm/agent-ops-verification?style=flat-square&color=f59e0b)](https://github.com/iglm/agent-ops-verification/commits) [![Author](https://img.shields.io/badge/author-Lucas%20Mateo%20Tabares%20Franco-7c4a12?style=flat-square)](https://lucasmateo.cloud)</p>

<p align="center"><strong>Deutsch</strong> · <a href="https://lucasmateo.cloud">lucasmateo.cloud</a> · <a href="https://github.com/iglm">Profil von Lucas Mateo Tabares Franco</a></p>

# Agent Ops Verification

Watchdogs, Leases, signierte Urteile und Anti-Stillstand-Muster für Multi-Agenten-Systeme, die ihren Zustand mit Belegen erklären müssen: **gekoppelt ≠ wacht auf ≠ beansprucht ≠ liefert ≠ verifiziert**.

## Architektur auf einen Blick

```mermaid
flowchart LR
  A["📥 Mission beansprucht"] --> B["⏱️ Lease + Heartbeat"]
  B -->|läuft ab| C["🔔 Wiederankündigung ≤3"]
  C --> D["⛔ Sichtbare Blockade"]
  B --> E["📄 Bericht im Workspace"]
  E --> F["🧑‍⚖️ Anderer Verifizierer"]
  F -->|signiertes Urteil| G["✅ Idempotenter Abschluss"]
  F -->|Ablehnung| H["↩️ Korrektur"]
```

## Was enthalten ist

| Baustein | Garantie |
|---|---|
| `lease_watchdog.py` | Sichtbarer Ablauf, höchstens 3 Wiederankündigungen und erklärte Blockade |
| `verdict_registrar.py` | Nur ein signiertes Urteil schließt; Produzent ≠ Verifizierer |
| `ram_cleanup.py` | Zwischenstände nur mit Manifest und Endziel hinaus |
| Anti-Stillstand-Protokoll | Heartbeat, TTL nach Größe, Checkpoints und Fencing |

## Das Problem

Multi-Agenten-Systeme scheitern leise. Ein Agent beansprucht eine Aufgabe, sein Zug endet, stundenlang bemerkt es niemand und die Warteschlange sagt weiter «in Bearbeitung». Ein Verifizierer wird zugewiesen, der nie aufwacht. Zwischenordner häufen sich für immer. Es wird «verbunden» verkündet, wenn nur die Kopplung bewiesen wurde: gekoppelt ≠ wacht auf ≠ beansprucht ≠ liefert ≠ verifiziert.

Dieses Repository verpackt die Mechanismen, die diese Fehler in einem echten Agentensystem in Produktion behoben haben, verallgemeinert mit synthetischen Beispielen. Keine private Infrastruktur, keine Zugangsdaten und keine Kundendaten sind enthalten.

## Die Bausteine

| Baustein | Was er tut |
|---|---|
| `src/lease_watchdog.py` | Abgelaufene Leases werden höchstens 3-mal wieder angekündigt; danach wird die Mission sichtbar als blockiert erklärt. Nie leise festhängend. |
| `src/verdict_registrar.py` | Eine signierte Verifikations-Urteilsdatei schließt eine Mission automatisch und idempotent und zitiert den Urteilspfad und seine SHA-256. Abgelehnte Urteile schließen nie. Der Produzent kann nie seine eigene Arbeit verifizieren. |
| `src/ram_cleanup.py` | Zwischenordner der Arbeit werden automatisch gelöscht, wenn eine Mission abgeschlossen und verifiziert ist, mit einem Manifest, das festhält, was gelöscht wurde und wo das Endergebnis lebt. Wie RAM: nach Gebrauch freigegeben. |
| `docs/anti-stall-protocol.md` | Heartbeats, TTL nach Aufgabengröße, Checkpoints, Fencing gegen Zombie-Lieferungen, anderer Verifizierer. |
| `docs/mission-contract-template.md` | Ein Missionsvertrag mit objektiver Stoppbedingung, Liefergegenständen und Belegen. |
| `docs/pre-delivery-checklist.md` | Anti-Fehler-Checkliste vor der Lieferung von irgendetwas. |
| `docs/harvested-guides.md` | Aus echten Fehlern geerntete Feldhandbücher: Konnektor-Diagnose aus Protokollen, Persistenz-Sonden, Wiederankündigung abgelaufener Leases, Serverberichte mit Urteil, erklärte Reparatur-Prompts, Audits von Fehlern in Agentensystemen. |

## Schnellstart

Nur Standardbibliothek, Python 3.10+.

```bash
python3 tests/test_agent_ops.py && python3 tests/test_adversarial.py
python3 examples/demo.py
python3 src/lease_watchdog.py examples/queue.example.json          # dry-run, writes nothing
python3 src/lease_watchdog.py examples/queue.example.json --write  # atomic persist + .bak
```

Jedes Modul ist klein, deterministisch und scheitert laut: Ein Mechanismus, der nicht beweisen kann, was er getan hat, sagt es, statt zu so tun als ob.

## Entwurfsregeln

1. **Produzent ≠ Verifizierer ≠ Entscheider.** Niemand genehmigt seine eigene Arbeit.
2. **Zuerst die mechanischen Tore, dann das Urteil.** Zählungen, Eindeutigkeit und Pflichtfelder prüft der Code vor jeder Meinung.
3. **Nie eine Behauptung vortäuschen.** Wenn ein Schritt assistiert oder manuell war, sagt es der Eintrag.
4. **Idempotente Abschlüsse.** Einen Abschluss zweimal auszuführen ändert beim zweiten Mal nichts.
5. **Zwischenstände nur mit Beleg löschen**, wo das Endergebnis lebt. Im Zweifel behalten.
6. **Die bewiesene Stufe erklären.** Gekoppelt, wacht auf, beansprucht, liefert und verifiziert sind fünf verschiedene Behauptungen.

## Zustand

Ehrlicher Zustand: **in Beobachtung, nicht perfekt.** Diese Mechanismen laufen in Produktion und haben echte Verifikationen automatisch geschlossen, aber eine saubere Ende-zu-Ende-Sonde (aufwachen → beanspruchen → liefern → verifizieren, ohne menschlichen Prompt dazwischen) bleibt die Messlatte, um einen Agenten vollständig automatisch zu nennen.

## Verwandte Projekte

- Begleitender MCP-Server für Missionen, Tore und Belege:
  https://github.com/iglm/gembridge-companion
- Das Architekturdokument des Agenten-Betriebssystems lebt in jenem
  Begleit-Repository, in `docs/agent-operating-system.md`.

## 🔀 Arbeitsabläufe

Drei Diagramme, um das Repository zu lesen, ohne den Code zu öffnen: welcher Baustein was überwacht, wie eine gesunde Mission voranschreitet und welches Tor eine Lieferung von einem gültigen Abschluss trennt.

### 1. Architektur

```mermaid
flowchart TB
  A["Mission beansprucht"] --> B["lease_watchdog: Lease und Heartbeat"]
  A --> C["Anti-Stillstand-Protokoll"]
  B --> D["Begrenzte Wiederankündigung und sichtbare Blockade"]
  A --> E["Produzentenbericht mit Belegen"]
  E --> F["verdict_registrar: signiertes Urteil"]
  F --> G["Idempotenter Abschluss"]
  G --> H["ram_cleanup: Zwischenstände nur mit Manifest"]
```

### 2. Arbeitsablauf / schrittweise Nutzung

```mermaid
flowchart LR
  A["1. Mission beanspruchen"] --> B["2. Heartbeat während der Arbeit erneuern"]
  B --> C["3. Bericht im Workspace liefern"]
  C --> D["4. Ein anderer Verifizierer gibt ein Urteil ab"]
  D --> E["5. Der Registrar schließt genau einmal"]
  E --> F["6. Zwischenstände mit Manifest aufräumen"]
```

### 3. Verifikation und Qualität

```mermaid
flowchart TB
  A["Produzent erklärt fertig"] --> B{"Signiert ein anderer Agent das Urteil?"}
  B -->|Nein| C["Selbstverifikation abgelehnt"]
  C --> A
  B -->|Ja| D["Mechanische Tore: Format, Zählungen, Felder"]
  D --> E{"Ausreichende Belege und ohne Konflikte?"}
  E -->|Ja| F["Gültiger, idempotenter Abschluss"]
  E -->|Nein| G["Ablehnung mit Grund und Korrektur"]
  G --> A
```

<!-- donaciones-lucas-mateo -->
## Dieses Projekt unterstützen

Dieses Projekt ist unter seiner Lizenz kostenlos und Open Source und wird es bleiben. Wenn Sie es nützlich finden und die Arbeit von Lucas Mateo Tabares Franco unterstützen möchten, können Sie freiwillig spenden. Spenden ist keine Voraussetzung für die Nutzung, kauft keine Funktionen oder Unterstützung und ändert die Lizenz nicht.

- **Binance Pay ID (Binance UID):** `73300140`

<details>
<summary>Spende in Kryptowährungen</summary>

- **USDT (Netzwerk BEP20 / BNB Smart Chain):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (Bitcoin-Netzwerk):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (Tron- / TRC20-Netzwerk; Mindesteinzahlung >0.99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Verwenden Sie nur das für jeden Vermögenswert angezeigte Netzwerk; Senden über ein anderes Netzwerk kann zum Verlust der Mittel führen.
</details>

## Lizenz

MIT. Siehe [LICENSE](LICENSE).

## Sicherheitshärtung (1.1.0)
- Daten ohne Zeitzone, ungültige Wiederankündigungs-Zählungen und fehlende Missions-Kennungen scheitern laut.
- Ein Urteil schließt nur als genau eine verankerte `verdict:`-Zeile; zitierte oder widersprüchliche Urteile schließen nie. Die Ablehnung der Selbstverifikation ist idempotent.
- Die Aufräumung verweigert symbolische Links, die Wurzel des Dateisystems und das Home-Verzeichnis, prüft geschützte Muster gegen den echten Pfad und macht vor dem Löschen ein fsync der Manifest-Absicht.

---

*Abschluss (Revision 2026-12-13): aktiv und vom Haus gepflegt. Nutzung: dem Schnellstart folgen; die Bausteine werden isoliert getestet, bevor sie an ein echtes Multi-Agenten-System angeschlossen werden. Keine Schlüssel, Token oder privaten Daten in diesem README; Geheimnisse leben außerhalb des Repositorys im sicheren Tresor. Autor: Lucas Mateo Tabares Franco.*
