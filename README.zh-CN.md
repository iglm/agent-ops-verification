<p align="center"><a href="README.md">Español</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">中文简体</a> · <a href="README.pt.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.ru.md">Русский</a> · <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><img src="assets/readme-hero.svg" alt="Agent Ops Verification — Lucas Mateo Tabares Franco" width="100%"></p>

<p align="center">[![License: MIT](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE) [![CI](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml/badge.svg)](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-0f3d24?style=flat-square&logo=python&logoColor=white)](https://github.com/iglm/agent-ops-verification) [![Last commit](https://img.shields.io/github/last-commit/iglm/agent-ops-verification?style=flat-square&color=f59e0b)](https://github.com/iglm/agent-ops-verification/commits) [![Author](https://img.shields.io/badge/author-Lucas%20Mateo%20Tabares%20Franco-7c4a12?style=flat-square)](https://lucasmateo.cloud)</p>

<p align="center"><strong>中文简体</strong> · <a href="https://lucasmateo.cloud">lucasmateo.cloud</a> · <a href="https://github.com/iglm">Lucas Mateo Tabares Franco 的个人主页</a></p>

# Agent Ops Verification

为必须以证据声明自身状态的多智能体系统准备的看门狗（watchdog）、租约（lease）、签名裁决和防停滞模式：**已配对 ≠ 已唤醒 ≠ 已认领 ≠ 已交付 ≠ 已验证**。

## 架构一览

```mermaid
flowchart LR
  A["📥 任务已认领"] --> B["⏱️ 租约 + 心跳"]
  B -->|到期| C["🔔 重新公告 ≤3"]
  C --> D["⛔ 可见的阻塞"]
  B --> E["📄 工作区中的报告"]
  E --> F["🧑‍⚖️ 不同的验证者"]
  F -->|签名裁决| G["✅ 幂等关闭"]
  F -->|拒绝| H["↩️ 修正"]
```

## 包含内容

| 组件 | 保证 |
|---|---|
| `lease_watchdog.py` | 到期可见，最多 3 次重新公告，并声明阻塞 |
| `verdict_registrar.py` | 只有签名裁决才能关闭；生产者 ≠ 验证者 |
| `ram_cleanup.py` | 中间文件仅在有清单和最终去向时才移除 |
| 防停滞协议 | 心跳、按大小设定的 TTL、检查点和隔离（fencing） |

## 问题

多智能体系统会悄无声息地失败。一个智能体认领了任务，它的回合结束了，几个小时没人察觉，队列仍然显示「进行中」。指派了验证者，它却从不唤醒。中间文件夹永远堆积。只证明了配对，却宣布「已连接」：已配对 ≠ 已唤醒 ≠ 已认领 ≠ 已交付 ≠ 已验证。

本仓库把在一个真实生产智能体系统中修复了这些故障的机制打包起来，并用合成示例加以泛化。不包含私有基础设施、凭据或客户数据。

## 组件

| 组件 | 作用 |
|---|---|
| `src/lease_watchdog.py` | 过期的租约最多重新公告 3 次；之后任务被公开宣布为阻塞。绝不悄无声息地卡住。 |
| `src/verdict_registrar.py` | 一份签名的验证裁决文件会自动且幂等地关闭任务，并引用裁决路径及其 SHA-256。被拒绝的裁决永远不会关闭任务。生产者永远不能验证自己的工作。 |
| `src/ram_cleanup.py` | 当任务完成并通过验证后，中间工作文件夹会被自动删除，并留下一份清单，记录删除了什么以及最终结果存放在哪里。就像 RAM：用后释放。 |
| `docs/anti-stall-protocol.md` | 心跳、按任务大小设定的 TTL、检查点、针对僵尸交付的隔离、不同的验证者。 |
| `docs/mission-contract-template.md` | 一份带有客观停止条件、交付物和证据的任务契约。 |
| `docs/pre-delivery-checklist.md` | 交付任何东西之前的防错清单。 |
| `docs/harvested-guides.md` | 从真实故障中收获的现场指南：从日志诊断连接器、持久性探针、过期租约的重新公告、带裁决的服务器报告、声明式修复提示词、智能体系统故障审计。 |

## 快速开始

仅使用标准库，Python 3.10+。

```bash
python3 tests/test_agent_ops.py && python3 tests/test_adversarial.py
python3 examples/demo.py
python3 src/lease_watchdog.py examples/queue.example.json          # dry-run, writes nothing
python3 src/lease_watchdog.py examples/queue.example.json --write  # atomic persist + .bak
```

每个模块都很小、确定性强，并且大声失败：一个无法证明自己做了什么的机制会直说，而不是假装。

## 设计规则

1. **生产者 ≠ 验证者 ≠ 决策者。** 没人批准自己的工作。
2. **先机械关卡，后判断。** 计数、唯一性和必填字段先由代码检查，然后才轮到任何意见。
3. **绝不伪造声明。** 如果某一步是受协助的或手动的，记录会如实说明。
4. **幂等关闭。** 关闭运行两次，第二次什么也不改变。
5. **仅凭证据删除中间文件**——要有最终结果存放位置的证据。拿不准时，保留。
6. **声明已证明的阶段。** 已配对、已唤醒、已认领、已交付和已验证是五种不同的声明。

## 状态

诚实的状态：**观察中，并不完美。** 这些机制在生产环境运行，并已自动关闭过真实的验证，但一次干净的端到端探针（唤醒 → 认领 → 交付 → 验证，中间没有任何人类提示）仍然是称一个智能体为完全自动的标准。

## 相关项目

- 用于任务、关卡和证据的配套 MCP 服务器：
  https://github.com/iglm/gembridge-companion
- 智能体操作系统的架构文档位于该配套仓库的
  `docs/agent-operating-system.md`。

## 🔀 工作流

三张图，无需打开代码即可读懂本仓库：哪个组件盯着什么、一个健康的任务如何推进、哪道关卡把交付与有效关闭区分开。

### 1. 架构

```mermaid
flowchart TB
  A["任务已认领"] --> B["lease_watchdog：租约与心跳"]
  A --> C["防停滞协议"]
  B --> D["有限的重新公告与可见的阻塞"]
  A --> E["生产者带证据的报告"]
  E --> F["verdict_registrar：签名裁决"]
  F --> G["幂等关闭"]
  G --> H["ram_cleanup：中间文件仅凭清单"]
```

### 2. 工作流 / 分步使用

```mermaid
flowchart LR
  A["1. 认领任务"] --> B["2. 工作期间续期心跳"]
  B --> C["3. 在工作区交付报告"]
  C --> D["4. 一位不同的验证者发出裁决"]
  D --> E["5. 登记器只关闭一次"]
  E --> F["6. 凭清单清理中间文件"]
```

### 3. 验证与质量

```mermaid
flowchart TB
  A["生产者宣布完成"] --> B{"裁决由另一个智能体签署吗？"}
  B -->|否| C["自我验证被拒绝"]
  C --> A
  B -->|是| D["机械关卡：格式、计数、字段"]
  D --> E{"证据充分且无冲突吗？"}
  E -->|是| F["有效且幂等的关闭"]
  E -->|否| G["带理由的拒绝与修正"]
  G --> A
```

<!-- donaciones-lucas-mateo -->
## 支持本项目

本项目在其许可证下免费且开源，并将一直如此。如果你觉得它有用，并想支持 Lucas Mateo Tabares Franco 的工作，可以自愿捐赠。捐赠不是使用它的前提，不购买功能或支持，也不改变许可证。

- **Binance Pay ID（Binance UID）：** `73300140`

<details>
<summary>加密货币捐赠</summary>

- **USDT（BEP20 / BNB Smart Chain 网络）：** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC（Bitcoin 网络）：** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX（Tron / TRC20 网络；最低存款 >0.99 TRX）：** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

请只使用每个资产所示的网络；通过其他网络发送可能导致资金损失。
</details>

## 许可证

MIT。见 [LICENSE](LICENSE)。

## 安全加固（1.1.0）
- 无时区的日期、无效的重新公告计数和缺失的任务标识符都会大声失败。
- 裁决只有作为恰好一行锚定的 `verdict:` 时才能关闭；被引用或相互冲突的裁决永远不会关闭。拒绝自我验证是幂等的。
- 清理会拒绝符号链接、文件系统根目录和主目录，针对真实路径检查受保护模式，并在删除前对清单意图做 fsync。

---

*结语（2026-12-13 修订）：活跃并由本家维护。用法：遵循「快速开始」；这些组件在连接到真实多智能体系统之前先隔离测试。本 README 中没有密钥、令牌或私有数据；秘密存放在仓库之外的安全保管库中。作者：Lucas Mateo Tabares Franco。*
