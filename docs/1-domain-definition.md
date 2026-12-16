# 1. 도메인 정의서 — opis-edu-game (원자력안전문화 증진 게임)

| 항목 | 값 |
|---|---|
| 문서 ID | DOC-1 (`docs/1-domain-definition.md`) |
| 프로젝트 / 저장소 | opis-edu-game · https://github.com/jasoncoder111-a11y/opis-edu-game |
| 버전 / 상태 | v0.2 · 사용자 결정 반영(2026-12-16) |
| 작성일 | 2026-12-16 (KST) |
| 후속 문서 | 2-prd.md (v0.1 작성됨) |
| 독자 | 기획 검토자(사용자), Claude Code 에이전트(business-analyst, api-designer, backend-expert, frontend-expert, ui-designer, security-auditor, technical-writer, document-engineer) |

> **이 문서를 읽는 Claude Code 에이전트에게**
> - 이 문서의 ID(`GL-`, `ENT-`, `VO-`, `BR-`, `BC-`, `DS-`, `FM-`, `ASM-`, `OQ-`)는 **안정 ID**입니다. PRD(`FR-`, `NFR-`), 계획(`docs/5-plan.md`의 Task) 및 코드 주석/테스트 이름에서 이 ID를 그대로 참조하세요. ID는 재사용하거나 번호를 바꾸지 않습니다(폐기 시 "폐기"로 표시).
> - 표시 규칙: **[검증]** = 2026-12-16에 원 출처에서 직접 확인, **[사용자데이터]** = 사용자 로컬 파일에서 읽기 전용으로 확인, **[가정]** = 확인되지 않은 설계 가정(구현 전 확인 필요), **[예시]** = 설명용 예시이며 사실 주장이 아님.
> - 사용자 결정 사항은 `10장`의 "결정됨" 항목과 `11장 변경 이력`을 보세요. 결정은 이 문서의 다른 서술보다 우선합니다.
> - 사실(사건 내용·통계·발전소 제원)은 이 문서나 소스 데이터에 있는 것만 사용하고, 절대 생성·추정하지 않습니다(`BR-01`).

---

## 0. 문서 체계 (계획된 순서)

| 순번 | 파일 | 내용 | 상태 |
|---|---|---|---|
| 1 | `docs/1-domain-definition.md` | 도메인 정의서(본 문서): 용어, 엔터티, 규칙, 데이터 소스, 경계 | 초안 |
| 2 | `docs/2-prd.md` | 게임 컨셉 비교 → 추천안 상세, 기능 요구(`FR-xx`, `NFR-xx`), 화면 흐름, 지표 | v0.1 |
| 3 | `docs/3-architecture.md` (가칭) | AI Studio Build 런타임 구조, 저장소 구조, 데이터 파이프라인, API | 미정(TBD) |
| 4 | `docs/4-style-guide.md` (가칭) | 모바일 우선 UI 스타일 가이드(develop-frontend 스킬이 필수 적용) | 미정(TBD) |
| 5 | `docs/5-plan.md` | 번호 붙은 Task 목록, 각 Task의 "완료 조건" 체크박스, 테스트 커버리지 ≥90% | 예정 |

Claude Code 개발 스킬은 `docs/` 전체와 `docs/5-plan.md`의 Task 번호를 읽습니다. 저장소 구조는 `claude-setup/CLAUDE.md`에 정리된 **AI Studio 호환 단일 패키지 구조**(루트 `package.json` + `server.ts` + `src/`, `frontend/`·`backend/` 분리 없음)를 따릅니다(`OQ-01` 참조).

---

## 1. 목적과 범위

### 1.1 목적
국내 원전의 **실제 사고·고장 기록(KINS OPIS)** 을 근거로, 플레이어가 "그때 그 현장에서 어떤 태도와 행동이 안전을 지키는가"를 체험하게 하여 **원자력안전문화(Nuclear Safety Culture)** 를 증진하는 모바일 우선 웹 게임의 도메인을 정의한다.

핵심 원칙:
1. **증거 기반(Evidence-grounded)**: 게임 안의 모든 사건 정보는 OPIS 원 출처로 거슬러 올라갈 수 있어야 한다(`BR-02`).
2. **공포가 아닌 문화**: 사건을 자극적으로 연출하지 않고, 사람·조직의 태도와 행동(안전문화 특성)에 초점을 둔다(`BR-10`~`BR-12`).
3. **정확성 우선**: 확인 안 된 사실은 게임에 넣지 않으며, AI(Gemini)는 사실 생성자가 아니라 검수된 자료의 표현 보조자다(`BR-20`~`BR-23`).

### 1.2 범위(In scope)
- 국내 상업용 원전(발전소/호기) 기본정보와 OPIS 사고·고장 기록을 큐레이션한 정적 데이터셋
- 사건 ↔ 안전문화 특성 ↔ 교훈(Lesson)을 잇는 지식 모델
- 게임 플레이 도메인(시나리오, 판단 지점, 선택, 결과, 피드백, 진행도)의 개념 모델 — 구체 장르·루프는 PRD에서 확정
- 로컬 전처리 → 저장소의 정적 JSON → AI Studio Build 앱이라는 데이터 흐름의 도메인 규칙

### 1.3 범위 밖(Out of scope)
- `OOS-01` 런타임에 OPIS를 스크래핑하거나 OPIS API를 호출하는 기능(데이터는 로컬 전처리 후 정적 JSON으로만 탑재, `BR-30`)
- `OOS-02` 원전 운전·정비 실무 훈련 시뮬레이터, 자격 교육 대체(교육 보조 콘텐츠일 뿐)
- `OOS-03` 사건 원인에 대한 독자적 판단·재조사, 책임 소재 판정
- `OOS-04` 해외 원전 사건(OPIS에 해외 사고·고장 메뉴가 있으나 1차 범위 아님)
- `OOS-05` 실시간 운전 데이터, 안전성능지표 연동
- `OOS-06` 개인 식별 정보 수집(실명 랭킹 등) — 필요 시 PRD에서 별도 검토

---

## 2. 이해관계자와 플레이어

| ID | 이해관계자 | 관심사 | 비고 |
|---|---|---|---|
| `SH-01` | 기획·제작자(사용자) | 근거가 확실한 교육 콘텐츠, 기존 OPIS 파이프라인 재사용, 승인 게이트 운영 | 콘텐츠 최종 승인자 |
| `SH-02` | **발전소 직원·신입사원** | 짧은 시간에 실제 사례로 안전문화 행동 습관 익히기 | **1순위 플레이어(결정됨 2026-12-16)** |
| `SH-03` | 원자력·에너지 전공 학생 | 실제 사건 맥락의 학습, 계통 이해 | 2순위 이후(MVP 대상 아님) |
| `SH-04` | 일반 시민·청소년 | 원전 안전을 어떻게 지키는지 이해(공포 아닌 신뢰·이해) | MVP 대상 아님 |
| `SH-05` | 교육 담당자(사내/학교) | 수업·워크숍용 활용, 진행도 확인 | [가정] 후순위 |
| `SH-06` | 원 출처 기관(KINS OPIS) | 공개 정보의 정확한 인용·출처 표기 | 직접 참여자 아님. 이용 조건 확인 필요(`OQ-05`) |
| `SH-07` | 실제 발전소·사업자 | 실명 발전소가 공정하고 사실대로 다뤄지는 것 | 직접 참여자 아님(`BR-11`) |

1순위 플레이어는 `SH-02` 발전소 직원·신입사원이다(`OQ-02` 결정됨). 따라서 용어는 현장 용어를 그대로 쓰되, 신입사원을 위해 용어 풀이(`GL`)를 함께 제공한다.

---

## 3. 유비쿼터스 언어(용어집)

코드 식별자는 영문(camelCase/PascalCase), 화면 문구는 한국어를 쓴다. 출처가 있는 정의는 출처를 표시했다.

### 3.1 원전·사건 도메인

