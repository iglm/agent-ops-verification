<p align="center"><a href="README.md">Español</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">中文简体</a> · <a href="README.pt.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.ru.md">Русский</a> · <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><img src="assets/readme-hero.svg" alt="Agent Ops Verification — Lucas Mateo Tabares Franco" width="100%"></p>

<p align="center">[![License: MIT](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE) [![CI](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml/badge.svg)](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-0f3d24?style=flat-square&logo=python&logoColor=white)](https://github.com/iglm/agent-ops-verification) [![Last commit](https://img.shields.io/github/last-commit/iglm/agent-ops-verification?style=flat-square&color=f59e0b)](https://github.com/iglm/agent-ops-verification/commits) [![Author](https://img.shields.io/badge/author-Lucas%20Mateo%20Tabares%20Franco-7c4a12?style=flat-square)](https://lucasmateo.cloud)</p>

<p align="center"><strong>日本語</strong> · <a href="https://lucasmateo.cloud">lucasmateo.cloud</a> · <a href="https://github.com/iglm">Lucas Mateo Tabares Franco のプロフィール</a></p>

# Agent Ops Verification

証拠をもって自身の状態を宣言しなければならないマルチエージェントシステムのための、ウォッチドッグ、リース、署名付き判定、そして停滞防止パターン：**ペアリング済み ≠ 起床 ≠ 請求 ≠ 納品 ≠ 検証済み**。

## アーキテクチャの概要

```mermaid
flowchart LR
  A["📥 ミッション請求済み"] --> B["⏱️ リース + ハートビート"]
  B -->|期限切れ| C["🔔 再通知 ≤3"]
  C --> D["⛔ 目に見えるブロック"]
  B --> E["📄 ワークスペースのレポート"]
  E --> F["🧑‍⚖️ 別の検証者"]
  F -->|署名付き判定| G["✅ 冪等なクローズ"]
  F -->|却下| H["↩️ 修正"]
```

## 含まれるもの

| 部品 | 保証 |
|---|---|
| `lease_watchdog.py` | 目に見える期限切れ、最大3回の再通知、宣言されたブロック |
| `verdict_registrar.py` | 署名付き判定だけがクローズする。生産者 ≠ 検証者 |
| `ram_cleanup.py` | 中間物はマニフェストと最終的な行き先がある場合にのみ除去 |
| 停滞防止プロトコル | ハートビート、サイズ別TTL、チェックポイント、フェンシング |

## 問題

マルチエージェントシステムは静かに失敗します。エージェントがタスクを請求し、そのターンが終わり、何時間も誰も気づかず、キューは「進行中」と言い続けます。決して起きない検証者が割り当てられます。中間フォルダは永遠に積み上がります。ペアリングしか証明されていないのに「接続済み」と発表されます：ペアリング済み ≠ 起床 ≠ 請求 ≠ 納品 ≠ 検証済み。

このリポジトリは、実稼働中の本物のエージェントシステムでそれらの故障を直した仕組みを、合成例で一般化してパッケージ化したものです。プライベートなインフラ、認証情報、顧客データは含まれていません。

## 部品

| 部品 | 役割 |
|---|---|
| `src/lease_watchdog.py` | 期限切れのリースは最大3回まで再通知され、その後ミッションは目に見える形でブロックと宣言されます。静かに詰まることは決してありません。 |
| `src/verdict_registrar.py` | 署名付き検証判定ファイルが、判定のパスとそのSHA-256を引用して、ミッションを自動的かつ冪等にクローズします。却下された判定は決してクローズしません。生産者が自分の仕事を検証することは決してできません。 |
| `src/ram_cleanup.py` | ミッションが完了し検証されると、中間の作業フォルダは自動的に削除され、何が削除され最終結果がどこにあるかを記録するマニフェストが残ります。RAMのように：使用後に解放されます。 |
| `docs/anti-stall-protocol.md` | ハートビート、タスクサイズ別TTL、チェックポイント、ゾンビ納品に対するフェンシング、別の検証者。 |
| `docs/mission-contract-template.md` | 客観的な停止条件、成果物、証拠を備えたミッション契約。 |
| `docs/pre-delivery-checklist.md` | 何かを納品する前のエラー防止チェックリスト。 |
| `docs/harvested-guides.md` | 実際の故障から収穫した現場ガイド：ログからのコネクタ診断、永続性プローブ、期限切れリースの再通知、判定付きサーバーレポート、宣言済み修復プロンプト、エージェントシステム故障監査。 |

## クイックスタート

標準ライブラリのみ、Python 3.10+。

```bash
python3 tests/test_agent_ops.py && python3 tests/test_adversarial.py
python3 examples/demo.py
python3 src/lease_watchdog.py examples/queue.example.json          # dry-run, writes nothing
python3 src/lease_watchdog.py examples/queue.example.json --write  # atomic persist + .bak
```

各モジュールは小さく、決定的で、大きな声で失敗します：自分が何をしたか証明できない仕組みは、ふりをする代わりにそう言います。

## 設計ルール

1. **生産者 ≠ 検証者 ≠ 決定者。** 誰も自分の仕事を承認しません。
2. **まず機械的なゲート、次に判断。** 件数、一意性、必須フィールドは、どんな意見よりも先にコードがチェックします。
3. **主張を決して偽らない。** ステップが補助されたものや手作業だった場合、記録はそう言います。
4. **冪等なクローズ。** クローズを2回実行しても、2回目は何も変わりません。
5. **中間物の削除は証拠がある場合のみ**——最終結果がどこにあるかの証拠です。迷ったら保持します。
6. **証明された段階を宣言する。** ペアリング済み、起床、請求、納品、検証済みは5つの異なる主張です。

## 状態

正直な状態：**観察中であり、完璧ではありません。** これらの仕組みは本番で動いており、実際の検証を自動でクローズしてきましたが、クリーンなエンドツーエンドのプローブ（起床 → 請求 → 納品 → 検証、間に人間のプロンプトなし）は、エージェントを完全に自動と呼ぶための基準であり続けます。

## 関連プロジェクト

- ミッション、ゲート、証拠のための相棒MCPサーバー：
  https://github.com/iglm/gembridge-companion
- エージェントオペレーティングシステムのアーキテクチャ文書は、その相棒リポジトリの
  `docs/agent-operating-system.md` にあります。

## 🔀 ワークフロー

コードを開かずにリポジトリを読むための3つの図：どの部品が何を見張るか、健全なミッションがどう進むか、どのゲートが納品と有効なクローズを分けるか。

### 1. アーキテクチャ

```mermaid
flowchart TB
  A["ミッション請求済み"] --> B["lease_watchdog：リースとハートビート"]
  A --> C["停滞防止プロトコル"]
  B --> D["制限付き再通知と目に見えるブロック"]
  A --> E["証拠付きの生産者レポート"]
  E --> F["verdict_registrar：署名付き判定"]
  F --> G["冪等なクローズ"]
  G --> H["ram_cleanup：中間物はマニフェストがある場合のみ"]
```

### 2. ワークフロー / ステップバイステップの使用

```mermaid
flowchart LR
  A["1. ミッションを請求する"] --> B["2. 作業中ハートビートを更新する"]
  B --> C["3. ワークスペースにレポートを納品する"]
  C --> D["4. 別の検証者が判定を出す"]
  D --> E["5. 登録係が一度だけクローズする"]
  E --> F["6. マニフェスト付きで中間物を掃除する"]
```

### 3. 検証と品質

```mermaid
flowchart TB
  A["生産者が完了を宣言"] --> B{"判定に署名するのは別のエージェントか？"}
  B -->|いいえ| C["自己検証は却下"]
  C --> A
  B -->|はい| D["機械的なゲート：形式、件数、フィールド"]
  D --> E{"証拠は十分で矛盾はないか？"}
  E -->|はい| F["有効で冪等なクローズ"]
  E -->|いいえ| G["理由付きの却下と修正"]
  G --> A
```

<!-- donaciones-lucas-mateo -->
## このプロジェクトを支援する

このプロジェクトはそのライセンスの下で無料かつオープンソースであり、今後もそうあり続けます。役に立つと感じ、Lucas Mateo Tabares Franco の仕事を支援したい場合は、任意の寄付ができます。寄付は使用の条件ではなく、機能やサポートを買うものでもなく、ライセンスを変更するものでもありません。

- **Binance Pay ID（Binance UID）：** `73300140`

<details>
<summary>暗号資産での寄付</summary>

- **USDT（BEP20 / BNB Smart Chain ネットワーク）：** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC（Bitcoin ネットワーク）：** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX（Tron / TRC20 ネットワーク；最低入金 >0.99 TRX）：** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

各資産に示されたネットワークのみを使用してください。別のネットワークで送ると資金を失う可能性があります。
</details>

## ライセンス

MIT。[LICENSE](LICENSE) を参照してください。

## セキュリティ強化（1.1.0）
- タイムゾーンのない日時、無効な再通知件数、欠落したミッション識別子は大きな声で失敗します。
- 判定は、ちょうど1行のアンカー付き `verdict:` 行としてのみクローズします。引用された判定や矛盾する判定は決してクローズしません。自己検証の拒否は冪等です。
- クリーンアップはシンボリックリンク、ファイルシステムのルート、ホームディレクトリを拒否し、保護パターンを実際のパスに対してチェックし、削除前にマニフェストの意図を fsync します。

---

*結び（2026-12-13 改訂）：アクティブで、家により保守されています。使い方：クイックスタートに従ってください。部品は本物のマルチエージェントシステムに接続する前に単体でテストされます。この README にキー、トークン、プライベートデータはありません。秘密はリポジトリの外、安全な保管庫にあります。著者：Lucas Mateo Tabares Franco。*
