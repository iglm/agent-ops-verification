<p align="center"><a href="README.md">Español</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">中文简体</a> · <a href="README.pt.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.ru.md">Русский</a> · <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><img src="assets/readme-hero.svg" alt="Agent Ops Verification — Lucas Mateo Tabares Franco" width="100%"></p>

<p align="center">[![License: MIT](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE) [![CI](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml/badge.svg)](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-0f3d24?style=flat-square&logo=python&logoColor=white)](https://github.com/iglm/agent-ops-verification) [![Last commit](https://img.shields.io/github/last-commit/iglm/agent-ops-verification?style=flat-square&color=f59e0b)](https://github.com/iglm/agent-ops-verification/commits) [![Author](https://img.shields.io/badge/author-Lucas%20Mateo%20Tabares%20Franco-7c4a12?style=flat-square)](https://lucasmateo.cloud)</p>

<p align="center"><strong>Português</strong> · <a href="https://lucasmateo.cloud">lucasmateo.cloud</a> · <a href="https://github.com/iglm">Perfil de Lucas Mateo Tabares Franco</a></p>

# Agent Ops Verification

Watchdogs, leases, veredictos assinados e padrões anti-travamento para sistemas multiagentes que devem declarar seu estado com evidências: **emparelhado ≠ acorda ≠ reivindica ≠ entrega ≠ verificado**.

## Arquitetura num olhar

```mermaid
flowchart LR
  A["📥 Missão reivindicada"] --> B["⏱️ Lease + heartbeat"]
  B -->|vence| C["🔔 Reanúncio ≤3"]
  C --> D["⛔ Bloqueio visível"]
  B --> E["📄 Relatório no workspace"]
  E --> F["🧑‍⚖️ Verificador distinto"]
  F -->|veredicto assinado| G["✅ Fechamento idempotente"]
  F -->|rejeição| H["↩️ Correção"]
```

## O que inclui

| Peça | Garantia |
|---|---|
| `lease_watchdog.py` | Vencimento visível, no máximo 3 reanúncios e bloqueio declarado |
| `verdict_registrar.py` | Só fecha um veredicto assinado; produtor ≠ verificador |
| `ram_cleanup.py` | Intermediários fora só com manifesto e destino final |
| Protocolo anti-travamento | Heartbeat, TTL por tamanho, checkpoints e fencing |

## O problema

Os sistemas multiagentes falham em silêncio. Um agente reivindica uma tarefa, seu turno termina, ninguém percebe por horas e a fila continua dizendo «em andamento». Atribui-se um verificador que nunca acorda. As pastas intermediárias se acumulam para sempre. Anuncia-se «conectado» quando só se provou o emparelhamento: emparelhado ≠ acorda ≠ reivindica ≠ entrega ≠ verificado.

Este repositório empacota os mecanismos que corrigiram essas falhas num sistema de agentes real em produção, generalizados com exemplos sintéticos. Não se inclui infraestrutura privada, credenciais nem dados de clientes.

## As peças

| Peça | O que faz |
|---|---|
| `src/lease_watchdog.py` | Os leases vencidos são reanunciados no máximo 3 vezes; depois a missão é declarada bloqueada, de forma visível. Nunca fica travada em silêncio. |
| `src/verdict_registrar.py` | Um arquivo de veredicto de verificação assinado fecha uma missão de forma automática e idempotente, citando o caminho do veredicto e seu SHA-256. Os veredictos rejeitados nunca fecham. O produtor jamais pode verificar o próprio trabalho. |
| `src/ram_cleanup.py` | As pastas intermediárias de trabalho são apagadas automaticamente quando uma missão está completa e verificada, com um manifesto que registra o que foi apagado e onde vive o resultado final. Como a RAM: libera-se após o uso. |
| `docs/anti-stall-protocol.md` | Heartbeats, TTL por tamanho de tarefa, checkpoints, fencing contra entregas zumbis, verificador distinto. |
| `docs/mission-contract-template.md` | Um contrato de missão com condição objetiva de parada, entregáveis e evidências. |
| `docs/pre-delivery-checklist.md` | Lista anti-erros antes de entregar qualquer coisa. |
| `docs/harvested-guides.md` | Guias de campo colhidos de falhas reais: diagnóstico de conectores a partir de registros, sondas de persistência, reanúncio de leases vencidos, relatórios de servidor com veredicto, prompts de reparação declarados, auditorias de falhas de sistemas de agentes. |

## Início rápido

Só biblioteca padrão, Python 3.10+.

```bash
python3 tests/test_agent_ops.py && python3 tests/test_adversarial.py
python3 examples/demo.py
python3 src/lease_watchdog.py examples/queue.example.json          # dry-run, writes nothing
python3 src/lease_watchdog.py examples/queue.example.json --write  # atomic persist + .bak
```

Cada módulo é pequeno, determinístico e falha em voz alta: um mecanismo que não pode provar o que fez diz isso, em vez de fingir.

## Regras de desenho

1. **Produtor ≠ verificador ≠ decisor.** Ninguém aprova o próprio trabalho.
2. **Primeiro as comportas mecânicas, depois o juízo.** As contagens, a unicidade e os campos requeridos são revisados pelo código antes de qualquer opinião.
3. **Nunca fingir uma afirmação.** Se um passo foi assistido ou manual, o registro o diz.
4. **Fechamentos idempotentes.** Rodar um fechamento duas vezes não muda nada na segunda vez.
5. **Apagar intermediários só com evidência** de onde vive o resultado final. Na dúvida, conservar.
6. **Declarar a etapa provada.** Emparelhado, acorda, reivindica, entrega e verificado são cinco afirmações distintas.

## Estado

Estado honesto: **em observação, não perfeito.** Estes mecanismos rodam em produção e já fecharam verificações reais de forma automática, mas uma sonda limpa de ponta a ponta (acorda → reivindica → entrega → verifica, sem nenhum prompt humano no meio) continua sendo a régua para chamar um agente de totalmente automático.

## Relacionados

- Servidor MCP companheiro para missões, comportas e evidências:
  https://github.com/iglm/gembridge-companion
- O documento de arquitetura do sistema operacional de agentes vive nesse
  repositório companheiro, em `docs/agent-operating-system.md`.

## 🔀 Fluxos de trabalho

Três diagramas para ler o repositório sem abrir o código: que peça vigia o quê, como avança uma missão saudável e que comporta separa uma entrega de um fechamento válido.

### 1. Arquitetura

```mermaid
flowchart TB
  A["Missão reivindicada"] --> B["lease_watchdog: lease e heartbeat"]
  A --> C["Protocolo anti-travamento"]
  B --> D["Reanúncio limitado e bloqueio visível"]
  A --> E["Relatório do produtor com evidências"]
  E --> F["verdict_registrar: veredicto assinado"]
  F --> G["Fechamento idempotente"]
  G --> H["ram_cleanup: intermediários só com manifesto"]
```

### 2. Fluxo de trabalho / uso passo a passo

```mermaid
flowchart LR
  A["1. Reivindicar a missão"] --> B["2. Renovar o heartbeat enquanto se trabalha"]
  B --> C["3. Entregar o relatório no workspace"]
  C --> D["4. Um verificador distinto emite o veredicto"]
  D --> E["5. O registrador fecha uma única vez"]
  E --> F["6. Limpar intermediários com manifesto"]
```

### 3. Verificação e qualidade

```mermaid
flowchart TB
  A["Produtor declara terminado"] --> B{"O veredicto é assinado por outro agente?"}
  B -->|Não| C["Autoverificação rejeitada"]
  C --> A
  B -->|Sim| D["Comportas mecânicas: formato, contagens, campos"]
  D --> E{"Evidência suficiente e sem conflitos?"}
  E -->|Sim| F["Fechamento válido e idempotente"]
  E -->|Não| G["Rejeição com motivo e correção"]
  G --> A
```

<!-- donaciones-lucas-mateo -->
## Apoie este projeto

Este projeto é gratuito e de código aberto sob a sua licença, e assim continuará. Se você o achar útil e quiser apoiar o trabalho de Lucas Mateo Tabares Franco, pode fazer uma doação voluntária. Doar não é requisito para usá-lo, não compra funções nem suporte e não muda a licença.

- **ID do Binance Pay (UID da Binance):** `73300140`

<details>
<summary>Doação em criptomoedas</summary>

- **USDT (rede BEP20 / BNB Smart Chain):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC (rede Bitcoin):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX (rede Tron / TRC20; depósito mínimo >0.99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

Use apenas a rede indicada para cada ativo; enviar por outra rede pode causar a perda dos fundos.
</details>

## Licença

MIT. Veja [LICENSE](LICENSE).

## Endurecimento de segurança (1.1.0)
- As datas sem fuso horário, as contagens de reanúncio inválidas e os identificadores de missão ausentes falham em voz alta.
- Um veredicto fecha só como exatamente uma linha ancorada `verdict:`; os veredictos citados ou em conflito nunca fecham. A rejeição da autoverificação é idempotente.
- A limpeza recusa links simbólicos, a raiz do sistema de arquivos e o diretório pessoal, revisa os padrões protegidos contra o caminho real e faz fsync da intenção do manifesto antes de apagar.

---

*Fechamento (revisão 2026-12-13): ativo e em manutenção pela casa. Uso: seguir o Início rápido; as peças são testadas isoladas antes de conectá-las a um sistema multiagente real. Sem chaves, tokens nem dados privados neste README; os segredos vivem fora do repositório, no cofre seguro. Autor: Lucas Mateo Tabares Franco.*