| ID | 한국어 | English / 코드명 | 정의 |
|---|---|---|---|
| `GL-01` | 발전소(본부/부지) | Site / `site` | 같은 이름을 쓰는 원전 묶음. 예: 고리, 신고리, 한빛, 한울, 신한울, 월성, 신월성, 새울 [검증: OPIS 원전운전현황 검색] |
| `GL-02` | 호기 | Unit / `unit` | 개별 원자로 발전 단위. OPIS 사건 목록 표기 예: "한울1호기", 원전운전현황 표기 예: "Hanul-1" [검증] |
| `GL-03` | 노형 | Reactor type / `reactorType` | OPIS 분류값. 국내는 PWR(가압경수로), PHWR(가압중수로)만 확인 [검증] |
| `GL-04` | 노형 모델 | Reactor model / `reactorModel` | OPR1000, APR1400, CANDU 등 설계 모델명. 사용자 DB의 `plant_type` 값에 등장 [사용자데이터]. OPIS 원전운전현황 표에는 없음 → 출처 확인 필요 |
| `GL-05` | 운영 상태 | Operating status / `operatingStatus` | 원전운전현황 기준: 건설·시운전·운영·정지·보류 [검증: 검색 필터 값] |
| `GL-06` | 사고·고장 (사건) | Incident / Event / `incident` | OPIS "원전사고·고장현황"에 등재된 1건. 사건제목·일자·원인 등을 가짐 [검증] |
| `GL-07` | 시설 | Facility / `facilityLabel` | 사건 목록의 "시설" 열 원문. 단일 호기 또는 "한울1호기 외 3개 호기"처럼 복수 호기 [검증] |
| `GL-08` | 원전 상태(사건 당시) | Plant state at event / `plantStateAtEvent` | 사건 목록 열 값. 가동·시운전·폐로 관찰 [검증·사용자데이터] |
| `GL-09` | 원자로 출력 | Reactor power / `reactorPowerPct` | "사건발생전 원자로 출력" (%) [검증: OPIS 도움말] |
| `GL-10` | 발전기 출력 | Generator output / `generatorOutputMWe` | "사건발생전 발전기 출력" (MWe) [검증] |
| `GL-11` | 계통(발생 계통) | Origin system side / `systemSide` | "사건이 처음 발생한 부분으로 1차계통과 2차계통으로 나눔" [검증]. 값: 1차·2차·기타·조사중 |
| `GL-12` | 원인 | Cause category / `causeCategory` | "사건발생의 근본적인 원인" 분류 [검증]. 값: 인적 오류·기계 결함·전기 결함·계측 결함·외부 영향·기타·조사중 |
| `GL-13` | 정지 유형 | Trip type / `tripType` | "사건이 원자로 정지인 경우에 해당되며 자동 및 수동정지로 구분" [검증]. 값: 자동·수동·없음 |
| `GL-14` | 원자로 정지 | Reactor trip / scram | 원자로가 자동 또는 수동으로 정지된 사건 |
| `GL-15` | 사건 등급 | Event grade / `grade` | OPIS 등급 열. INES 체계에 따른 평가 등급. 관찰 값: 0, 1, 2, "-", "평가예정" [검증·사용자데이터] |
| `GL-16` | INES | International Nuclear and Radiological Event Scale | IAEA 국제원자력사건등급. OPIS에 "INES/등급분류 체계" 메뉴 존재 [검증: 메뉴]. 세부 기준 문구는 미인용 |
| `GL-17` | 조사중 / 평가예정 | Under investigation / Grade pending | 원인·계통이 "조사중", 등급이 "평가예정"인 미확정 사건 상태. 제목 앞에 "(조사중)" 접두어 [검증] |
| `GL-18` | 계통·기기 분류 | System category / `systemCategory` | 사건이 관련된 계통군(예: "증기발생기 및 2차 냉각계통"). 사용자 DB 파생 분류 [사용자데이터]. OPIS 공식 분류 아님 |
| `GL-19` | 사건 보고서 | Incident report / `sourceDocument` | OPIS에서 내려받은 PDF/HWP 원문 |
| `GL-20` | 원 출처 링크 | Source reference / `sourceRef` | 사건을 OPIS에서 다시 찾을 수 있는 정보(목록 URL, 사건일자, 시설, 제목, 가능하면 상세 팝업 식별자) |

### 3.2 안전문화 도메인

| ID | 한국어 | English / 코드명 | 정의 |
|---|---|---|---|
| `GL-30` | 원자력안전문화 | Nuclear safety culture | "원자력안전을 최우선으로 고려하는 조직이나 개개인의 특성과 자세의 결집" / INSAG-4(1991): "that assembly of characteristics and attitudes in organizations and individuals which establishes that, as an overriding priority, nuclear plant safety issues receive the attention warranted by their significance" [검증: IAEA 발표자료, SNU Atomic Wiki] |
| `GL-31` | 의문을 제기하는 태도 | Questioning attitude | 작업 전 "무엇이 잘못될 수 있는가? 실수의 결과는? 방지하려면?" 등을 묻는 자세 [검증: INSAG-4 개개인의 자세, SNU Atomic Wiki 요약] |
| `GL-32` | 철저하고 신중한 접근 | Rigorous and prudent approach | 절차를 이해·준수하고, 예상과 다르면 작업을 멈추고 확인하는 자세 [검증: 동일 출처] |
| `GL-33` | 의사소통 | Communication | 안전 정보를 정확히 주고받는 자세 [검증: 동일 출처] |
| `GL-34` | 보수적 의사결정 | Conservative decision-making | 불확실할 때 안전 쪽으로 판단. INPO 12-012 속성 **DM.2 Conservative Bias**에 대응 [검증: INPO 12-012] |
| `GL-35` | STAR 자기확인 | STAR self-check (Stop-Think-Act-Review) | 인적오류 예방 도구. 특성 체계의 항목이 아니라 **실천 태그(`VO-12`)** 로 쓴다 [가정: 도구 정의 출처 추가 필요] |
| `GL-36` | 동료 확인 | Peer check | 작업자 행동을 동료가 확인. 실천 태그(`VO-12`) [가정: 출처 추가 필요] |
| `GL-37` | 절차서 준수 | Procedure use and adherence | 절차서 사용·준수. INPO 12-012 속성 **WP.4 Procedure Adherence**에 대응 [검증] |
| `GL-38` | 보고 문화 | Reporting culture | 이상·실수를 숨기지 않고 보고. 특성 **PI(문제 식별·해결)**, **RC(우려 제기 환경)** 와 연결되는 실천 태그(`VO-12`) [매핑은 제안] |
| `GL-39` | 안전문화 특성(원칙) | Safety culture trait / `trait` | 이 게임의 기준 체계는 **한수원(KHNP) 원자력안전문화 모델**(2019 개정, 10개 원칙·40개 속성)이며, INPO 12-012 / WANO PL 2013-1의 10개 특성과 같은 코드(PA, QA, CO, LA, DM, WE, CL, PI, RC, WP)를 쓴다(`VO-10`, `3.4`) [검증] |
| `GL-41` | 특성 속성 | Trait attribute / `traitAttribute` | 각 특성의 하위 속성(예: QA.2 Challenge the Unknown). 총 40개(`VO-11`) [검증] |
| `GL-42` | 실천 태그 | Practice tag / `practiceTag` | STAR, 동료 확인, 3-way 소통 등 현장 행동 도구. 특성·속성과 별개의 보조 태그(`VO-12`) |
| `GL-43` | SCWE | Safety-Conscious Work Environment | 보복·위협·괴롭힘·차별에 대한 두려움 없이 안전 우려를 제기할 수 있는 작업 환경(INPO RC 정의) [검증] |
| `GL-40` | 교훈 | Lesson / `lesson` | 특정 사건에서 도출한, 특성과 연결된 짧은 학습 메시지(검수 필수) |

### 3.3 게임 도메인(개념 — 구체 형태는 PRD에서 확정)

| ID | 한국어 | English / 코드명 | 정의 |
|---|---|---|---|
| `GL-50` | 사건 카드 | Incident card / `incidentCard` | 게임 화면에 나오는 사건 요약. 반드시 원 출처 링크 포함(`BR-02`) |
| `GL-51` | 시나리오 | Scenario / `scenario` | 실제 사건을 바탕으로 만든 플레이 단위. 하나 이상의 판단 지점으로 구성 |
| `GL-52` | 판단 지점 | Decision point / `decisionPoint` | 플레이어가 태도·행동을 선택하는 순간 |
| `GL-53` | 선택지 | Choice / `choice` | 판단 지점의 선택 항목. 연결된 특성과 피드백을 가짐 |
| `GL-54` | 피드백 | Feedback / `feedback` | 선택 후 보여주는 설명. 실제 사건 사실은 출처에서만 인용 |
| `GL-55` | 실제 경과 공개 | Reality reveal / `realityReveal` | 플레이 후 "실제로는 이렇게 됐다"를 출처 기반으로 보여주는 단계 |
| `GL-56` | 특성 숙련도 | Trait mastery / `traitMastery` | 플레이어의 특성별 진행 지표 |
| `GL-57` | 플레이어 | Player / `player` | 게임 사용자(익명 또는 로그인) |
| `GL-58` | 콘텐츠 검수 게이트 | Content review gate / `reviewGate` | 사건 데이터·시나리오가 게임에 들어가기 전 사람이 승인하는 단계 |

### 3.4 안전문화 특성 체계 (결정됨 2026-12-16)

**기준**: 한수원(KHNP) 원자력안전문화 모델. 사용자 결정에 따라 INPO 12-012를 바탕으로 한 KHNP 모델을 쓴다.

