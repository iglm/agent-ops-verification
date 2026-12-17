<p align="center"><a href="README.md">Español</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">中文简体</a> · <a href="README.pt.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.ru.md">Русский</a> · <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><img src="assets/readme-hero.svg" alt="Agent Ops Verification — Lucas Mateo Tabares Franco" width="100%"></p>

<p align="center">[![License: MIT](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE) [![CI](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml/badge.svg)](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-0f3d24?style=flat-square&logo=python&logoColor=white)](https://github.com/iglm/agent-ops-verification) [![Last commit](https://img.shields.io/github/last-commit/iglm/agent-ops-verification?style=flat-square&color=f59e0b)](https://github.com/iglm/agent-ops-verification/commits) [![Author](https://img.shields.io/badge/author-Lucas%20Mateo%20Tabares%20Franco-7c4a12?style=flat-square)](https://lucasmateo.cloud)</p>

<p align="center"><strong>Français</strong> · <a href="https://lucasmateo.cloud">lucasmateo.cloud</a> · <a href="https://github.com/iglm">Profil de Lucas Mateo Tabares Franco</a></p>

# Agent Ops Verification

Watchdogs, leases, verdicts signés et motifs anti-blocage pour les systèmes multi-agents qui doivent déclarer leur état avec des preuves : **appairé ≠ se réveille ≠ revendique ≠ livre ≠ vérifié**.

## Architecture en un coup d'œil

```mermaid
flowchart LR
  A["📥 Mission revendiquée"] --> B["⏱️ Lease + heartbeat"]
  B -->|expire| C["🔔 Réannonce ≤3"]
  C --> D["⛔ Blocage visible"]
  B --> E["📄 Rapport dans le workspace"]
  E --> F["🧑‍⚖️ Vérificateur distinct"]
  F -->|verdict signé| G["✅ Clôture idempotente"]
  F -->|rejet| H["↩️ Correction"]
```

## Ce qui est inclus

| Pièce | Garantie |
|---|---|
| `lease_watchdog.py` | Expiration visible, au plus 3 réannonces et blocage déclaré |
| `verdict_registrar.py` | Seul un verdict signé clôt ; producteur ≠ vérificateur |
| `ram_cleanup.py` | Intermédiaires retirés seulement avec manifeste et destination finale |
| Protocole anti-blocage | Heartbeat, TTL selon la taille, checkpoints et fencing |

## Le problème

Les systèmes multi-agents échouent en silence. Un agent revendique une tâche, son tour se termine, personne ne le remarque pendant des heures et la file dit toujours « en cours ». On assigne un vérificateur qui ne se réveille jamais. Les dossiers intermédiaires s'accumulent pour toujours. On annonce « connecté » alors que seul l'appairage a été prouvé : appairé ≠ se réveille ≠ revendique ≠ livre ≠ vérifié.

Ce dépôt empaquette les mécanismes qui ont corrigé ces défaillances dans un vrai système d'agents en production, généralisés avec des exemples synthétiques. Aucune infrastructure privée, aucun identifiant ni donnée de client n'y figure.

## Les pièces

| Pièce | Ce qu'elle fait |
|---|---|
| `src/lease_watchdog.py` | Les leases expirés sont réannoncés au plus 3 fois ; ensuite la mission est déclarée bloquée, de façon visible. Jamais coincée en silence. |
| `src/verdict_registrar.py` | Un fichier de verdict de vérification signé clôt une mission de façon automatique et idempotente, en citant le chemin du verdict et son SHA-256. Les verdicts rejetés ne clôturent jamais. Le producteur ne peut jamais vérifier son propre travail. |
| `src/ram_cleanup.py` | Les dossiers de travail intermédiaires sont supprimés automatiquement quand une mission est complète et vérifiée, avec un manifeste qui consigne ce qui a été supprimé et où vit le résultat final. Comme la RAM : libérée après usage. |
| `docs/anti-stall-protocol.md` | Heartbeats, TTL selon la taille de la tâche, checkpoints, fencing contre les livraisons zombies, vérificateur distinct. |
| `docs/mission-contract-template.md` | Un contrat de mission avec condition d'arrêt objective, livrables et preuves. |
| `docs/pre-delivery-checklist.md` | Liste anti-erreurs avant de livrer quoi que ce soit. |
| `docs/harvested-guides.md` | Guides de terrain récoltés de défaillances réelles : diagnostic de connecteurs depuis les journaux, sondes de persistance, réannonce de leases expirés, rapports de serveur avec verdict, prompts de réparation déclarés, audits de défaillances de systèmes d'agents. |

## Démarrage rapide

Bibliothèque standard seulement, Python 3.10+.

```bash
python3 tests/test_agent_ops.py && python3 tests/test_adversarial.py
python3 examples/demo.py
python3 src/lease_watchdog.py examples/queue.example.json          # dry-run, writes nothing
python3 src/lease_watchdog.py examples/queue.example.json --write  # atomic persist + .bak
```

Chaque module est petit, déterministe et échoue à voix haute : un mécanisme qui ne peut pas prouver ce qu'il a fait le dit, au lieu de faire semblant.

## Règles de conception

1. **Producteur ≠ vérificateur ≠ décideur.** Personne n'approuve son propre travail.
2. **D'abord les portes mécaniques, ensuite le jugement.** Les comptes, l'unicité et les champs requis sont vérifiés par le code avant toute opinion.
3. **Ne jamais feindre une affirmation.** Si une étape a été assistée ou manuelle, l'enregistrement le dit.
4. **Clôtures idempotentes.** Lancer une clôture deux fois ne change rien la deuxième fois.
5. **Supprimer les intermédiaires seulement avec la preuve** de l'endroit où vit le résultat final. En cas de doute, conserver.
6. **Déclarer l'étape prouvée.** Appairé, se réveille, revendique, livre et vérifié sont cinq affirmations distinctes.

## État

État honnête : **en observation, pas parfait.** Ces mécanismes tournent en production et ont clos de vraies vérifications de façon automatique, mais une sonde propre de bout en bout (se réveille → revendique → livre → vérifie, sans aucun prompt humain au milieu) reste l'étalon pour qualifier un agent de totalement automatique.

## Projets liés

- Serveur MCP compagnon pour les missions, les portes et les preuves :
  https://github.com/iglm/gembridge-companion
- Le document d'architecture du système d'exploitation d'agents vit dans ce
  dépôt compagnon, dans `docs/agent-operating-system.md`.

## 🔀 Flux de travail

Trois diagrammes pour lire le dépôt sans ouvrir le code : quelle pièce surveille quoi, comment avance une mission saine et quelle porte sépare une livraison d'une clôture valide.

### 1. Architecture

```mermaid
flowchart TB
  A["Mission revendiquée"] --> B["lease_watchdog : lease et heartbeat"]
  A --> C["Protocole anti-blocage"]
  B --> D["Réannonce limitée et blocage visible"]
  A --> E["Rapport du producteur avec preuves"]
  E --> F["verdict_registrar : verdict signé"]
  F --> G["Clôture idempotente"]
  G --> H["ram_cleanup : intermédiaires seulement avec manifeste"]
```

### 2. Flux de travail / usage pas à pas

```mermaid
flowchart LR
  A["1. Revendiquer la mission"] --> B["2. Renouveler le heartbeat pendant le travail"]
  B --> C["3. Livrer le rapport dans le workspace"]
  C --> D["4. Un vérificateur distinct émet un verdict"]
  D --> E["5. Le registraire clôt une seule fois"]
  E --> F["6. Nettoyer les intermédiaires avec manifeste"]
```

### 3. Vérification et qualité

```mermaid
flowchart TB
  A["Le producteur déclare terminé"] --> B{"Le verdict est-il signé par un autre agent ?"}
  B -->|Non| C["Auto-vérification rejetée"]
  C --> A
  B -->|Oui| D["Portes mécaniques : format, comptes, champs"]
  D --> E{"Preuves suffisantes et sans conflits ?"}
  E -->|Oui| F["Clôture valide et idempotente"]
  E -->|Non| G["Rejet avec motif et correction"]
  G --> A
```

<!-- donaciones-lucas-mateo -->
## Soutenir ce projet

Ce projet est gratuit et open source sous sa licence, et il le restera. Si vous le trouvez utile et souhaitez soutenir le travail de Lucas Mateo Tabares Franco, vous pouvez faire un don volontaire. Donner n'est pas requis pour l'utiliser, n'achète ni fonctions ni support et ne change pas la licence.

- **ID Binance Pay (UID Binance) :** `73300140`

<details>
<summary>Don en cryptomonnaies</summary>

- **USDT (réseau BEP20 / BNB Smart Chain) :** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (réseau Bitcoin) :** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (réseau Tron / TRC20 ; dépôt minimum >0.99 TRX) :** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Utilisez uniquement le réseau indiqué pour chaque actif ; envoyer sur un autre réseau peut entraîner la perte des fonds.
</details>

## Licence

MIT. Voir [LICENSE](LICENSE).

## Durcissement de sécurité (1.1.0)
- Les dates sans fuseau horaire, les comptes de réannonce invalides et les identifiants de mission absents échouent à voix haute.
- Un verdict ne clôt que sous la forme d'exactement une ligne ancrée `verdict:` ; les verdicts cités ou en conflit ne clôturent jamais. Le rejet de l'auto-vérification est idempotent.
- Le nettoyage refuse les liens symboliques, la racine du système de fichiers et le répertoire personnel, vérifie les motifs protégés contre le chemin réel et fait un fsync de l'intention du manifeste avant de supprimer.

---

*Clôture (révision 2026-12-13) : actif et maintenu par la maison. Usage : suivre le Démarrage rapide ; les pièces sont testées isolément avant d'être connectées à un vrai système multi-agent. Aucune clé, aucun jeton ni donnée privée dans ce README ; les secrets vivent hors du dépôt, dans le coffre sécurisé. Auteur : Lucas Mateo Tabares Franco.*
