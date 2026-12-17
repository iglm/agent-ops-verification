<p align="center"><a href="README.md">Español</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">中文简体</a> · <a href="README.pt.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.ru.md">Русский</a> · <a href="README.hi.md">हिन्दी</a></p>

<p align="center"><img src="assets/readme-hero.svg" alt="Agent Ops Verification — Lucas Mateo Tabares Franco" width="100%"></p>

<p align="center">[![License: MIT](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE) [![CI](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml/badge.svg)](https://github.com/iglm/agent-ops-verification/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-0f3d24?style=flat-square&logo=python&logoColor=white)](https://github.com/iglm/agent-ops-verification) [![Last commit](https://img.shields.io/github/last-commit/iglm/agent-ops-verification?style=flat-square&color=f59e0b)](https://github.com/iglm/agent-ops-verification/commits) [![Author](https://img.shields.io/badge/author-Lucas%20Mateo%20Tabares%20Franco-7c4a12?style=flat-square)](https://lucasmateo.cloud)</p>

<p align="center"><strong>한국어</strong> · <a href="https://lucasmateo.cloud">lucasmateo.cloud</a> · <a href="https://github.com/iglm">Lucas Mateo Tabares Franco의 프로필</a></p>

# Agent Ops Verification

증거로 자신의 상태를 선언해야 하는 멀티에이전트 시스템을 위한 워치독, 리스(lease), 서명된 판정, 정체 방지 패턴: **페어링됨 ≠ 깨어남 ≠ 청구 ≠ 납품 ≠ 검증됨**.

## 한눈에 보는 아키텍처

```mermaid
flowchart LR
  A["📥 미션 청구됨"] --> B["⏱️ 리스 + 하트비트"]
  B -->|만료| C["🔔 재공지 ≤3"]
  C --> D["⛔ 눈에 보이는 차단"]
  B --> E["📄 워크스페이스의 보고서"]
  E --> F["🧑‍⚖️ 다른 검증자"]
  F -->|서명된 판정| G["✅ 멱등한 종료"]
  F -->|거부| H["↩️ 수정"]
```

## 포함 내용

| 구성 요소 | 보장 |
|---|---|
| `lease_watchdog.py` | 눈에 보이는 만료, 최대 3회 재공지와 선언된 차단 |
| `verdict_registrar.py` | 서명된 판정만이 종료한다; 생산자 ≠ 검증자 |
| `ram_cleanup.py` | 중간 산출물은 매니페스트와 최종 목적지가 있을 때만 제거 |
| 정체 방지 프로토콜 | 하트비트, 크기별 TTL, 체크포인트와 펜싱 |

## 문제

멀티에이전트 시스템은 조용히 실패합니다. 에이전트가 작업을 청구하고, 그 차례가 끝나고, 몇 시간 동안 아무도 눈치채지 못하며, 큐는 계속 «진행 중»이라고 말합니다. 결코 깨어나지 않는 검증자가 배정됩니다. 중간 폴더가 영원히 쌓입니다. 페어링만 증명됐는데 «연결됨»이라고 발표됩니다: 페어링됨 ≠ 깨어남 ≠ 청구 ≠ 납품 ≠ 검증됨.

이 저장소는 실제 운영 중인 에이전트 시스템에서 그 실패들을 고친 메커니즘을 합성 예제로 일반화해 패키징합니다. 비공개 인프라, 자격 증명, 고객 데이터는 포함되어 있지 않습니다.

## 구성 요소

| 구성 요소 | 하는 일 |
|---|---|
| `src/lease_watchdog.py` | 만료된 리스는 최대 3회까지 재공지되며, 그 후 미션은 눈에 보이게 차단으로 선언됩니다. 조용히 막히는 일은 결코 없습니다. |
| `src/verdict_registrar.py` | 서명된 검증 판정 파일이 판정 경로와 그 SHA-256을 인용하며 미션을 자동으로, 멱등하게 종료합니다. 거부된 판정은 결코 종료하지 않습니다. 생산자는 자기 작업을 결코 검증할 수 없습니다. |
| `src/ram_cleanup.py` | 미션이 완료되고 검증되면 중간 작업 폴더가 자동으로 삭제되며, 무엇을 지웠고 최종 결과가 어디에 사는지 기록하는 매니페스트가 남습니다. RAM처럼: 사용 후 해제됩니다. |
| `docs/anti-stall-protocol.md` | 하트비트, 작업 크기별 TTL, 체크포인트, 좀비 납품에 대한 펜싱, 다른 검증자. |
| `docs/mission-contract-template.md` | 객관적인 중단 조건, 산출물, 증거를 갖춘 미션 계약. |
| `docs/pre-delivery-checklist.md` | 무엇이든 납품하기 전의 오류 방지 체크리스트. |
| `docs/harvested-guides.md` | 실제 실패에서 수확한 현장 가이드: 로그로부터의 커넥터 진단, 지속성 프로브, 만료된 리스 재공지, 판정이 있는 서버 보고서, 선언된 수리 프롬프트, 에이전트 시스템 실패 감사. |

## 빠른 시작

표준 라이브러리만, Python 3.10+.

```bash
python3 tests/test_agent_ops.py && python3 tests/test_adversarial.py
python3 examples/demo.py
python3 src/lease_watchdog.py examples/queue.example.json          # dry-run, writes nothing
python3 src/lease_watchdog.py examples/queue.example.json --write  # atomic persist + .bak
```

각 모듈은 작고 결정적이며 큰 소리로 실패합니다: 자기가 한 일을 증명할 수 없는 메커니즘은 그런 척하는 대신 그렇게 말합니다.

## 설계 규칙

1. **생산자 ≠ 검증자 ≠ 결정자.** 아무도 자기 작업을 승인하지 않습니다.
2. **먼저 기계적 게이트, 그다음 판단.** 개수, 유일성, 필수 필드는 어떤 의견보다 먼저 코드가 검사합니다.
3. **주장을 결코 가장하지 마세요.** 단계가 도움을 받았거나 수작업이었다면 기록이 그렇게 말합니다.
4. **멱등한 종료.** 종료를 두 번 실행해도 두 번째에는 아무것도 바뀌지 않습니다.
5. **중간 산출물은 증거가 있을 때만 삭제**——최종 결과가 어디에 사는지에 대한 증거입니다. 의심스러우면 보관하세요.
6. **증명된 단계를 선언하세요.** 페어링됨, 깨어남, 청구, 납품, 검증됨은 다섯 가지 다른 주장입니다.

## 상태

솔직한 상태: **관찰 중이며, 완벽하지 않습니다.** 이 메커니즘들은 운영 환경에서 돌며 실제 검증을 자동으로 종료해 왔지만, 깨끗한 엔드투엔드 프로브(깨어남 → 청구 → 납품 → 검증, 중간에 인간 프롬프트 없이)는 에이전트를 완전히 자동이라고 부르기 위한 기준선으로 남아 있습니다.

## 관련 프로젝트

- 미션, 게이트, 증거를 위한 동반 MCP 서버:
  https://github.com/iglm/gembridge-companion
- 에이전트 운영체제 아키텍처 문서는 그 동반 저장소의
  `docs/agent-operating-system.md`에 있습니다.

## 🔀 워크플로

코드를 열지 않고 저장소를 읽기 위한 세 개의 다이어그램: 어떤 구성 요소가 무엇을 감시하는지, 건강한 미션이 어떻게 전진하는지, 어떤 게이트가 납품과 유효한 종료를 가르는지.

### 1. 아키텍처

```mermaid
flowchart TB
  A["미션 청구됨"] --> B["lease_watchdog: 리스와 하트비트"]
  A --> C["정체 방지 프로토콜"]
  B --> D["제한된 재공지와 눈에 보이는 차단"]
  A --> E["증거가 있는 생산자 보고서"]
  E --> F["verdict_registrar: 서명된 판정"]
  F --> G["멱등한 종료"]
  G --> H["ram_cleanup: 중간 산출물은 매니페스트가 있을 때만"]
```

### 2. 워크플로 / 단계별 사용

```mermaid
flowchart LR
  A["1. 미션 청구하기"] --> B["2. 작업하는 동안 하트비트 갱신하기"]
  B --> C["3. 워크스페이스에 보고서 납품하기"]
  C --> D["4. 다른 검증자가 판정을 내리기"]
  D --> E["5. 등록기가 한 번만 종료하기"]
  E --> F["6. 매니페스트와 함께 중간 산출물 청소하기"]
```

### 3. 검증과 품질

```mermaid
flowchart TB
  A["생산자가 완료를 선언"] --> B{"판정에 서명하는 것은 다른 에이전트인가?"}
  B -->|아니오| C["자기 검증 거부됨"]
  C --> A
  B -->|예| D["기계적 게이트: 형식, 개수, 필드"]
  D --> E{"증거가 충분하고 충돌이 없는가?"}
  E -->|예| F["유효하고 멱등한 종료"]
  E -->|아니오| G["이유가 있는 거부와 수정"]
  G --> A
```

<!-- donaciones-lucas-mateo -->
## 이 프로젝트 후원하기

이 프로젝트는 그 라이선스 아래 무료이며 오픈 소스이고, 앞으로도 그럴 것입니다. 유용하다고 느끼고 Lucas Mateo Tabares Franco의 일을 후원하고 싶다면 자발적으로 기부할 수 있습니다. 기부는 사용의 요건이 아니며, 기능이나 지원을 사지 않고, 라이선스를 바꾸지 않습니다.

- **Binance Pay ID(Binance UID):** `73300140`

<details>
<summary>암호화폐 기부</summary>

- **USDT(BEP20 / BNB Smart Chain 네트워크):** `0x21a82b85832c9bd69f09481ade36322aff25d125`
- **BTC(Bitcoin 네트워크):** `16QGQmpUQBnkSLtwcQQk8oYvLP9Er6EJQT`
- **TRX(Tron / TRC20 네트워크; 최소 입금 >0.99 TRX):** `TT3zts896npdPcZgv8wTtJRQV7TJzSxaxv`

각 자산에 표시된 네트워크만 사용하세요; 다른 네트워크로 보내면 자금을 잃을 수 있습니다.
</details>

## 라이선스

MIT. [LICENSE](LICENSE)를 보세요.

## 보안 강화(1.1.0)
- 시간대 없는 날짜, 유효하지 않은 재공지 개수, 누락된 미션 식별자는 큰 소리로 실패합니다.
- 판정은 정확히 한 줄의 고정된 `verdict:` 줄로만 종료합니다; 인용되거나 충돌하는 판정은 결코 종료하지 않습니다. 자기 검증 거부는 멱등합니다.
- 청소는 심볼릭 링크, 파일 시스템 루트, 홈 디렉터리를 거부하고, 보호 패턴을 실제 경로에 대해 검사하며, 삭제 전에 매니페스트 의도를 fsync합니다.

---

*마무리(2026-12-13 개정): 활성 상태이며 집에서 유지 관리합니다. 사용법: 빠른 시작을 따르세요; 구성 요소들은 실제 멀티에이전트 시스템에 연결하기 전에 따로 테스트됩니다. 이 README에는 키, 토큰, 비공개 데이터가 없습니다; 비밀은 저장소 밖, 안전한 보관함에 삽니다. 저자: Lucas Mateo Tabares Franco.*