확인한 사실 [검증]:
- INPO 12-012 *Traits of a Healthy Nuclear Safety Culture*(2012년 12월, Open Distribution)는 특성을 3개 범주로 나눈다: 개인의 안전 의지(Individual Commitment to Safety: PA, QA, CO), 경영진의 안전 의지(Management Commitment to Safety: LA, DM, WE), 관리 체계(Management Systems: CL, PI, RC, WP). 10개 특성, 40개 속성이다. 출처: NRC 공개본 https://www.nrc.gov/docs/ml1303/ml13031a707.pdf
- 한수원은 2012년에 INPO 안전문화 원칙을 바탕으로 안전문화 모델(8개 원칙·32개 속성)을 만들었고, 2019년에 WANO PL 2013-1을 바탕으로 한국 문화와 규제기관의 안전문화 요소를 반영해 **10개 원칙·40개 속성**으로 개정했다. 개정 모델의 원칙·속성 코드와 이름은 INPO 12-012와 같다(원칙 번호 K1~K10). 출처: 김영갑(KHNP 중앙연구원), "Development of Safety Culture Questionnaire for Each Job Position", 한국원자력학회 2019 추계학술발표회 https://www.kns.org/files/pre_paper/42/19A-155-%EA%B9%80%EC%98%81%EA%B0%91.pdf
- 위 논문은 직급별 행동 규범을 INPO 12-012 Addendum I(조직 계층별 행동)을 참고해 정의했다고 밝힌다. Addendum I 원문은 이번에 열어 보지 않았다.

확인하지 못한 것:
- 한수원 모델의 **공식 한국어 명칭·정의 문구**(사내 문서로 보이며 공개본을 찾지 못함). 아래 한국어 이름은 **번역 제안**이며 공식 표기로 바꿔야 한다(`OQ-13`).
- 2019년 이후 추가 개정 여부.

| 코드(`VO-10`) | KHNP 원칙 번호 | 영문(INPO 12-012) | 한국어(번역 제안) | 범주 | 정의 요지(INPO 12-012 원문 첫 문장) |
|---|---|---|---|---|---|
| PA | K1 | Personal Accountability | 개인의 책임 | 개인 | All individuals take personal responsibility for safety. |
| QA | K2 | Questioning Attitude | 의문을 갖는 태도 | 개인 | Individuals avoid complacency and continuously challenge existing conditions, assumptions, anomalies, and activities in order to identify discrepancies that might result in error or inappropriate action. |
| CO | K3 | Safety Communication | 안전 의사소통 | 개인 | Communications maintain a focus on safety. |
| LA | K4 | Leadership Accountability | 리더십 책임 | 경영진 | Leaders demonstrate a commitment to safety in their decisions and behaviors. |
| DM | K5 | Decision-Making | 의사결정 | 경영진 | Decisions that support or affect nuclear safety are systematic, rigorous, and thorough. |
| WE | K6 | Respectful Work Environment | 존중하는 작업 환경 | 경영진 | Trust and respect permeate the organization, creating a respectful work environment. |
| CL | K7 | Continuous Learning | 지속적 학습 | 관리 체계 | Opportunities to continuously learn are valued, sought out, and implemented. |
| PI | K8 | Problem Identification and Resolution | 문제 식별 및 해결 | 관리 체계 | Issues potentially impacting safety are promptly identified, fully evaluated, and promptly addressed and corrected commensurate with their significance. |
| RC | K9 | Environment for Raising Concerns | 우려 제기 환경 | 관리 체계 | A safety-conscious work environment (SCWE) is maintained where personnel feel free to raise safety concerns without fear of retaliation, intimidation, harassment, or discrimination. |
| WP | K10 | Work Processes | 작업 프로세스 | 관리 체계 | The process of planning and controlling work activities is implemented so that safety is maintained. |

속성 40개(`VO-11`) [검증: INPO 12-012 원문과 KHNP 2019 논문 Table 2가 일치]:
- **PA**: PA.1 Standards, PA.2 Job Ownership, PA.3 Teamwork
- **QA**: QA.1 Nuclear is Recognized as Special and Unique, QA.2 Challenge the Unknown, QA.3 Challenge Assumptions, QA.4 Avoid Complacency
- **CO**: CO.1 Work Process Communications, CO.2 Bases for Decisions, CO.3 Free Flow of Information, CO.4 Expectations
- **LA**: LA.1 Resources, LA.2 Field Presence, LA.3 Incentives, Sanctions, and Rewards, LA.4 Strategic Commitment to Safety, LA.5 Change Management, LA.6 Roles, Responsibilities, and Authorities, LA.7 Constant Examination, LA.8 Leader Behaviors
- **DM**: DM.1 Consistent Process, DM.2 Conservative Bias, DM.3 Accountability for Decisions
- **WE**: WE.1 Respect is Evident, WE.2 Opinions are Valued, WE.3 High Level of Trust, WE.4 Conflict Resolution
- **CL**: CL.1 Operating Experience, CL.2 Self-Assessment, CL.3 Benchmarking, CL.4 Training
- **PI**: PI.1 Identification, PI.2 Evaluation, PI.3 Resolution, PI.4 Trending
- **RC**: RC.1 SCWE Policy, RC.2 Alternate Process for Raising Concerns
- **WP**: WP.1 Work Management, WP.2 Design Margins, WP.3 Documentation, WP.4 Procedure Adherence

표기 규칙: KHNP 논문은 속성을 "1-A, 2-B" 형식으로, INPO는 "PA.1, QA.2" 형식으로 적는다. 코드에는 INPO 형식(`QA.2`)을 쓰고 KHNP 번호(`K2-B`)는 별도 필드로 둔다.

게임 적용 원칙: 1순위 플레이어가 현장 직원·신입사원이므로 **개인 범주(PA, QA, CO)와 DM, PI, WP, RC의 개인 행동 측면**을 주로 다룬다. 경영진 범주(LA 등)는 "내가 팀장이라면" 같은 관점 카드로 제한적으로 다룬다 [제안].

INSAG-4 개념(`GL-31`~`GL-33`)과의 관계: 의문을 제기하는 태도 → QA, 철저하고 신중한 접근 → WP.4·DM.2, 의사소통 → CO [매핑 제안].

---

## 4. 핵심 엔터티와 관계

### 4.1 엔터티 목록

| ID | 엔터티 | 핵심 속성(코드명) | 출처 | BC |
|---|---|---|---|---|
| `ENT-01` | Site(발전소) | siteId, nameKo, nameEn, aliasesKo[] | OPIS 원전운전현황 + 별칭표 | `BC-02` |
| `ENT-02` | Unit(호기) | unitId, siteId, unitNo, nameKo, nameEn(OPIS), reactorType, reactorModel?, grossMWe, netMWe, originalDesignNetMWe, supplier, constructionStart, operatingLicenseDate, firstCriticality, commercialOperation, shutdownDate?, operatingStatus, verifiedAt | OPIS 원전운전현황 [검증] | `BC-02` |
| `ENT-03` | Incident(사고·고장) | incidentId, eventDateTime, facilityLabel, unitIds[], plantStateAtEvent, title, reactorPowerPct?, generatorOutputMWe?, systemSide, causeCategory, tripType, grade, status(확정/조사중), sourceRef, sourceDocumentId? | OPIS 사고·고장 목록 [검증] / 사용자 CSV·DB | `BC-01` |
| `ENT-04` | SourceDocument(보고서) | documentId, incidentId, fileName, format(pdf/hwp), localPath(로컬 전용), pageCount?, figures[] | 사용자 로컬 다운로드 [사용자데이터] | `BC-01` |
| `ENT-05` | CauseCategory(원인) | code, labelKo, definitionKo | OPIS 도움말 [검증] | `BC-01` |
| `ENT-06` | SystemCategory(계통·기기 분류) | systemCategoryId, labelKo, labelEn | 사용자 DB 파생 [사용자데이터] — 목록 확정 필요 | `BC-01` |
| `ENT-07` | SafetyCultureTrait(안전문화 특성) | traitCode(`VO-10`), khnpPrincipleNo(K1~K10), labelEn, labelKo, category(개인/경영진/관리 체계), definitionEn, definitionKo, sourceCitation | INPO 12-012 + KHNP 2019 모델 [검증, 한국어 문구는 번역 제안] | `BC-03` |
| `ENT-08` | IncidentTraitLink(사건-특성 연결) | incidentId, traitCode, attributeCode?, rationaleKo, evidenceQuote, evidencePage?, reviewStatus | 큐레이터 작성 + 검수 | `BC-04` |
| `ENT-09` | Lesson(교훈) | lessonId, incidentId, traitIds[], textKo, evidenceRefs[], reviewStatus | 큐레이터 작성(+Gemini 초안 가능) + 검수 | `BC-04` |
| `ENT-10` | Scenario(시나리오) | scenarioId, incidentId, title, difficulty, decisionPointIds[], realityReveal, reviewStatus, contentVersion | 큐레이터 작성 + 검수 | `BC-04` |
| `ENT-11` | DecisionPoint(판단 지점) | decisionPointId, scenarioId, promptKo, contextFacts[](출처 인용), choiceIds[] | 큐레이터 | `BC-04` |
| `ENT-12` | Choice(선택지) | choiceId, decisionPointId, textKo, traitEffects[{traitCode, attributeCode?, delta}], practiceTags[](`VO-12`), feedbackKo, isFictional(가상 여부) | 큐레이터 | `BC-04` |
| `ENT-13` | ReviewRecord(검수 기록) | reviewId, targetType, targetId, gate, reviewer, decision, note, reviewedAt | 운영 | `BC-04` |
| `ENT-14` | Player(플레이어) | localPlayerId(기기에서 생성한 무작위 ID), nickname?(기기에만 저장), createdAt | 런타임·**기기 내 저장만**(로그인 없음, 결정됨) | `BC-06` |
| `ENT-15` | PlaySession(플레이 세션) | sessionId, playerId, scenarioId, contentVersion, choicesMade[], startedAt, completedAt | 런타임 | `BC-05` |
| `ENT-16` | TraitMastery(특성 숙련도) | playerId, traitId, score, updatedAt | 런타임(파생) | `BC-06` |
| `ENT-17` | DatasetRelease(데이터셋 릴리스) | contentVersion, builtAt, sourceSnapshotDate, masterSetId(`opis_30yrs_list.csv`), counts, excludedIncidentIds[], checksum | 전처리 산출 | `BC-04` |
| `ENT-18` | TraitAttribute(특성 속성) | attributeCode(`VO-11`, 예: QA.2), traitCode, khnpCode(예: 2-B), labelEn, labelKo, sourceCitation | INPO 12-012 + KHNP 2019 [검증] | `BC-03` |
| `ENT-19` | ExclusionRecord(제외 기록) | incidentId, reason(`FATALITY_OR_INJURY` 등), decidedBy, decidedAt | 큐레이터 | `BC-04` |

### 4.2 값 객체(열거형)

| ID | 값 객체 | 허용 값 | 출처 |
|---|---|---|---|
| `VO-01` | ReactorType | `PWR`, `PHWR` (국내 기준) | [검증] OPIS 원전운전현황 |
| `VO-02` | OperatingStatus | 건설, 시운전, 운영, 정지, 보류 | [검증] 검색 필터 |
| `VO-03` | PlantStateAtEvent | 가동, 시운전, 폐로 (관찰값) | [검증·사용자데이터] — 전체 값 목록 미확인 |
| `VO-04` | SystemSide | 1차, 2차, 기타, 조사중 | [검증·사용자데이터] |
| `VO-05` | CauseCategory | `HUMAN` 인적 오류, `MECHANICAL` 기계 결함, `ELECTRICAL` 전기 결함, `I_AND_C` 계측 결함, `EXTERNAL` 외부 영향, `OTHER` 기타, `UNDER_INVESTIGATION` 조사중 | [검증] OPIS 도움말(H/M/E/C/X/-/I) |
| `VO-06` | TripType | `AUTO` 자동, `MANUAL` 수동, `NONE` 없음 | [검증] |
| `VO-07` | Grade | `"0"`, `"1"`, `"2"`, `"-"`(미평가/해당없음 — 의미 확인 필요), `PENDING` 평가예정. INES는 0~7까지 정의되지만 데이터에 없는 값은 만들지 않음 | [검증·사용자데이터] |
| `VO-08` | ReviewStatus | `DRAFT`, `IN_REVIEW`, `APPROVED`, `REJECTED`, `RETIRED` | 설계 |
| `VO-10` | TraitCode | PA, QA, CO, LA, DM, WE, CL, PI, RC, WP (10개) | [검증] INPO 12-012, KHNP 2019 |
| `VO-11` | AttributeCode | PA.1~PA.3, QA.1~QA.4, CO.1~CO.4, LA.1~LA.8, DM.1~DM.3, WE.1~WE.4, CL.1~CL.4, PI.1~PI.4, RC.1~RC.2, WP.1~WP.4 (40개, `3.4`) | [검증] |
| `VO-12` | PracticeTag | `STAR`, `PEER_CHECK`, `THREE_WAY_COMM`, `PROCEDURE_USE`, `STOP_WHEN_UNSURE`, `REPORT`, `PRE_JOB_BRIEF` (초기 목록) | [가정] 업계 통용 도구, 정의 출처 추가 필요. 특성 점수에는 반영하지 않음 |
| `VO-13` | ExclusionReason | `FATALITY_OR_INJURY`(인명사고), `UNDER_INVESTIGATION`, `NO_SOURCE_DOC`(시나리오만 제외), `OTHER` | 설계 |
| `VO-09` | ReviewGate | `G1_SOURCE`(출처·의미 검수), `G2_SCENARIO`(시나리오·교육 메시지), `G3_RELEASE`(데이터셋 릴리스) | 설계 — 사용자의 기존 H1~H4 게이트 방식을 참고한 제안 [가정] |

원인 정의(OPIS 도움말 원문, [검증]):
- 인적 오류: "절차서 및 운전원 오류 등에 의해 발생한 사고·고장"
- 기계 결함: "계통 및 기기의 기계적 결함에 의해 발생한 사고·고장"
- 전기 결함: "계통 및 기기의 전기적 결함에 의해 발생한 사고·고장"
- 계측 결함: "계통 및 기기의 제어 또는 계측 제어에 의해 발생한 사고·고장"
- 외부 영향: "태풍, 지진 등과 같은 외부적인 영향에 의해 발생한 사고·고장"
- 기타: "기타 사고·고장" / 조사중: "사고·고장 원인을 조사하고 있습니다"

### 4.3 관계도

~~~mermaid
classDiagram
    direction LR
    class Site { siteId; nameKo; nameEn; aliasesKo[] }
    class Unit { unitId; reactorType; netMWe; commercialOperation; operatingStatus }
    class Incident { incidentId; eventDateTime; title; systemSide; causeCategory; tripType; grade; status; sourceRef }
    class SourceDocument { documentId; fileName; format }
    class CauseCategory { code; labelKo }
    class SystemCategory { systemCategoryId; labelKo }
    class SafetyCultureTrait { traitCode; khnpPrincipleNo; labelKo; sourceCitation }
    class TraitAttribute { attributeCode; khnpCode; labelEn }
    class IncidentTraitLink { rationaleKo; evidenceQuote; reviewStatus }
    class Lesson { lessonId; textKo; reviewStatus }
    class Scenario { scenarioId; difficulty; contentVersion; reviewStatus }
    class DecisionPoint { decisionPointId; promptKo }
    class Choice { choiceId; traitEffects; feedbackKo; isFictional }
    class ReviewRecord { gate; decision; reviewedAt }
    class Player { localPlayerId }
    class PlaySession { sessionId; contentVersion }
    class TraitMastery { score }
    class DatasetRelease { contentVersion; sourceSnapshotDate }

    Site "1" --> "1..*" Unit : has
    Incident "*" --> "1..*" Unit : occurredAt
    Incident "*" --> "1" CauseCategory : classifiedAs
    Incident "*" --> "0..*" SystemCategory : involves
    Incident "1" --> "0..1" SourceDocument : reportedIn
    Incident "1" --> "0..*" IncidentTraitLink
    IncidentTraitLink "*" --> "1" SafetyCultureTrait
    SafetyCultureTrait "1" --> "2..8" TraitAttribute
    Lesson "*" --> "1" Incident : derivedFrom
    Lesson "*" --> "1..*" SafetyCultureTrait : teaches
    Scenario "*" --> "1" Incident : basedOn
    Scenario "1" --> "1..*" DecisionPoint
    DecisionPoint "1" --> "2..*" Choice
    Choice "*" --> "0..*" SafetyCultureTrait : affects
    ReviewRecord "*" --> "1" Scenario : reviews
    DatasetRelease "1" --> "*" Scenario : bundles
    Player "1" --> "*" PlaySession
    PlaySession "*" --> "1" Scenario
    Player "1" --> "*" TraitMastery
    TraitMastery "*" --> "1" SafetyCultureTrait
~~~

(ReviewRecord는 Incident·Lesson·IncidentTraitLink에도 연결되지만 그림에서는 생략.)

---

## 5. 데이터 소스와 필드 매핑

### 5.1 데이터 소스

| ID | 소스 | 접근 방식 | 확인 결과 |
|---|---|---|---|
| `DS-01` | OPIS 원전사고·고장 검색 https://opis.kins.re.kr/accident/SearchAccidentFailPresent.do | 서버 렌더링 HTML 표(페이지당 10건), 검색 파라미터: 시작/종료 일자(연·월·일), 호기 코드(`searchPwrStnUnitCd`), 사건명(`searchEventNm`). 상세는 팝업 `/accident/AccidentFailPresentDetailPop.do` | [검증] 2026-12-16. 열: 순번, 시설, 일자, 원전상태, 사건제목, 원자로 출력, 발전기 출력, 계통, 원인, 정지유형, 등급. 연도 필터 1997~2026 |
| `DS-02` | OPIS 원전운전현황 검색 https://opis.kins.re.kr/operation/SearchNationNuclearOperationPresent.do | 서버 렌더링 HTML(전 세계 원전, 페이지 단위). 원전명 검색(`searchPlantNm`)으로 국내 호기 확인 | [검증] 열: 국가명, 원전명, 노형, 총용량, 순용량, 최초설계순용량(MWe), 원자로 공급자, 착공일, 운영허가일, 임계일, 상업운전일, 정지일, 운영 상태, 상세 정보. 국내 32개 호기 확인(부록 A) |
| `DS-03` | **정본(master) 사건 집합** — 사용자 로컬: `opis_30yrs_list.csv` (결정됨 2026-12-16) | 읽기 전용 확인 | [사용자데이터] 472행, 사건일 1996-01-23 ~ 2025-09-19. 열: 순번, 시설, 발생일자, 원전 상태, 사건제목, 원자로출력(%), 발전기 출력(MWe), 계통, 원인, 정지 유형, 등급, 다운로드 완료 여부(완료 384 / 완료(HWP) 3 / 미등록 85) |
| `DS-04` | 사용자 로컬: 원인별 폴더의 PDF/HWP(계측 결함, 기계 결함, 기타, 외부 영향, 인적 오류, 전기 결함) | 파일명 `YYYY-MM-DD_사건제목.pdf|hwp` | [사용자데이터] 6개 폴더 내 pdf/hwp 396개 집계(하위 폴더 구조는 미확인) |
| `DS-05` | 사용자 로컬: `cause_mapping.json` | 파일명(확장자 유무 2가지 키) → 원인 분류 | [사용자데이터] |
| `DS-06` | 사용자 로컬: `opis_knowledge.db` (SQLite, 테이블 `incidents`, `diagrams`, FTS5 색인) | 읽기 전용 스키마 확인 | [사용자데이터] `incidents` 열: incident_id, seq, date, datetime_raw, year, era, facility, plant_name, unit, plant_type, plant_state, rx_power, gen_power, system_col, category, system_category, trip_type, ines_grade, title, pdf_filename, has_local_pdf, diagram_count, detected_tags_json, linked_diagrams_json, sections_json, qa_pairs_json, drill_scenario_json, self_quiz_json |
| `DS-07` | 사용자 로컬 JSONL: `master_incidents_811.jsonl`(811줄), `educational_knowledge_base.jsonl`(818), `educational_graph_cot_v1.jsonl`(811), `distilled_diagram_graphs_v1.jsonl`(1,736), `metadata.jsonl`(저장소 루트, 72줄) | 키 이름만 확인 | [사용자데이터] 키 예: qa_pairs, drill_scenario, self_quiz, system_causal_graph, branching_decision_tree, nodes/edges. **내용의 정확성은 미검증** — AI 생성 가능성이 있어 게임 사실 출처로 바로 쓰지 않음(`BR-03`) |
| `DS-08` | 안전문화 정의 | IAEA INSAG-4 정의(IAEA GNSSN 발표자료), 개개인의 자세 3요소(SNU Atomic Wiki "원자력 안전문화 구성요소") | [검증] 정의·3요소. 그 외 HU 도구(STAR 등)는 출처 추가 필요 |
| `DS-09` | 안전문화 특성 체계(정본) | INPO 12-012(NRC 공개본 ML13031A707), KHNP 2019 KNS 논문 | [검증] 10개 특성·40개 속성(`3.4`). 사본: `trait-sources/`(작업용, 저장소 비포함) |

> **정본 결정(2026-12-16)**: 사건 정본은 `DS-03` CSV 472행(1996-01-23~2025-09-19)이다. 로컬 파일(396개)·`master_incidents_811.jsonl`·SQLite는 정본이 아니며, CSV 행과 매칭될 때만 원문·보조 자료로 쓴다(`BR-35`). CSV 이후 OPIS에 올라온 2026년 사건과 "(조사중)" 사건은 MVP 범위 밖이다. CSV 다운로드 상태: 완료(PDF) 384, 완료(HWP) 3, 미등록 85 → 원문이 없는 행은 시나리오로 만들지 않는다(`BR-37`).

### 5.2 필드 매핑: 사건(`ENT-03`)

| ID | 도메인 속성 | OPIS 목록 열(`DS-01`) | CSV 열(`DS-03`) | SQLite `incidents`(`DS-06`) | 변환 규칙 |
|---|---|---|---|---|---|
| `FM-01` | incidentId | (없음, 순번은 정렬용) | 순번(불안정) | incident_id (예: INC-2025-001) | 안정 ID 생성: `INC-YYYYMMDD-HHMM-<unitId>` 등 결정적 규칙(`BR-05`). OPIS 순번은 ID로 쓰지 않음 |
| `FM-02` | eventDateTime | 일자 "2025-09-19 12:03" | 발생일자 | datetime_raw, date, year | KST 로컬 시각으로 저장(ISO 8601 + "+09:00") [가정: OPIS 시각은 KST] |
| `FM-03` | facilityLabel / unitIds | 시설 | 시설 | facility, plant_name, unit | "X호기 외 N개 호기" → 대표 호기 + 복수 여부 플래그. 실제 나머지 호기 목록은 원문 확인 필요(`BR-07`) |
| `FM-04` | plantStateAtEvent | 원전상태 | 원전 상태 | plant_state | `VO-03` |
| `FM-05` | title | 사건제목 | 사건제목 | title | 원문 그대로 보존(HTML 엔터티 &#034; 등 디코딩만). "(조사중)" 접두어는 status로 분리 |
| `FM-06` | reactorPowerPct | 원자로 출력 "0 %" | 원자로출력 (%) | rx_power | 숫자 파싱, 빈 값(" %")은 null |
| `FM-07` | generatorOutputMWe | 발전기 출력 | 발전기 출력 (MWe) | gen_power | 동일 |
| `FM-08` | systemSide | 계통 | 계통 | system_col | `VO-04` |
| `FM-09` | causeCategory | 원인 | 원인 | category | `VO-05`. 폴더명·cause_mapping과 불일치 시 OPIS 값 우선 |
| `FM-10` | tripType | 정지유형 | 정지 유형 | trip_type | `VO-06` |
| `FM-11` | grade | 등급 | 등급 | ines_grade | `VO-07`, 문자열로 보관 |
| `FM-12` | sourceRef | 목록 URL + 검색 조건 | — | — | {listUrl, eventDate, facilityLabel, title, detailPopupId?}. 상세 팝업 파라미터 형식은 미확인(`OQ-04`) |
| `FM-13` | sourceDocument | — | 다운로드 완료 여부 | pdf_filename, has_local_pdf | 원문 PDF는 저장소·앱에 탑재하지 않음 [가정, `OQ-05`] |
| `FM-14` | systemCategoryIds | — | — | system_category | 사용자 파생 분류. 공식값 아님 표시 |
| `FM-15` | reactorModel(참고) | — | — | plant_type (OPR1000, CANDU 등) | 공식 노형(`VO-01`)과 별도 속성 |

### 5.3 필드 매핑: 호기(`ENT-02`)

| ID | 도메인 속성 | OPIS 원전운전현황 열(`DS-02`) | 변환 규칙 |
|---|---|---|---|
| `FM-20` | nameEn | 원전명 (예: Shin-Kori-1) | 원문 보존 |
| `FM-21` | nameKo / siteId / unitNo | (영문만 제공) | 영문 → 한글 매핑표로 변환(부록 A). 사건 목록의 한글 "시설"과 조인 키 |
| `FM-22` | reactorType | 노형 | `VO-01` |
| `FM-23` | grossMWe / netMWe / originalDesignNetMWe | 총용량 / 순용량 / 최초설계순용량 | 숫자, 빈 값 null |
| `FM-24` | supplier | 원자로 공급자 | 원문 보존 |
| `FM-25` | constructionStart, operatingLicenseDate, firstCriticality, commercialOperation, shutdownDate | 착공일, 운영허가일, 임계일, 상업운전일, 정지일("-"은 null) | ISO 날짜 |
| `FM-26` | operatingStatus | 운영 상태 | `VO-02` |
| `FM-27` | verifiedAt | — | 수집일 기록(본 문서 기준 2026-12-16) |

---

## 6. 비즈니스 규칙과 불변식

### 6.1 증거·정확성

| ID | 규칙 |
|---|---|
| `BR-01` | **사실 생성 금지**: 사건의 일시·시설·원인·경과·결과, 통계, 발전소 제원은 승인된 데이터셋(`ENT-17`)에 있는 값만 표시한다. 코드·AI·화면 어디에서도 새 사실을 만들지 않는다. |
| `BR-02` | **출처 연결 필수**: 모든 사건 카드(`GL-50`)와 실제 경과 공개(`GL-55`)는 sourceRef(`FM-12`)를 갖고, 화면에 "OPIS 원문 보기" 링크와 출처 표기(KINS OPIS, 사건일자, 제목)를 보여준다. sourceRef가 없으면 게임에 실릴 수 없다. |
| `BR-03` | **파생 데이터 구분**: `DS-06`·`DS-07`의 요약·QA·인과 그래프·훈련 시나리오는 "초안 재료"일 뿐이다. 게임에 쓰려면 원문(`ENT-04`)의 근거 인용(evidenceQuote, 쪽수)과 함께 검수(`G1_SOURCE`)를 통과해야 한다. |
| `BR-04` | **공식 분류 우선**: 원인·계통·정지유형·등급은 OPIS 표기를 정본으로 한다. 폴더명·cause_mapping·DB 값과 다르면 OPIS 값을 쓰고 차이를 전처리 리포트에 남긴다. |
| `BR-05` | **안정 ID**: incidentId, unitId, traitId, scenarioId는 결정적으로 생성되고 데이터셋 버전이 바뀌어도 유지된다(플레이 기록 호환). |
| `BR-06` | **미확정 사건**: 원인·계통이 "조사중"이거나 등급이 "평가예정"인 사건은 시나리오 대상에서 제외한다. 카드에 표시할 경우 "조사중" 배지를 달고 결과·원인을 서술하지 않는다. |
| `BR-07` | **복수 호기 사건**: "외 N개 호기" 사건은 원문에서 호기 목록을 확인하기 전까지 대표 호기만 연결하고 isMultiUnit=true로 표시한다. |
| `BR-08` | **명칭 별칭**: 과거 명칭(예: 파일명·제목의 "영광", "울진", "신고리 3호기")은 별칭표로 현재 호기에 연결하되, 사건 제목 원문은 바꾸지 않는다. 별칭표의 각 항목은 근거를 남긴다. [별칭 대응 관계는 검증 필요 `OQ-07`] |
| `BR-09` | **상태 어휘 분리**: 사건 당시 상태(`VO-03`, 예: 고리1호기 2020년 사건의 "폐로")와 현재 운영 상태(`VO-02`, 예: Kori-1 "정지")는 다른 어휘다. 서로 변환하지 않는다. |

### 6.2 교육·표현

| ID | 규칙 |
|---|---|
| `BR-10` | **비선정성**: 폭발·공포 연출, 과장 수식어, 재난 영화식 연출을 쓰지 않는다. 결과 표현은 출처의 사실 수준을 넘지 않는다. |
| `BR-11` | **실명 존중**: 실제 발전소·조직을 조롱하거나 비난하는 연출을 하지 않는다. 개인(운전원 등)을 특정하거나 실명을 쓰지 않는다. 초점은 개인 탓이 아니라 태도·시스템·문화다. |
| `BR-12` | **인명사고 완전 제외(결정됨 2026-12-16)**: 작업자 사망·부상 등 인명사고 사건은 게임의 어떤 화면·모드·데이터셋(카드, 시나리오, 도감, 통계, 검색)에도 넣지 않는다. 전처리 단계에서 `ExclusionRecord`(`ENT-19`, 사유 `FATALITY_OR_INJURY`)로 기록하고 릴리스 JSON에서 뺀다. 제목 키워드(인명, 사망, 부상, 안전사고 등)로 후보를 뽑고 사람이 확정한다. CSV 기준 키워드 후보 7건 [사용자데이터] — 확정 목록은 `OQ-14`. |
| `BR-13` | **가상 요소 표시**: 시나리오 선택지 중 실제 사건에 없던 가상 분기는 isFictional=true로 두고 화면에 "가상 상황"으로 구분한다. 실제 경과(`GL-55`)와 섞지 않는다. |
| `BR-14` | **특성 연결 근거**: 사건-특성 연결(`ENT-08`)은 원문 근거(인용·쪽)와 근거 설명이 있어야 승인된다. 원인이 "기계 결함"이어도 특성 연결은 가능하지만(예: 이상 징후 보고) 근거가 필수다. |
| `BR-15` | **정답 강요 금지**: 피드백은 "왜 이 태도가 안전에 도움이 되는가"를 설명하며, 실제 종사자를 깎아내리는 정답/오답 표현을 피한다. |
| `BR-16` | **등급 표현**: 등급은 OPIS 값 그대로 표시하고, INES 의미 설명은 공식 문구를 인용할 때만 쓴다. 등급을 게임 난이도나 "위험 점수"로 바꾸지 않는다. |

### 6.3 AI(Gemini) 사용

| ID | 규칙 |
|---|---|
| `BR-20` | Gemini는 **승인된 데이터를 입력으로 받아 다시 표현**(쉬운 말 요약, 피드백 문장 다듬기 등)할 때만 쓴다. 사실 질문에 자유 생성으로 답하지 않는다. |
| `BR-21` | 사전 생성 우선: 게임 콘텐츠는 로컬 전처리 단계에서 생성·검수 후 정적 JSON으로 탑재한다. 런타임 생성은 PRD에서 명시 승인된 기능만 허용한다. |
| `BR-22` | 런타임 AI 출력에는 "AI 생성" 표시를 하고, 입력에 없던 숫자·날짜·고유명사가 출력에 나오면 버린다(검증기). |
| `BR-23` | API 키는 서버 측 비밀(AI Studio Settings의 Secrets)로만 다루고 클라이언트 번들에 넣지 않는다. [검증: AI Studio Build 문서 "Secrets ... accessible in your server-side code"] |

### 6.4 데이터·배포

| ID | 규칙 |
|---|---|
| `BR-30` | 앱은 런타임에 OPIS에 접속하지 않는다. 사용자가 로컬에서 전처리 스크립트를 실행해 정적 JSON(`ENT-17`)을 만들고 저장소에 커밋한다. |
| `BR-31` | 데이터셋에는 contentVersion과 sourceSnapshotDate가 있어야 하며, 플레이 기록(`ENT-15`)은 사용한 contentVersion을 저장한다. |
| `BR-32` | 원문 PDF/HWP와 사용자 로컬 경로는 저장소·앱에 포함하지 않는다(용량·이용 조건). |
| `BR-33` | 검수(`VO-09`)를 통과(`APPROVED`)한 항목만 릴리스 데이터셋에 포함된다. 릴리스 시 `G3_RELEASE` 기록이 필요하다. |
| `BR-35` | **정본 사건 집합**: 게임에 쓰는 사건은 `opis_30yrs_list.csv` 472행 중에서만 고른다. 다른 자료(SQLite, JSONL, 폴더)는 CSV 행과 (일자+시설+제목)으로 매칭될 때만 보조 자료로 쓴다. |
| `BR-36` | **기기 내 진행도 저장**: 로그인 없음. 진행도·설정은 브라우저 저장소(localStorage 또는 IndexedDB)에만 저장하고 서버로 보내지 않는다. Firebase Auth/Firestore는 MVP에서 쓰지 않는다. 저장 데이터에는 스키마 버전을 두고 contentVersion이 바뀌어도 읽을 수 있게 한다. |
| `BR-37` | **원문 없는 사건**: CSV에서 원문이 "미등록"인 사건은 시나리오(`ENT-10`)로 만들지 않는다. 사건 카드로 보여줄 때도 OPIS 목록 값만 쓴다. HWP 3건은 수동 변환 후 검수되기 전까지 같은 취급. |
| `BR-38` | **특성 체계 고정**: 사건-특성 연결과 선택지 효과는 `VO-10`/`VO-11` 코드만 쓴다. 실천 태그(`VO-12`)는 표시·필터용이며 점수 계산에 쓰지 않는다. |
| `BR-34` | 비밀값(예: GCP 서비스 계정 키)은 저장소에 절대 커밋하지 않는다. (참고: 기존 opis-assets 루트에 키 파일이 있음 — 새 저장소로 복사 금지) |

---

## 7. 경계 컨텍스트(Bounded Contexts)

| ID | 컨텍스트 | 책임 | 주요 엔터티 | 실행 위치 |
|---|---|---|---|---|
| `BC-01` | 사건 아카이브 (Incident Catalog) | OPIS 사건 메타데이터 정규화, 출처 연결, 원문 근거 관리 | `ENT-03`~`ENT-06` | 로컬 전처리(읽기 전용 결과를 JSON으로) |
| `BC-02` | 원전 레지스트리 (Plant Registry) | 발전소·호기 기본정보, 명칭 별칭 | `ENT-01`, `ENT-02` | 로컬 전처리 |
| `BC-03` | 안전문화 분류 (Safety Culture Taxonomy) | 특성 목록·정의·인용 출처 | `ENT-07` | 정적 JSON(사람 관리) |
| `BC-04` | 교육 콘텐츠 큐레이션 (Content Curation) | 사건-특성 연결, 교훈, 시나리오 작성·검수·릴리스 | `ENT-08`~`ENT-13`, `ENT-17` | 로컬(+선택적 Gemini 초안) |
| `BC-05` | 게임 플레이 (Gameplay) | 시나리오 진행, 선택 처리, 피드백·실제 경과 공개 | `ENT-15` (+읽기: `ENT-10`~`ENT-12`) | 앱 프런트엔드(+서버) |
| `BC-06` | 플레이어 진행 (Player Progress) | 프로필, 특성 숙련도, 기록 저장 | `ENT-14`, `ENT-16` | **브라우저 기기 내 저장만**(localStorage/IndexedDB, `BR-36`) |
| `BC-07` | AI 보조 (AI Assist, 선택) | Gemini 호출, 검증기, 출력 표시 | — | 앱 서버(Node) 또는 로컬 전처리 |

컨텍스트 지도:

~~~mermaid
flowchart LR
    OPIS[(KINS OPIS 공개 페이지)] -. 로컬에서만 수집 .-> BC01[BC-01 사건 아카이브]
    OPIS -. 로컬에서만 수집 .-> BC02[BC-02 원전 레지스트리]
    LOCAL[(사용자 로컬 자산<br/>PDF·CSV·SQLite·JSONL)] --> BC01
    BC01 --> BC04[BC-04 콘텐츠 큐레이션<br/>검수 게이트 G1~G3]
    BC02 --> BC04
    BC03[BC-03 안전문화 분류] --> BC04
    BC07[BC-07 AI 보조] -. 초안 .-> BC04
    BC04 -- 정적 JSON 릴리스 --> REPO[(GitHub opis-edu-game)]
    REPO --> BC05[BC-05 게임 플레이]
    BC05 --> BC06[BC-06 플레이어 진행]
    BC07 -. 선택적 런타임 표현 보조 .-> BC05
~~~

---

## 8. 플랫폼 제약이 도메인에 주는 영향 (요약)

PRD·아키텍처 문서에서 상세화하되, 도메인 결정에 영향을 주는 사실만 적는다.

- AI Studio Build 웹 앱은 클라이언트(React 기본) + 서버(Node.js 런타임, npm 패키지, 보안 API 호출·DB 연결) 구조이며, Secrets 관리, Firebase Firestore·Authentication(Google 로그인) 자동 설정, Cloud Run 배포, GitHub에서 가져오기를 지원한다. [검증: https://aistudio.google.com/docs/aistudio-build-mode, 2026-12-16]
- 위 문서에서 파일 크기·저장소 크기 제한은 확인하지 못했다 → 정적 JSON 데이터셋 크기 상한은 [가정]으로 두고 측정 후 결정(`OQ-09`).
- 모바일 우선: 사건 카드·판단 지점은 한 화면(세로 스크롤 최소) 단위로 쪼갤 수 있게 엔터티를 작게 유지한다(`ENT-11` 단위가 화면 1장).
- 오프라인 친화: 정적 JSON 탑재와 기기 내 진행도 저장(`BR-36`)이므로 핵심 플레이는 서버 API 없이 동작한다. 서버(`server.ts`)는 정적 서빙과 선택적 기능에만 쓴다.
- 저장소 구조: `claude-setup/CLAUDE.md`의 단일 패키지 구조(`public/data/`에 정적 JSON, `scripts/preprocess/`에 로컬 전처리)를 따른다.

---

## 9. 가정 목록

| ID | 가정 | 확인 방법 |
|---|---|---|
| `ASM-01` | OPIS 일시는 KST다 | OPIS 안내 확인 |
| `ASM-02` | 등급 "-"는 평가 대상 아님/미평가를 뜻한다 | OPIS 등급분류 기준 페이지 확인 |
| `ASM-03` | OPIS 공개 정보를 출처 표기 후 교육 게임에 인용·요약하는 것이 허용된다 | KINS 이용 조건 확인 |
| `ASM-04` | `DS-07`의 교육용 JSONL은 AI 생성물이 포함돼 있어 원문 대조가 필요하다 | 사용자 확인 |
| `ASM-05` | 국내 노형 모델(OPR1000/APR1400/CANDU-6 등)은 별도 출처로 확정한다 | 사업자·KINS 자료 |
| `ASM-06` | 초기 MVP는 20~40개 사건 수준의 큐레이션으로 시작한다 [예시] | PRD에서 결정(2-prd `FR` 참조) |
| `ASM-07` | 한수원 모델의 원칙·속성 구성은 2019 KNS 논문 시점 기준이며 이후 개정이 없었다 | 한수원 공개 자료 또는 사용자 확인 |

---

## 10. 열린 질문 (사용자 확인 필요)

| ID | 질문 |
|---|---|
| `OQ-01` | **[잠정 해소 2026-12-16]** `claude-setup/CLAUDE.md`가 AI Studio 호환 단일 패키지 구조(`frontend/`·`backend/` 분리 없음, 개발 스킬 `develop-feature`)로 정리했다. 첫 Import 후 AI Studio가 바꾼 구조를 pull해서 확인하는 절차가 남아 있다. (원래 질문) **frontend/backend 분리 vs AI Studio 단일 앱**: Claude Code 스킬은 `frontend/`, `backend/` 디렉토리를 전제하지만, AI Studio Build는 하나의 React+Node 앱으로 실행되고 GitHub 가져오기 후 첫 동기화에서 코드를 자기 런타임에 맞게 바꾼다(force push 필요). 선택지: (a) 루트 package.json 하나에 `frontend/`(Vite React) + `backend/`(Node 서버가 빌드된 프런트를 서빙)를 두는 모노레포를 만들고 AI Studio가 그대로 인식하는지 시험, (b) AI Studio 기본 구조를 따르고 스킬의 디렉토리 규칙을 수정, (c) 초기엔 서버가 거의 없는 정적 앱으로 가서 `backend/`를 최소화. **첫 Task로 "빈 골격을 import해 보고 구조가 유지되는지 확인"하는 스파이크를 권장**. |
| `OQ-02` | **[결정됨 2026-12-16] 발전소 직원·신입사원(`SH-02`).** (원래 질문) 1순위 타깃은 누구인가요? (원전 종사자·신입 / 전공 학생 / 일반 시민·청소년) — 난이도, 용어 수준, 계통 설명 깊이가 달라집니다. |
| `OQ-03` | **[결정됨 2026-12-16] `opis_30yrs_list.csv` 472행이 정본(`BR-35`).** 나머지는 정본 아님. (원래 질문) 기준 사건 집합: CSV 472건, 로컬 파일 396개, master_incidents 811건 중 무엇이 정본인가요? 811건은 어떤 범위인가요? |
| `OQ-04` | 사건별 OPIS 직접 링크(상세 팝업 식별자)를 확보할 수 있나요? 없으면 "목록 URL + 일자·제목 검색 안내"로 출처를 표시합니다. |
| `OQ-05` | KINS OPIS 자료의 인용·요약·도면 이미지 사용 범위(특히 보고서 내 도면·사진)를 어떻게 할까요? 기본안은 이미지 미탑재, 텍스트 요약+링크입니다. |
| `OQ-06` | **[결정됨 2026-12-16] 한수원 원자력안전문화 모델(INPO 12-012 기반, 10개 원칙·40개 속성, `3.4`).** (원래 질문) 안전문화 특성의 기준 체계를 무엇으로 할까요? (INSAG-4 3요소만 / IAEA GSR Part 2·안전문화 특성 / KINS 안전문화 체계 / 업계 HU 도구 STAR·동료 확인 포함) 원문 출처를 지정해 주시면 `ENT-07`을 확정합니다. |
| `OQ-07` | 명칭 별칭(영광→한빛, 울진→한울, 신고리3·4→새울1·2 등)의 공식 근거 자료를 함께 확인할까요? |
| `OQ-08` | **[결정됨 2026-12-16] 로그인 없음, 기기 내 저장만(`BR-36`). MVP에서 Firebase Auth/Firestore 미사용.** (원래 질문) 로그인·진행도 저장: 익명 로컬 저장으로 시작할지, AI Studio의 Firebase Auth(Google 로그인)+Firestore를 처음부터 쓸지? |
| `OQ-09` | 정적 데이터셋 크기 상한과 이미지 포함 여부(AI Studio 파일 제한 미확인). |
| `OQ-10` | 콘텐츠 검수 게이트를 기존 영상 제작 파이프라인의 H1~H4처럼 운영할까요? 누가 승인자인가요? |
| `OQ-11` | **[결정됨 2026-12-16] 게임에서 완전히 제외(`BR-12`).** (원래 질문) 인명 사고 사건(`BR-12`)은 게임에서 완전히 제외할까요, 별도 추모·교훈 형식으로 다룰까요? |
| `OQ-13` | 한수원 안전문화 모델의 공식 한국어 원칙·속성 명칭과 정의 문구(사내 자료)를 제공해 주실 수 있나요? 지금은 번역 제안을 쓰고 있습니다. |
| `OQ-14` | 인명사고 제외 확정 목록: CSV 제목 키워드 후보 7건(2019-03-08 한울6, 2017-08-31 신고리1, 2016-07-25 한울5, 2014-09-27 월성3, 2014-01-06 계획예방정비 중 방수로 작업자 인명사건, 2007-05-07 영광2 작업자 부상, 2007-03-31 영광3 직원 사망사고). 부상만 있는 사건(2007-05-07)도 제외하나요? 제목에 드러나지 않는 인명사고가 있는지 확인이 필요합니다. |
| `OQ-12` | 기존 opis-assets의 Python 파이프라인(SQLite, JSONL)을 전처리 도구로 재사용할지, 새 저장소에 Node/TS 전처리 스크립트를 둘지? (앱 런타임은 Node지만 전처리는 로컬이라 Python도 가능) |

---

## 11. 변경 이력

| 버전 | 날짜 | 변경 |
|---|---|---|
| v0.1 | 2026-12-16 | 초안 작성 |
| v0.2 | 2026-12-16 | 사용자 결정 반영: 1순위 플레이어 = 발전소 직원·신입사원(`SH-02`, `OQ-02`); 정본 사건 집합 = CSV 472행(`DS-03`, `BR-35`, `BR-37`, `OQ-03`); 로그인 없는 기기 내 저장(`ENT-14`, `BC-06`, `BR-36`, `OQ-08`); 인명사고 완전 제외(`BR-12` 개정, `ENT-19`, `VO-13`, `OQ-11`, `OQ-14`); 특성 체계 = 한수원 모델/INPO 12-012(`3.4`, `GL-39`·`GL-41`~`GL-43`, `ENT-07`·`ENT-18`, `VO-10`~`VO-12`, `BR-38`, `DS-09`, `OQ-06`, `OQ-13`); 저장소 구조를 `claude-setup/CLAUDE.md` 단일 패키지 구조에 맞춤(`OQ-01` 잠정 해소) |

## 부록 A. 국내 원전 호기 기본정보 [검증: OPIS 원전운전현황, 원전명 검색 KORI/HANBIT/HANUL/WOLSONG/SAEUL, 2026-12-16]

한글명은 매핑 제안이며(`FM-21`), 영문명 이하 값은 OPIS 표기 그대로다. 용량 단위 MWe. 빈 칸은 OPIS 미기재.

| 영문(OPIS) | 한글(제안) | 노형 | 총용량 | 순용량 | 공급자 | 착공일 | 상업운전일 | 정지일 | 운영 상태 |
|---|---|---|---|---|---|---|---|---|---|
| Kori-1 | 고리1호기 | PWR | 608 | 576 | West | 1972-04-27 | 1978-04-29 | 2017-06-18 | 정지 |
| Kori-2 | 고리2호기 | PWR | 676 | 640 | WH | 1977-12-04 | 1983-07-25 | - | 운영 |
| Kori-3 | 고리3호기 | PWR | 1042 | 1011 | WH | 1979-10-01 | 1985-09-30 | - | 운영 |
| Kori-4 | 고리4호기 | PWR | 1041 | 1010 | West | 1980-04-01 | 1986-04-29 | - | 운영 |
| Shin-Kori-1 | 신고리1호기 | PWR | 1049 | 999 | DOOSAN | 2006-06-16 | 2011-02-28 | - | 운영 |
| Shin-Kori-2 | 신고리2호기 | PWR | 1046 | 998 | DOOSAN | 2007-06-05 | 2012-07-20 | - | 운영 |
| Saeul-1 | 새울1호기 | PWR | 1400 | 1340 | DOOSAN | 2008-10-16 | 2016-12-20 | - | 운영 |
| Saeul-2 | 새울2호기 | PWR | 1400 | 1340 | DOOSAN | 2009-08-19 | 2019-08-29 | - | 운영 |
| Saeul-3 | 새울3호기 | PWR | 1400 | 1340 | DOOSAN | 2016-06-28 | | - | 시운전 |
| Saeul-4 | 새울4호기 | PWR | 1400 | 1340 | DOOSAN | 2016-06-28 | | - | 건설 |
| Hanbit-1 | 한빛1호기 | PWR | 1000 | 961 | WH | 1981-06-04 | 1986-08-25 | - | 운영 |
| Hanbit-2 | 한빛2호기 | PWR | 993 | 977 | WH | 1981-12-10 | 1987-06-10 | - | 운영 |
| Hanbit-3 | 한빛3호기 | PWR | 1050 | 1000 | CE | 1989-12-23 | 1995-03-31 | - | 운영 |
| Hanbit-4 | 한빛4호기 | PWR | 1049 | 998 | CE | 1990-05-26 | 1996-01-01 | - | 운영 |
| Hanbit-5 | 한빛5호기 | PWR | 1053 | 994 | DOOSAN | 1997-06-29 | 2002-05-21 | - | 운영 |
| Hanbit-6 | 한빛6호기 | PWR | 1052 | 993 | DOOSAN | 1997-11-20 | 2002-12-24 | - | 운영 |
| Hanul-1 | 한울1호기 | PWR | 1003 | 963 | Fram | 1983-01-26 | 1988-09-10 | - | 운영 |
| Hanul-2 | 한울2호기 | PWR | 1008 | 965 | Fram | 1983-07-05 | 1989-09-30 | - | 운영 |
| Hanul-3 | 한울3호기 | PWR | 1050 | 997 | CE | 1993-07-21 | 1998-08-11 | - | 운영 |
| Hanul-4 | 한울4호기 | PWR | 1053 | 999 | CE | 1993-11-01 | 1999-12-31 | - | 운영 |
| Hanul-5 | 한울5호기 | PWR | 1051 | 998 | CE | 1999-10-01 | 2004-07-29 | - | 운영 |
| Hanul-6 | 한울6호기 | PWR | 1051 | 997 | DOOSAN | 2000-09-29 | 2005-04-22 | - | 운영 |
| Shin-Hanul-1 | 신한울1호기 | PWR | 1400 | 1340 | DOOSAN | 2012-07-10 | 2022-12-07 | - | 운영 |
| Shin-Hanul-2 | 신한울2호기 | PWR | 1455 | 1400 | DOOSAN | 2013-06-19 | 2024-04-05 | - | 운영 |
| Shin-Hanul-3 | 신한울3호기 | PWR | 1400 | | | 2024-09-13 | | - | 건설 |
| Shin-Hanul-4 | 신한울4호기 | PWR | 1400 | | | 2024-09-13 | | - | 건설 |
| Wolsong-1 | 월성1호기 | PHWR | 685 | 657 | AECL | 1977-10-30 | 1983-04-22 | 2019-12-24 | 정지 |
| Wolsong-2 | 월성2호기 | PHWR | 675 | 650 | AECL;KHIC;KAERI | 1992-06-22 | 1997-07-01 | - | 운영 |
| Wolsong-3 | 월성3호기 | PHWR | 688 | 665 | AECL;Hanjung | 1994-03-17 | 1998-07-01 | - | 운영 |
| Wolsong-4 | 월성4호기 | PHWR | 691 | 669 | AECL;Hanjung | 1994-07-22 | 1999-10-01 | - | 운영 |
| Shin-Wolsong-1 | 신월성1호기 | PWR | 1045 | 1000 | DOOSAN | 2007-11-20 | 2012-07-31 | - | 운영 |
| Shin-Wolsong-2 | 신월성2호기 | PWR | 1000 | 960 | DOOSAN | 2008-09-23 | 2015-07-24 | - | 운영 |

(운영허가일·임계일·최초설계순용량도 OPIS에 있으며 전처리 스크립트가 함께 수집한다.)

## 부록 B. 사용자 CSV 분포 [사용자데이터: opis_30yrs_list.csv, 472행, 1996-01-23~2025-09-19]

데이터 탐색용 참고치이며 게임 화면에 통계로 쓰려면 OPIS 최신 목록과 다시 대조한다(`BR-01`).

- 원인: 기계 결함 112, 계측 결함 103, 전기 결함 101, 인적 오류 87, 외부 영향 60, 기타 9
- 계통: 2차 256, 1차 199, 기타 17
- 정지 유형: 자동 246, 없음 130, 수동 96
- 등급: 0 348, "-" 84, 1 37, 2 3
- 사건 당시 원전 상태: 가동 422, 시운전 49, 폐로 1
- 5년 단위 사건 수: 1995~99 108, 2000~04 93, 2005~09 87, 2010~14 65, 2015~19 59, 2020~24 53, 2025 7(9월까지)

## 부록 C. 출처

- KINS OPIS 원전사고·고장 검색: https://opis.kins.re.kr/accident/SearchAccidentFailPresent.do (2026-12-16 확인, 열 이름·도움말 원인 정의·검색 파라미터)
- KINS OPIS 원전운전현황 검색: https://opis.kins.re.kr/operation/SearchNationNuclearOperationPresent.do (2026-12-16 확인, 국내 32개 호기)
- Google AI Studio Build mode 문서: https://aistudio.google.com/docs/aistudio-build-mode (2026-12-16 확인)
- IAEA, "IAEA Approach to Culture and Leadership for Safety"(GNSSN 발표자료) — INSAG-4(1991) 안전문화 정의 인용: https://gnssn.iaea.org/NSNI/SC/WSLMSC/Presentations/03%20The%20IAEA%20Approach%20to%20Culture%20and%20Leadership%20for%20Safety.pdf
- INPO 12-012, *Traits of a Healthy Nuclear Safety Culture*, December 2012 (NRC 공개본): https://www.nrc.gov/docs/ml1303/ml13031a707.pdf
- 김영갑(KHNP 중앙연구원), "Development of Safety Culture Questionnaire for Each Job Position", Transactions of the Korean Nuclear Society Autumn Meeting, 2019: https://www.kns.org/files/pre_paper/42/19A-155-%EA%B9%80%EC%98%81%EA%B0%91.pdf
- 서울대 Atomic Wiki, "원자력 안전문화 구성요소"(INSAG-4 기반 개개인의 자세 3요소): https://atomic.snu.ac.kr/index.php/원자력_안전문화_구성요소
