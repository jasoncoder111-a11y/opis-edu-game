# 1. 도메인 정의서 — opis-edu-game (원자력안전문화 증진 게임)

| 항목 | 값 |
|---|---|
| 문서 ID | DOC-1 (`docs/1-domain-definition.md`) |
| 프로젝트 / 저장소 | opis-edu-game · https://github.com/jasoncoder111-a11y/opis-edu-game |
| 상태 | v0.8 · 게임 방식 전환: 퍼즐 「고리 끊기」 + 발전소 지도(2026-12-16) |
| 작성일 | 2026-12-16 (KST) |
| 후속 문서 | `docs/2-prd.md` v0.8, `docs/3-architecture.md` v0.7, `docs/4-style-guide.md` v0.4, `docs/5-plan.md` v0.6 |
| 독자 | 기획 검토자(사용자), Claude Code 에이전트(business-analyst, api-designer, backend-expert, frontend-expert, ui-designer, security-auditor, technical-writer, document-engineer) |

**문서 버전: v0.8 (2026-12-16)**

### 버전 변경 이력

| 버전 | 일자 | 변경 내용 | 사유 |
|---|---|---|---|
| v0.1 | 2026-12-16 | 초안 작성 | 최초 작성 |
| v0.2 | 2026-12-16 | 1순위 플레이어 = 발전소 직원·신입사원(`SH-02`, `OQ-02`); 정본 사건 집합 = CSV 472행(`DS-03`, `BR-35`, `BR-37`, `OQ-03`); 로그인 없는 기기 내 저장(`ENT-14`, `BC-06`, `BR-36`, `OQ-08`); 인명사고 완전 제외(`BR-12`, `ENT-19`, `VO-13`, `OQ-11`, `OQ-14`); 안전문화 체계 = 한수원 모델/INPO 12-012(`3.4`, `GL-39`·`GL-41`~`GL-43`, `ENT-07`·`ENT-18`, `VO-10`~`VO-12`, `BR-38`, `DS-09`, `OQ-06`, `OQ-13`); 저장소 구조를 단일 패키지 구조에 맞춤(`OQ-01` 잠정 해소. 당시 설정 파일 위치는 지금의 저장소 루트 `CLAUDE.md`) | 사용자 결정 |
| v0.3 | 2026-12-16 | (a) 사용자 제공 한수원 모델(10원칙·40속성)로 안전문화 체계 교체, 원문 문구 그대로 반영(`3.4`), `ENT-07`→`ENT-18` 2단계(ID 유지), 코드 `PA1` 형식, 속성 게임 적용 등급(`3.5`, `GL-44`, `VO-14`, `BR-39`, `OQ-15`), `DS-09` 정본 교체, `OQ-13` 결정. (b) OPIS PDF 공개 저장소 커밋 허용(`BR-32` 개정, `BR-41`, `FM-13`, `OQ-05` 부분 결정); 부상만 있는 사건은 제외하지 않음(`BR-12`, `VO-13` `FATALITY`, `OQ-14`); 콘텐츠 승인 흐름(`BR-40`, `ENT-13`, `VO-15`, `GL-45`, `OQ-10` 결정) | 사용자 자료 제공·결정 |
| v0.4 | 2026-12-16 | 사망사고 후보 원문 확인 결과(`OQ-14`, `BR-12`); `OQ-12` 결정; `OQ-04`·`OQ-05`·`OQ-07`·`OQ-09`·`OQ-15` 기본값; 후속 문서 3·4·5 작성; 소리 추가: `GL-59`~`GL-63`, `ENT-20`·`ENT-21`, `VO-16`·`VO-17`, `DS-10`, `BR-42`~`BR-46`, `BC-08`, `ASM-08`, `OQ-16` | 원문 확인, 소리 기능 추가 |
| v0.5 | 2026-12-16 | 2016-07-25 한울5를 부상만 있는 사건으로 유지 — 확정 제외 4건(`BR-12`, `OQ-14`); 소리 생성 서비스 이용 조건·크레딧 확인 결과(`OQ-16` 부분 결정, `BR-46`, `DS-10`) | 사용자 확인 |
| v0.6 | 2026-12-16 | `OQ-16` 결정(개인 교육용, 개인 이메일 가입, 수익화 없음) | 사용자 확인 |
| v0.7 | 2026-12-16 | **역할 정리**: 기술 스택·코드 경로·도구 이름(Gemini, ElevenLabs, AI Studio, localStorage, Python 등)과 작업 일정 참조를 빼고 PRD로 옮김(`BR-20`~`BR-23`, `BR-36`, `BR-44`~`BR-46`, `DS-10`, `ENT-21`, `BC-07`·`BC-08`, 8장, `OQ-01`·`OQ-07`·`OQ-09`·`OQ-12`·`OQ-14`·`OQ-16`, `ASM-08`). **신규**: 역할과 권한(2.1절, `ROL-01`~`ROL-05`), 상태 전이 규칙(4.4절, `ST-01`~`ST-16`), 엔터티 `ENT-22`~`ENT-26`, 값 객체 `VO-18`~`VO-20`, 규칙 `BR-47`·`BR-48`, 용어 `GL-64`~`GL-80`, 표기 통일표(3.6절), `OQ-17`·`OQ-18`. **용어 통일**: `GL-55` "실제 경과 공개"→"실제 기록 공개", `GL-56` "특성 숙련도"→"원칙 숙련도", "특성"→"원칙·속성", `GL-06` 표기 "사건(사고·고장)". **수정**: `GL-57` "익명 또는 로그인"→익명(로그인 없음, `BR-36`과 충돌 해소), 깨진 "## 4." 제목, 형제 문서 버전, `BR-41` 개정: 원문은 개발 기간 별도 저장소, 개발 완료 후 원복(PRD `PQ-11` 결정), `ASM-06` 해소 표시, 변경 이력을 문서 상단으로 이동 추가: `BR-41` 개정(원문은 개발 기간 별도 원천 자료 저장소, 개발 완료 후 원복), `DS-04` 보관 위치. | 문서 역할 분리(도메인=무엇·왜, PRD=어떻게·언제), 용어·추적성 정리 |
| v0.8 | 2026-12-16 | **게임 방식 전환**: 카드를 읽고 고르는 「브레이크포인트」 루프를 폐기하고, 원칙 타일을 맞춰 전조 블록을 깨는 퍼즐 「고리 끊기」 + 발전소 지도 진행으로 바꿈. **신규**: 용어 `GL-81`~`GL-95`, 엔터티 `ENT-27`~`ENT-31`, 값 객체 `VO-21`~`VO-23`, 규칙 `BR-49`~`BR-58`(6.6절), 상태 전이 `ST-17`~`ST-28`(4.4.2절), `OQ-19`~`OQ-21`. **폐기(ID는 유지, "폐기(대체: …)" 표시)**: `GL-52`·`GL-53`·`GL-67`·`GL-68`·`GL-69`, `ENT-11`·`ENT-12`·`ENT-22`·`ENT-23`, `VO-18`, `ST-10`~`ST-16`, `BR-48`. **개정(ID 유지)**: `GL-50`·`GL-51`·`GL-64`·`GL-70`·`GL-71`·`GL-75`·`GL-76`, `ENT-10`·`ENT-15`, `BR-13`·`BR-15`·`BR-47`, `BC-04`·`BC-05`, 3.6절 표기 통일표. 안전문화 체계(`3.4`)·승인 흐름(`BR-40`)·사실 근거 규칙(`BR-01`~`BR-03`)·소리 규칙(`BR-42`~`BR-46`)은 그대로 | 사용자 결정 — 게임 방식을 퍼즐+발전소 지도로 전환 |

> **이 문서를 읽는 Claude Code 에이전트에게**
> - 이 문서는 **무엇(개념·용어·규칙·역할·상태)** 과 **왜**만 다룹니다. 구현 방법·도구·일정은 `docs/2-prd.md`(어떻게·언제)와 `docs/3-architecture.md`(어디에·어떤 구조로)를 보세요.
> - 이 문서의 ID(`GL-`, `SH-`, `ROL-`, `ENT-`, `VO-`, `ST-`, `BR-`, `BC-`, `DS-`, `FM-`, `ASM-`, `OQ-`, `OOS-`)는 **안정 ID**입니다. PRD(`FR-`, `NFR-`, `CP-`, `AI-`), 계획(`docs/5-plan.md`의 작업) 및 코드 주석/테스트 이름에서 그대로 참조하세요. ID는 재사용하거나 번호를 바꾸지 않습니다(폐기 시 "폐기"로 표시).
> - 문서 안의 용어는 3장 용어집(`GL-`) 표기를 따릅니다. 같은 뜻의 다른 말(예: "특성", "실제 경과 공개")은 쓰지 않습니다.
> - 안전문화 원칙·속성 코드는 사용자 제공 한수원 모델 표기(**`PA1` 형식, 점 없음**)로 통일합니다. 코드 필드명도 `principleCode`, `attributeCode`를 씁니다.
> - 표시 규칙: **[검증]** = 2026-12-16에 원 출처에서 직접 확인, **[사용자데이터]** = 사용자 로컬 파일에서 읽기 전용으로 확인, **[사용자제공]** = 사용자가 직접 제공한 자료, **[가정]** = 확인되지 않은 설계 가정(구현 전 확인 필요), **[예시]** = 설명용 예시이며 사실 주장이 아님, **[기본값 적용, 변경 가능]** = 기획 단계 기본값.
> - 사용자 결정 사항은 `10장`의 "결정됨" 항목과 위 버전 변경 이력을 보세요. 결정은 이 문서의 다른 서술보다 우선합니다.
> - 사실(사건 내용·통계·발전소 제원)은 이 문서나 소스 데이터에 있는 것만 사용하고, 절대 생성·추정하지 않습니다(`BR-01`).

---

## 0. 문서 체계

| 순번 | 파일 | 역할 |
|---|---|---|
| 1 | `docs/1-domain-definition.md` | 도메인 정의서(본 문서): **무엇·왜** — 용어, 역할·권한, 엔터티, 상태 전이, 규칙, 데이터 소스, 경계 |
| 2 | `docs/2-prd.md` | 제품 요구사항: **어떻게·언제** — 컨셉, 기능·비기능 요구(`FR-`, `NFR-`), 파이프라인(`CP-`), AI 가드레일(`AI-`), 화면, 지표, 마일스톤, 도구 선택, 도메인 추적 매트릭스 |
| 3 | `docs/3-architecture.md` | 아키텍처: 저장소 구조 정본, 정적 JSON 스키마, 파이프라인 구현, 저장·테스트·보안 |
| 4 | `docs/4-style-guide.md` | 모바일 우선 UI·사운드 스타일 가이드 |
| 5 | `docs/5-plan.md` | 실행 계획(작업 번호, 완료 조건) |
| 참고 | `docs/ref-khnp-safety-culture-model.md` | 사용자 제공 한수원 10원칙·40속성 원문 |

각 문서의 현재 버전은 그 문서 상단의 "문서 버전"을 따른다. 요구사항이 충돌하면 번호가 앞선 문서가 우선이고, 사용자 결정이 최우선이다(`CLAUDE.md` 1장).

---

## 1. 목적과 범위

### 1.1 목적
국내 원전의 **실제 사건 기록(KINS OPIS "원전사고·고장현황")** 을 근거로, 플레이어가 "그때 그 현장에서 어떤 태도와 행동이 안전을 지키는가"를 체험하게 하여 **원자력안전문화(Nuclear Safety Culture)** 를 증진하는 모바일 우선 웹 게임의 도메인을 정의한다.

핵심 원칙:
1. **증거 기반(Evidence-grounded)**: 게임 안의 모든 사건 정보는 OPIS 원 출처로 거슬러 올라갈 수 있어야 한다(`BR-02`).
2. **공포가 아닌 문화**: 사건을 자극적으로 연출하지 않고, 사람·조직의 태도와 행동(안전문화 원칙·속성)에 초점을 둔다(`BR-10`~`BR-12`).
3. **정확성 우선**: 확인 안 된 사실은 게임에 넣지 않으며, AI는 사실 생성자가 아니라 검수된 자료의 표현 보조자다(`BR-20`~`BR-23`).

### 1.2 범위(In scope)
- 국내 상업용 원전(발전소/호기) 기본정보와 OPIS 사건 기록을 큐레이션한 데이터셋
- 사건 ↔ 안전문화 원칙·속성 ↔ 교훈을 잇는 지식 모델
- 게임 플레이 도메인(스테이지, 보드, 원칙 타일, 전조 블록, 고리 진행, 사실 카드, 실제 기록 공개, 발전소 지도 진행)의 개념 모델 — 구체 화면·루프·수치는 PRD에서 확정
- 원천 자료 → 작성·검수 → 승인된 데이터셋 → 게임이라는 데이터 흐름의 규칙

### 1.3 범위 밖(Out of scope)
- `OOS-01` 런타임에 OPIS를 스크래핑하거나 OPIS API를 호출하는 기능(데이터는 사전 처리·검수 후 승인된 데이터셋으로만 탑재, `BR-30`)
- `OOS-02` 원전 운전·정비 실무 훈련 시뮬레이터, 자격 교육 대체(교육 보조 콘텐츠일 뿐)
- `OOS-03` 사건 원인에 대한 독자적 판단·재조사, 책임 소재 판정
- `OOS-04` 해외 원전 사건(OPIS에 해외 사고·고장 메뉴가 있으나 1차 범위 아님)
- `OOS-05` 실시간 운전 데이터, 안전성능지표 연동
- `OOS-06` 개인 식별 정보 수집(실명 랭킹 등). 로그인 없음 결정(`BR-36`)에 따라 MVP 범위 밖

---

## 2. 이해관계자와 플레이어

| ID | 이해관계자 | 관심사 | 비고 |
|---|---|---|---|
| `SH-01` | 기획·제작자(사용자) | 근거가 확실한 교육 콘텐츠, 기존 OPIS 파이프라인 재사용, 승인 게이트 운영 | 콘텐츠 정책·분쟁 최종 판단자(승인 흐름은 `BR-40`) |
| `SH-02` | **발전소 직원·신입사원** | 짧은 시간에 실제 사례로 안전문화 행동 습관 익히기 | **1순위 플레이어(결정됨 2026-12-16)** |
| `SH-03` | 원자력·에너지 전공 학생 | 실제 사건 맥락의 학습, 계통 이해 | 2순위 이후(MVP 대상 아님) |
| `SH-04` | 일반 시민·청소년 | 원전 안전을 어떻게 지키는지 이해(공포 아닌 신뢰·이해) | MVP 대상 아님 |
| `SH-05` | 교육 담당자(사내/학교) | 수업·워크숍용 활용, 진행도 확인 | [가정] 후순위 |
| `SH-06` | 원 출처 기관(KINS OPIS) | 공개 정보의 정확한 인용·출처 표기 | 직접 참여자 아님. 이용 조건 확인 필요(`OQ-05`) |
| `SH-07` | 실제 발전소·사업자 | 실명 발전소가 공정하고 사실대로 다뤄지는 것 | 직접 참여자 아님(`BR-11`) |

1순위 플레이어는 `SH-02` 발전소 직원·신입사원이다(`OQ-02` 결정됨). 따라서 용어는 현장 용어를 그대로 쓰되, 신입사원을 위해 용어 풀이(`ENT-24`)를 함께 제공한다.

### 2.1 역할과 권한 (결정됨 2026-12-16, `BR-40`·`BR-44`)

게임 안 사용자 역할은 플레이어 하나뿐이다(로그인 없음, `BR-36`). 나머지는 콘텐츠를 만들고 승인하는 운영 역할이다. 역할 코드는 검수 기록의 `reviewerRole`(`VO-15`) 값과 같다.

| ID | 역할 | 현재 담당 | 할 수 있는 일 | 할 수 없는 일 |
|---|---|---|---|---|
| `ROL-01` | 플레이어 | 익명 사용자(`ENT-14`) | 승인된 콘텐츠 플레이, 자기 진행도 보기·내보내기·가져오기·초기화, 콘텐츠 오류 신고 | 콘텐츠 수정, 다른 사람 기록 보기 |
| `ROL-02` | 작성자(`AUTHOR_SELF_CHECK`) | Claude Code | 시나리오·원칙·속성 연결·교훈·소리 자산 작성(AI 초안 사용 포함), 근거 검증·자체점검, 검수 요청(`ST-02`) | 자기 작성물 승인(`ST-03` 불가), 릴리스 포함 |
| `ROL-03` | 교차검증자(`CROSS_CHECK_APPROVER`) | 기획 어시스턴트 | 작성자와 독립적으로 검토, 승인·반려·수정 요청(`ST-03`~`ST-05`) | 같은 항목을 작성하고 승인하기, 소리 청취 검수 대신하기 |
| `ROL-04` | 최종 결정자(`OWNER_FINAL`) | 사용자(기획·제작자, `SH-01`) | 작성자·교차검증자 이견 결정, 정책 결정(제외 대상 등), 소리 자산 청취 검수 승인·반려, 폐기 결정(`ST-07`) | — |
| `ROL-05` | 릴리스 담당 | 작성자(`ROL-02`)가 수행 | 승인(`APPROVED`) 항목만 묶어 데이터셋 릴리스, `G3_RELEASE` 기록(`BR-33`) | 미승인 항목 포함 |

- 한 항목의 작성자와 교차검증자는 서로 달라야 한다(독립성).
- AI 역할(`ROL-02`, `ROL-03`)은 소리를 직접 듣지 못하므로 소리 자산은 `ROL-04` 청취 검수가 필수다(`BR-44`).

---

## 3. 유비쿼터스 언어(용어집)

코드 식별자는 영문(camelCase/PascalCase), 화면 문구는 한국어를 쓴다. 출처가 있는 정의는 출처를 표시했다. **문서·화면·코드 주석은 아래 한국어 표기를 정본으로 쓰고, 3.6절 "쓰지 않는 말"은 쓰지 않는다.**

### 3.1 원전·사건 도메인

| ID | 한국어 | English / 코드명 | 정의 |
|---|---|---|---|
| `GL-01` | 발전소(본부/부지) | Site / `site` | 같은 이름을 쓰는 원전 묶음. 예: 고리, 신고리, 한빛, 한울, 신한울, 월성, 신월성, 새울 [검증: OPIS 원전운전현황 검색] |
| `GL-02` | 호기 | Unit / `unit` | 개별 원자로 발전 단위. OPIS 사건 목록 표기 예: "한울1호기", 원전운전현황 표기 예: "Hanul-1" [검증] |
| `GL-03` | 노형 | Reactor type / `reactorType` | OPIS 분류값. 국내는 PWR(가압경수로), PHWR(가압중수로)만 확인 [검증] |
| `GL-04` | 노형 모델 | Reactor model / `reactorModel` | OPR1000, APR1400, CANDU 등 설계 모델명. 사용자 DB의 `plant_type` 값에 등장 [사용자데이터]. OPIS 원전운전현황 표에는 없음 → 출처 확인 필요 |
| `GL-05` | 운영 상태 | Operating status / `operatingStatus` | 원전운전현황 기준: 건설·시운전·운영·정지·보류 [검증: 검색 필터 값] |
| `GL-06` | 사건(사고·고장) | Incident / `incident` | OPIS "원전사고·고장현황"에 등재된 1건. 사건제목·일자·원인 등을 가짐 [검증]. 이 프로젝트의 표기는 "사건"이다. "사고·고장"은 OPIS 메뉴 이름·원문을 인용할 때만 쓴다 |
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
| `GL-34` | 보수적 의사결정 | Conservative decision-making | 불확실할 때 안전 쪽으로 판단. 한수원 모델 속성 **DM2 [보수적 성향]** "모든 종사자는 의사결정 시 원자력안전을 고려하여 보수적이고 신중함을 견지한다."에 대응 [사용자제공] |
| `GL-35` | STAR 자기확인 | STAR self-check (Stop-Think-Act-Review) | 인적오류 예방 도구. 원칙·속성 체계의 항목이 아니라 **실천 태그(`VO-12`)** 로 쓴다 [가정: 도구 정의 출처 추가 필요] |
| `GL-36` | 동료 확인 | Peer check | 작업자 행동을 동료가 확인. 실천 태그(`VO-12`) [가정: 출처 추가 필요] |
| `GL-37` | 절차서 준수 | Procedure use and adherence | 절차서 사용·준수. 한수원 모델 속성 **WP4 [절차 준수]** "모든 종사자는 프로세스, 절차 및 작업 지침을 준수한다."에 대응 [사용자제공] |
| `GL-38` | 보고 문화 | Reporting culture | 이상·실수를 숨기지 않고 보고. 원칙 **PI**(문제 확인·조치), **RC**(우려 제기 환경)와 연결되는 실천 태그(`VO-12`) [매핑은 제안] |
| `GL-39` | 안전문화 원칙 | Safety culture principle / `principle` | 이 게임의 기준 체계는 **한수원 원자력안전문화 10원칙·40속성**(사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반)이다. 원칙 코드 PA, QA, CO, LA, DM, WE, CL, PI, RC, WP (`VO-10`, `3.4`, `ENT-07`). INPO 원문의 "trait(특성)"는 이 게임에서 "원칙"으로 부른다. "특성"이라는 말은 쓰지 않는다 [사용자제공] |
| `GL-41` | 안전문화 속성 | Safety culture attribute / `attribute` | 각 원칙의 하위 속성. 코드는 `PA1`~`WP4` 형식. 총 40개(`VO-11`, `ENT-18`) [사용자제공] |
| `GL-44` | 속성 게임 적용 등급 | Attribute game tier / `gameTier` | 속성이 신입사원·현장 직원 관점과 OPIS 보고서 근거에 얼마나 맞는지에 따른 설계 등급: 핵심(A) / 보조(B) / 조직·배경(C) (`VO-14`, `3.5`) |
| `GL-45` | 작성·자체점검 / 교차검증 승인 | Author & self-check / Cross-check approval | 콘텐츠 승인 흐름의 두 단계. 작성자(`ROL-02`, Claude Code)가 작성·자체점검하고, 교차검증자(`ROL-03`, 기획 어시스턴트)가 독립적으로 교차검증해 승인한다(`BR-40`, `VO-15`) |
| `GL-42` | 실천 태그 | Practice tag / `practiceTag` | STAR, 동료 확인, 3-way 소통 등 현장 행동 도구. 원칙·속성과 별개의 보조 태그(`VO-12`) |
| `GL-43` | SCWE | Safety-Conscious Work Environment | 보복·위협·괴롭힘·차별에 대한 두려움 없이 안전 우려를 제기할 수 있는 작업 환경(INPO RC 정의) [검증] |
| `GL-40` | 교훈 | Lesson / `lesson` | 특정 사건에서 도출한, 원칙·속성과 연결된 짧은 학습 메시지(검수 필수, `ENT-09`) |
| `GL-72` | 운전경험(OE) | Operating experience / OE | 실제 운전 중 겪은 사건과 그 교훈. 이 게임은 국내 OE를 학습 재료로 쓴다. 속성 CL1 [운전 경험]과 연결 |
| `GL-74` | 알아본 원칙 | Explored principle / `explored` | 조직·배경(C) 원칙·속성처럼 점수 대상이 아닌 항목을 도감 방문·해설 열람으로 "알아봄" 표시한 상태(`BR-39`) |

### 3.3 게임 도메인(개념 — 구체 형태는 PRD에서 확정)

| ID | 한국어 | English / 코드명 | 정의 |
|---|---|---|---|
| `GL-50` | 사건 카드 | Incident card / `incidentCard` | 게임 화면에 나오는 사건 요약(OPIS 목록 값). 스테이지 소개(`GL-81`)와 사건 아카이브에서 보인다. 반드시 원 출처 링크 포함(`BR-02`). (v0.8: "브리핑 카드"는 "스테이지 소개의 사건 카드"로 바뀜) |
| `GL-51` | 시나리오 | Scenario / `scenario` | 실제 사건을 바탕으로 작성·검수하는 **콘텐츠 단위**. v0.8부터 스테이지(`GL-81`) 1개와 실제 기록 공개·교훈을 담는다(`ENT-10`). 플레이 단위는 스테이지다 |
| `GL-52` | 판단 지점 | Decision point / `decisionPoint` | **폐기(대체: `GL-85` 전조 블록)**. v0.7까지: 플레이어가 태도·행동을 선택하는 순간 |
| `GL-53` | 선택지 | Choice / `choice` | **폐기(대체: `GL-83` 원칙 타일, `GL-85` 전조 블록의 필수 원칙)**. v0.7까지: 판단 지점의 선택 항목(`ENT-12`) |
| `GL-54` | 피드백 | Feedback / `feedback` | 플레이 중·후 보여주는 설명. v0.8부터는 사실 카드(`GL-89`)와 교훈(`GL-40`)의 설명 문장을 말한다. 실제 사건 사실은 출처에서만 인용 |
| `GL-55` | 실제 기록 공개 | Reality reveal / `realityReveal` | 플레이 후 보고서에 적힌 실제 경과·원인·조치와 OPIS 분류값을 출처 기반으로 보여주는 단계(v0.7 이전 표기 "실제 경과 공개") |
| `GL-56` | 원칙 숙련도 | Principle mastery / `principleMastery` | 플레이어의 원칙별 진행 지표. 핵심(A)·보조(B) 속성 점수에서 계산(`ENT-16`, `BR-39`). v0.7 이전 표기 "특성 숙련도" |
| `GL-57` | 플레이어 | Player / `player` | 게임 사용자. 익명이며 로그인하지 않는다(`ROL-01`, `ENT-14`, `BR-36`) |
| `GL-58` | 콘텐츠 검수 게이트 | Content review gate / `reviewGate` | 사건 데이터·시나리오가 게임에 들어가기 전 작성·자체점검과 교차검증 승인을 거치는 단계(`VO-09`, `BR-40`) |
| `GL-59` | 효과음 | Sound effect / `sfx` | 버튼 탭, 카드 공개처럼 짧은 화면 동작에 맞춰 나는 0.1~3초 길이의 소리. 정보는 항상 화면 표시와 함께 전달하고 소리만으로 전달하지 않는다(`BR-43`) |
| `GL-60` | 배경음악 | Background music / `bgm` | 화면 구간(타이틀·메뉴, 브리핑·조사, 공개·성찰)에 깔리는 반복(loop) 연주곡. 보컬·내레이션 없음(`BR-42`) |
| `GL-61` | 오디오 큐 | Audio cue / `audioCue` | 게임 이벤트(예: 교훈 카드 획득)와 소리 자산을 잇는 이름표. 소리는 큐 ID(`VO-17`)로만 부른다 |
| `GL-62` | 라우드니스(LUFS) | Loudness / LUFS | 사람이 느끼는 음량을 재는 단위(EBU R128·ITU-R BS.1770). 소리 자산은 목표 라우드니스로 맞춘다(수치는 PRD `NFR-18`) |
| `GL-63` | 청취 검수 | Listening review | 사람이 실제로 들어 보고 톤·불쾌감·경보음 유사성을 판단하는 검수. 소리 자산 승인에 필수(`BR-44`) |
| `GL-64` | 교훈 카드 | Lesson card / `lessonCard` | 교훈(`GL-40`)을 사건×원칙·속성 단위 카드로 보여준 것. 스테이지를 마치고 실제 기록 공개를 본 뒤 얻는다(성공·실패 모두, `ENT-26`, `ST-25`, `BR-58`) |
| `GL-65` | 교훈 카드 도감(도감) | Lesson collection / `collection` | 얻은 교훈 카드를 10원칙·40속성 기준으로 모아 보는 화면. 못 얻은 카드는 실루엣 |
| `GL-66` | 원칙 레이더 | Principle radar / `principleRadar` | 원칙 숙련도(`GL-56`)를 10개 원칙 축으로 보여주는 그림 |
| `GL-67` | 브레이크포인트 | Breakpoint / `breakpoint` | **폐기(대체: `GL-85` 전조 블록 + `GL-86` 고리 진행)**. v0.7까지: 고리를 끊을 수 있었던 타임라인 카드와 원칙을 고르는 지점이자 컨셉 이름(`ENT-23`). 이제 "고리를 끊는" 일은 퍼즐 플레이 자체다 |
| `GL-68` | 타임라인 카드 | Timeline card / `timelineCard` | **폐기(대체: `GL-85` 전조 블록의 근거 사실, `GL-89` 사실 카드)**. v0.7까지: 보고서 근거 사실을 시간 순서로 한 장씩 보여주는 카드(`ENT-22`) |
| `GL-69` | 브리핑 | Briefing | **폐기(대체: `GL-81` 스테이지의 소개 단계 `INTRO`)**. v0.7까지: 시나리오 첫 단계(`ST-10`) |
| `GL-70` | 오늘의 OE | Today's OE / `dailyPick` | 날짜마다 하나씩 정해지는 추천 **스테이지** |
| `GL-71` | 코스 | Course / `course` | 정해진 순서로 묶은 스테이지 모음. 발전소 지도 위의 **경로**로 보인다(`ENT-25`, `ENT-30`) |
| `GL-73` | 가상 상황 | Fictional branch / `isFictional` | 실제 사건에 없던 선택지·분기. 화면에 "가상 상황"으로 구분한다(`BR-13`) |
| `GL-75` | 플레이 세션 | Play session / `playSession` | 플레이어가 스테이지 하나를 시작해 끝내거나 중단할 때까지의 한 번의 도전 기록(`ENT-15`, 상태는 `ST-17`~`ST-28`) |
| `GL-76` | 플레이어 관점 역할 | Player perspective / `role` | 시나리오에 붙는 현장 직무 표지. 운전원·정비원(`VO-19`). v0.8: 퍼즐 플레이 규칙에는 영향이 없고 스테이지 설명·필터용 표지로만 남긴다(`OQ-19`) |
| `GL-77` | 검수 상태 | Review status / `reviewStatus` | 콘텐츠 항목의 승인 진행 상태: 초안·검수 중·승인·반려·폐기(`VO-08`, 전이는 `ST-01`~`ST-08`) |
| `GL-78` | 근거(근거 인용) | Evidence / `evidence` | 사실 문장을 뒷받침하는 원문 쪽 번호와 원문 그대로의 인용(`BR-03`, `BR-14`) |
| `GL-79` | 데이터셋 릴리스 | Dataset release / `contentVersion` | 승인된 항목만 묶어 게임에 싣는 한 번의 배포 단위. 버전(contentVersion)과 원문 스냅샷 날짜를 가진다(`ENT-17`) |
| `GL-80` | 기획 어시스턴트 | Planning assistant | 교차검증자(`ROL-03`)를 맡는 AI 어시스턴트. "교차검증 담당"과 같은 말 |
| `GL-81` | 스테이지 | Stage / `stage` | 실제 사건 1건을 퍼즐 한 판으로 만든 **플레이 단위**. 소개 → 퍼즐 → 실제 기록 공개 → 교훈 카드 순으로 진행한다(`ENT-27`, `ST-17`~`ST-26`). 작성·검수 단위는 시나리오(`GL-51`) 1개와 1:1 |
| `GL-82` | 보드 | Board / `board` | 원칙 타일과 전조 블록이 놓이는 격자. 모바일 기준 가로 7칸 × 세로 8칸 [기본값 적용, 변경 가능]. 맨 아랫줄이 사건 발생선(`GL-87`) |
| `GL-83` | 원칙 타일 | Principle tile / `principleTile` | 안전문화 원칙(`VO-10`) 하나를 나타내는 타일. 한 스테이지는 5종(최대 6종)을 쓴다. 인접한 두 타일을 맞바꿔 같은 종류 3개 이상을 한 줄로 맞추면 사라진다. 종류의 정체는 원칙 코드이며(`BR-55`), 색은 식별의 보조일 뿐이다 |
| `GL-84` | 특수 타일 | Special tile / `specialTile` | 맞추기 모양에 따라 생기는 타일. **점검 라인**: 같은 종류 4개를 한 줄로 맞추면 생기고, 사라질 때 그 행 또는 열 전체를 지운다. **작업 중지**: L자·T자 또는 5개 한 줄로 맞추면 생기고, 사라질 때 주변 3×3을 지운다(`VO-23`, `BR-56`) |
| `GL-85` | 전조 블록 | Precursor block / `precursorBlock` | 보고서가 기술한 사건 경과 **사실 하나**(`ENT-28`)를 보드 위 막힌 칸으로 나타낸 것. 필수 원칙(`GL-94`)과 체력(1~2)을 가진다. 깨면 사실 카드(`GL-89`)가 나온다. "전조"는 게임 표현이며 그 사실이 사건의 원인이라고 판단한다는 뜻이 아니다(`OOS-03`, `BR-49`) |
| `GL-86` | 고리 진행 | Chain advance / `chainAdvance` | 이동(`GL-92`) N번마다 남은 전조 블록이 한 행씩 사건 발생선 쪽으로 내려가는 일. 사건이 이어져 간 흐름을 나타낸다 [기본값 N=3, 변경 가능] |
| `GL-87` | 사건 발생선 | Event line / `eventLine` | 보드의 맨 아랫줄. 전조 블록이 여기에 닿으면 고리가 이어진 것(`GL-95`)으로 본다 |
| `GL-88` | 별 | Stars / `stars` | 스테이지 성과 표시 1~3개. 남은 이동 횟수로만 정한다. 사건 등급·심각도와 무관하다(`BR-16`, `BR-53`) |
| `GL-89` | 사실 카드 | Fact card / `factCard` | 전조 블록이 깨질 때 나오는 짧은 카드. 블록의 사실 문장, "보고서 p.N", 근거 인용을 보여준다(`ENT-31`, `BR-49`). (v0.7 이전 문서가 타임라인 카드를 "사실 카드"라고도 부른 뜻은 폐기) |
| `GL-90` | 발전소 지도 | Plant map / `plantMap` | 발전소(`GL-01`)와 호기(`GL-02`)를 개념도로 그린 진행 화면. 호기마다 스테이지가 놓이고, 별로 다음 스테이지·호기가 열린다(`ENT-30`). 실제 배치와 다르다(`BR-57`) |
| `GL-91` | 지도 지점 | Map node / `mapNode` | 지도 위 스테이지 1개의 자리와 열림 상태 |
| `GL-92` | 이동 | Move / `move` | 인접한 두 타일을 맞바꾸는 1회 조작. 매치가 생기지 않으면 되돌리고 소모하지 않는다. 스테이지마다 이동 제한이 있다 [기본값 20~25, 변경 가능] |
| `GL-93` | 연쇄 | Cascade / `cascade` | 타일이 사라져 위의 타일이 내려온 뒤 새 매치가 저절로 생기는 일. 연쇄는 이동 1회로 센다 |
| `GL-94` | 필수 원칙(필수 코드) | Required code / `requiredCode` | 전조 블록을 깨려면 맞춰야 하는 원칙 타일 종류. 속성 코드(`VO-11`)로 지정하면 그 속성이 속한 원칙의 타일이 필수이고, 속성은 사실 카드·교훈에 표시된다(`BR-50`) |
| `GL-95` | 고리가 이어짐 | Chain completed / `chainCompleted` | 전조 블록이 사건 발생선에 닿거나 이동을 모두 쓰고도 블록이 남아 스테이지가 끝난 상태(`VO-22`). "실패"라는 말을 화면에 쓰지 않고 차분히 알린다(`BR-51`) |

### 3.4 안전문화 원칙·속성 체계 (결정됨 2026-12-16)

**정본(authoritative)**: **사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반**.
- 원문 사본: `docs/ref-khnp-safety-culture-model.md` (사용자가 2026-12-16 대화로 제공한 원문과 동일).
- 아래 표의 한국어 문장·속성명·영문 병기는 모두 이 원문을 **그대로** 옮긴 것이다(띄어쓰기 포함). 다른 출처에서 도출한 번역·명칭은 쓰지 않는다.
- 구조는 2단계: **SafetyCulturePrinciple(10)** → **SafetyCultureAttribute(40)** (`ENT-07`, `ENT-18`).
- 코드 표기: 속성 코드는 사용자 원문 표기인 **`PA1` 형식(점 없음)** 으로 통일한다. 이전 초안의 `PA.1` 표기는 쓰지 않는다.

| 번호 | 원칙 코드(`VO-10`) | 원칙 문장(한국어, 원문) | English | 속성 수 |
|---|---|---|---|---|
| 1 | PA | 모든 종사자는 원자력안전에 책임이 있다. | Personal Accountability | 3 |
| 2 | QA | 모든 종사자는 자만하지 않고 지속적으로 의문을 제기한다. | Questioning Attitude | 4 |
| 3 | CO | 모든 종사자는 원자력안전에 중점을 두고 의사소통 한다. | Safety Communication | 4 |
| 4 | LA | 리더는 원자력안전을 위한 의사결정과 행동으로 모범을 보인다. | Leadership Accountability | 8 |
| 5 | DM | 원자력안전에 관한 의사결정은 체계적이고 엄격해야 한다. | Decision Making | 3 |
| 6 | WE | 신뢰와 존중의 업무환경을 조성한다. | Respectful Work Environment | 4 |
| 7 | CL | 지속적으로 학습할 수 있는 분위기를 조성한다. | Continuous Learning | 4 |
| 8 | PI | 원자력안전에 영향을 줄 수 있는 문제를 즉시 확인하고 조치한다. | Problem Identification and Resolution | 4 |
| 9 | RC | 원자력안전에 관한 우려사항을 자유롭게 제기할 수 있는 안전중시 업무환경을 조성한다. | Environment for Raising Concerns | 2 |
| 10 | WP | 원자력안전 유지를 위한 작업 활동을 계획하고 관리하는 프로세스를 운영한다. | Work Processes | 4 |

#### 속성 40개 (원문 그대로)

**1. PA** 모든 종사자는 원자력안전에 책임이 있다.

| 속성 코드(`VO-11`) | 속성명 | 속성 문장(원문) |
|---|---|---|
| PA1 | [규정] | 모든 종사자는 원자력안전 규정 및 절차의 중요성을 인식하고 준수한다. |
| PA2 | [업무 책임의식] | 모든 종사자는 원자력안전을 위한 본인의 업무에 대해 책임을 이해하고 실천한다. |
| PA3 | [팀워크] | 모든 종사자는 원자력안전이 유지될 수 있도록 본인의 업무에 대해 조직 안팎으로 소통하고 협력한다. |

**2. QA** 모든 종사자는 자만하지 않고 지속적으로 의문을 제기한다.

| 속성 코드(`VO-11`) | 속성명 | 속성 문장(원문) |
|---|---|---|
| QA1 | [원자력의 특수성] | 모든 종사자는 복잡한 원자력기술이 예상치 못한 사건을 발생시킬 수 있음을 인식한다. |
| QA2 | [불확실성 확인] | 모든 종사자는 불확실할 경우 작업을 중단하고 작업 재개 전 리스크를 평가하고 관리한다. |
| QA3 | [가정상황 확인] | 모든 종사자는 어떤 사안이 정확하지 않다고 판단될 경우 의문을 제기하고 반대의견을 제시한다. |
| QA4 | [자만 방지] | 모든 종사자는 발생 가능한 실수, 잠재적인 문제 및 리스크를 인지하고 대비한다. |

**3. CO** 모든 종사자는 원자력안전에 중점을 두고 의사소통 한다.

| 속성 코드(`VO-11`) | 속성명 | 속성 문장(원문) |
|---|---|---|
| CO1 | [업무 소통] | 모든 종사자는 모든 업무 활동에서 원자력안전을 염두에 두고 소통한다. |
| CO2 | [의사결정 근거] | 리더는 운영 및 조직의 의사결정 근거에 대해 시의 적절하게 소통한다. |
| CO3 | [투명한 정보 공유] | 모든 종사자는 수직•수평 관계에 있는 직원 및 조직과 투명하고 솔직하게 정보를 공유하고 소통한다. |
| CO4 | [방침] | 리더는 원자력안전 최우선 방침을 수시로 전파하고 강조한다. |

**4. LA** 리더는 원자력안전을 위한 의사결정과 행동으로 모범을 보인다.

| 속성 코드(`VO-11`) | 속성명 | 속성 문장(원문) |
|---|---|---|
| LA1 | [자원] | 리더는 인력, 설비 및 예산 등의 자원이 원자력안전을 위해 이용 가능하도록 지원한다. |
| LA2 | [현장 순시] | 리더는 자주 현장을 방문하여 관찰, 코칭하고 규정과 방침을 준수하도록 강조한다. |
| LA3 | [인센티브, 보상 및 징벌] | 리더는 보상과 징벌이 원자력안전 정책에 부합되도록 하며 원자력안전을 최우선시 하는 행위와 성과를 강조한다. |
| LA4 | [전략적 안전방침] | 리더는 의사결정 시 원자력안전을 최우선으로 고려한다. |
| LA5 | [변화 관리] | 리더는 원자력안전 최우선 방침이 유지되도록 변화를 체계적으로 평가하고 관리한다. |
| LA6 | [역할, 책임 및 권한] | 리더는 원자력안전을 보장하기 위하여 역할, 책임 및 권한을 명확히 규정한다. |
| LA7 | [지속적 진단] | 리더는 다양한 모니터링 기법을 활용하여 원자력 안전을 지속적으로 진단한다. |
| LA8 | [리더의 솔선수범] | 리더는 원자력안전에 대한 본보기가 되도록 행동하고 실천한다. |

**5. DM** 원자력안전에 관한 의사결정은 체계적이고 엄격해야 한다.

| 속성 코드(`VO-11`) | 속성명 | 속성 문장(원문) |
|---|---|---|
| DM1 | [일관적 프로세스] | 모든 종사자는 의사결정 시 일관적이고 체계적인 방법을 사용한다. |
| DM2 | [보수적 성향] | 모든 종사자는 의사결정 시 원자력안전을 고려하여 보수적이고 신중함을 견지한다. |
| DM3 | [의사결정 책임] | 원자력안전에 대한 의사결정 시 개개인의 책임을 명확히 한다. |

**6. WE** 신뢰와 존중의 업무환경을 조성한다.

| 속성 코드(`VO-11`) | 속성명 | 속성 문장(원문) |
|---|---|---|
| WE1 | [분명한 존중] | 모든 종사자는 상호간 존엄과 존중으로 대한다. |
| WE2 | [의견 존중] | 모든 종사자가 원자력안전에 대한 의문을 제기하고 다른 의견을 제안할 수 있도록 격려하고 존중한다. |
| WE3 | [높은 신뢰] | 신뢰가 직원들 상호간 및 조직 전반에 형성되어 있다. |
| WE4 | [갈등 해소] | 공정하고 객관적인 방법을 통해 갈등을 해결한다. |

**7. CL** 지속적으로 학습할 수 있는 분위기를 조성한다.

| 속성 코드(`VO-11`) | 속성명 | 속성 문장(원문) |
|---|---|---|
| CL1 | [운전 경험] | 운전경험은 체계적이고 효과적으로 수집하고 분석하며 그 결과는 시의 적절하게 조치한다. |
| CL2 | [자체 진단] | 프로그램, 관행 및 성과에 대해 비판적이고 객관적인 평가를 정기적으로 수행한다. |
| CL3 | [벤치마킹] | 지식, 기술 및 안전성능을 지속적으로 향상시키기 위해 벤치마킹한다. |
| CL4 | [교육 훈련] | 높은 수준의 교육훈련을 통해 전문 인력을 양성하고 엄격한 원자력안전 기준을 강조한다. |

**8. PI** 원자력안전에 영향을 줄 수 있는 문제를 즉시 확인하고 조치한다.

| 속성 코드(`VO-11`) | 속성명 | 속성 문장(원문) |
|---|---|---|
| PI1 | [문제 파악] | 원자력안전에 대한 문제점 도출이 용이하도록 운영개선프로그램(CAP)을 운영한다. |
| PI2 | [문제 평가] | 문제에 대한 원인분석 및 시정조치를 원자력안전의 중요도에 맞게 철저히 평가한다. |
| PI3 | [문제 해결] | 원자력안전에 대한 문제를 중요도에 따라 시의 적절하고 효과적으로 조치한다. |
| PI4 | [경향 분석] | 운영개선프로그램 등에서 수집한 정보를 종합하여 주기적으로 경향을 분석한다. |

**9. RC** 원자력안전에 관한 우려사항을 자유롭게 제기할 수 있는 안전중시 업무환경을 조성한다.

| 속성 코드(`VO-11`) | 속성명 | 속성 문장(원문) |
|---|---|---|
| RC1 | [안전중시 업무환경 정책] | 원자력안전에 관한 우려사항을 제기 할 수 있도록 개인의 권리와 의무를 보장하는 정책을 시행한다. |
| RC2 | [안전건의 프로세스] | 원자력안전에 관한 우려사항을 자유롭게 제기하고 처리할 수 있는 독립적인 프로세스를 운영한다. |

**10. WP** 원자력안전 유지를 위한 작업 활동을 계획하고 관리하는 프로세스를 운영한다.

| 속성 코드(`VO-11`) | 속성명 | 속성 문장(원문) |
|---|---|---|
| WP1 | [작업 관리] | 원자력안전을 최우선적으로 고려하여 작업계획을 수립하고 시행하는 프로세스를 운영한다. |
| WP2 | [설계 여유도] | 설계 여유도 내에서 설비를 운영하고 변경 시에는 체계적이고 엄격한 프로세스를 적용한다. 특히, 핵분열물질 방어, 심층 방어 및 안전설비 유지 등에 주의를 기울인다. |
| WP3 | [문서화] | 문서 작성 및 관리는 완벽하고 정확하며 최신의 상태를 유지한다. |
| WP4 | [절차 준수] | 모든 종사자는 프로세스, 절차 및 작업 지침을 준수한다. |

#### 배경 자료 (참고용, 정본 아님)
- INPO 12-012 *Traits of a Healthy Nuclear Safety Culture*(2012년 12월), NRC 공개본: https://www.nrc.gov/docs/ml1303/ml13031a707.pdf — 10개 특성(traits)·40개 속성의 기반 문서. 특성을 개인/경영진/관리 체계 3개 범주로 나눈다.
- 김영갑(KHNP 중앙연구원), 한국원자력학회 2019 추계학술발표회 논문: https://www.kns.org/files/pre_paper/42/19A-155-%EA%B9%80%EC%98%81%EA%B0%91.pdf — 한수원이 2019년에 10개 원칙·40개 속성으로 개정했다는 배경.
- 사용자 제공 모델은 이후 개정본일 수 있다. 문구가 다르면 **사용자 제공 모델을 따른다**.


### 3.5 속성의 게임 적용 등급 (설계 제안 [가정])

목적: 1순위 플레이어가 **발전소 직원·신입사원**(`SH-02`)이므로, OPIS 사건 보고서의 사건 경과·원인·조치에서 **개인·작업 수준의 행동으로 근거를 찾기 쉬운 속성**을 게임의 중심에 둔다. 조직·리더 수준의 속성은 빼지 않고 보여주되 플레이의 초점이 되지 않게 한다.

**주의**: 아래 등급은 보고서 본문을 검토하기 **전**의 제안이다. 실제 분류는 시나리오 작성 과정에서 보고서 근거(`BR-14`)로 확인하며, 근거가 있는 속성은 등급과 상관없이 연결할 수 있다.

| 등급(`VO-14`) | 의미 | 게임 처리 |
|---|---|---|
| 핵심(A) | 개인·작업 행동 수준. 신입사원이 자기 행동으로 실천할 수 있고 보고서의 사건 경과에서 근거를 찾기 쉬움 | 판단 지점·브레이크포인트의 선택지, 교훈 카드, 숙련도의 중심. 신입 입문 코스 구성 |
| 보조(B) | 개인 행동과 조직 활동이 섞임. 보고서의 원인·시정조치·후속 조치 부분에서 주로 근거를 찾음 | 실제 기록 공개 뒤 "이 사건 이후 무엇을 바꿨나" 같은 교훈·해설에 주로 연결. 판단 지점에는 근거가 명확할 때만 |
| 조직·배경(C) | 리더·조직 수준(LA, RC, WE 대부분). 보고서가 조직 문제를 직접 서술하는 경우는 드묾 [가정] | 원칙 소개 화면·도감에 **표시는 하되**, MVP에서는 점수·숙련도 대상이 아님. 근거가 보고서에 있으면 해설로만 연결. 후순위 "리더 관점" 모드에서 판단 대상으로 확장 검토 |

| 속성 | 속성명 | 등급 |
|---|---|---|
| PA1 | [규정] | 핵심(A) |
| PA2 | [업무 책임의식] | 핵심(A) |
| PA3 | [팀워크] | 핵심(A) |
| QA1 | [원자력의 특수성] | 보조(B) |
| QA2 | [불확실성 확인] | 핵심(A) |
| QA3 | [가정상황 확인] | 핵심(A) |
| QA4 | [자만 방지] | 핵심(A) |
| CO1 | [업무 소통] | 핵심(A) |
| CO2 | [의사결정 근거] | 조직·배경(C) |
| CO3 | [투명한 정보 공유] | 핵심(A) |
| CO4 | [방침] | 조직·배경(C) |
| LA1 | [자원] | 조직·배경(C) |
| LA2 | [현장 순시] | 조직·배경(C) |
| LA3 | [인센티브, 보상 및 징벌] | 조직·배경(C) |
| LA4 | [전략적 안전방침] | 조직·배경(C) |
| LA5 | [변화 관리] | 조직·배경(C) |
| LA6 | [역할, 책임 및 권한] | 조직·배경(C) |
| LA7 | [지속적 진단] | 조직·배경(C) |
| LA8 | [리더의 솔선수범] | 조직·배경(C) |
| DM1 | [일관적 프로세스] | 보조(B) |
| DM2 | [보수적 성향] | 핵심(A) |
| DM3 | [의사결정 책임] | 보조(B) |
| WE1 | [분명한 존중] | 조직·배경(C) |
| WE2 | [의견 존중] | 보조(B) |
| WE3 | [높은 신뢰] | 조직·배경(C) |
| WE4 | [갈등 해소] | 조직·배경(C) |
| CL1 | [운전 경험] | 보조(B) |
| CL2 | [자체 진단] | 조직·배경(C) |
| CL3 | [벤치마킹] | 조직·배경(C) |
| CL4 | [교육 훈련] | 보조(B) |
| PI1 | [문제 파악] | 보조(B) |
| PI2 | [문제 평가] | 보조(B) |
| PI3 | [문제 해결] | 보조(B) |
| PI4 | [경향 분석] | 조직·배경(C) |
| RC1 | [안전중시 업무환경 정책] | 조직·배경(C) |
| RC2 | [안전건의 프로세스] | 조직·배경(C) |
| WP1 | [작업 관리] | 핵심(A) |
| WP2 | [설계 여유도] | 핵심(A) |
| WP3 | [문서화] | 핵심(A) |
| WP4 | [절차 준수] | 핵심(A) |

- **핵심(A)**: PA1, PA2, PA3, QA2, QA3, QA4, CO1, CO3, DM2, WP1, WP2, WP3, WP4
- **보조(B)**: QA1, DM1, DM3, WE2, CL1, CL4, PI1, PI2, PI3
- **조직·배경(C)**: CO2, CO4, LA1~LA8, WE1, WE3, WE4, CL2, CL3, PI4, RC1, RC2
- PI2(원인분석·시정조치 평가)와 PI3(시정조치)는 보고서의 원인·대책 부분에 근거가 자주 나올 것으로 보지만, 플레이어가 직접 선택하는 행동은 아니어서 보조(B)로 두었다. CL1(운전 경험)은 게임 자체가 "운전경험 학습"이라 결과 화면의 마무리 메시지로 쓴다.
- 원칙 단위 레이더(10축)는 유지하되, 조직·배경(C) 원칙(LA, RC 등)은 숙련도가 아닌 **"알아본 원칙" 표시**(도감 방문·해설 열람)로 진행을 보여줄 수 있다 [제안, PRD FR-18].
- 리더를 대상으로 한 속성(CO2, CO4, LA 전체)은 종사자를 "리더"로 부르며, 후순위 "리더 관점 모드"(팀장·관리자 역할 플레이)에서만 선택 대상으로 삼는다.

### 3.6 표기 통일표 (v0.7)

같은 뜻의 말이 여러 개 쓰이던 것을 하나로 정했다. 왼쪽 표기만 쓴다.

| 정본 표기 | 쓰지 않는 말 | 비고 |
|---|---|---|
| 사건 (`GL-06`) | 사고·고장(인용 외), 이벤트 | OPIS 메뉴·원문 인용 때만 "사고·고장" |
| 안전문화 원칙 / 속성 (`GL-39`, `GL-41`) | 특성, 특성 체계, 트레이트 | INPO 배경 설명에서 원문 "traits"를 소개할 때만 예외 |
| 원칙 숙련도 (`GL-56`) | 특성 숙련도, 숙련치 | 코드명 `principleMastery` |
| 실제 기록 공개 (`GL-55`) | 실제 경과 공개, 결과 공개, 정답 공개 | 단계 안 내용은 "실제 경과 요약"이라고 쓸 수 있다 |
| 스테이지 (`GL-81`) | 레벨, 판, 시나리오(플레이 단위로서) | 콘텐츠 작성·검수 단위만 "시나리오"(`GL-51`) |
| 전조 블록 (`GL-85`) | 장애물, 적, 몬스터, 위험 블록 | 사건을 적·몬스터로 표현하지 않는다(`BR-10`) |
| 사실 카드 (`GL-89`) | 근거 카드, 정보 카드 | v0.8: 전조 블록이 깨질 때 나오는 카드만 뜻한다 |
| 고리가 이어짐 (`GL-95`) | 실패, 게임 오버, 패배, 사고 발생 | 화면·문구에 "실패", "게임 오버"를 쓰지 않는다(`BR-51`) |
| 발전소 지도 (`GL-90`) | 월드맵, 스테이지 선택 화면 | |
| 이동 (`GL-92`) | 턴, 수 | |
| 판단 지점·타임라인 카드·브리핑·브레이크포인트 (`GL-52`, `GL-68`, `GL-69`, `GL-67`) | — | v0.8에서 폐기. 새 문서·코드에 쓰지 않는다(폐기 설명 인용만 허용) |
| 사건 카드 (`GL-50`) | 브리핑 카드, 사건 요약 카드 | 스테이지 소개에서는 "스테이지 소개의 사건 카드" |
| 교훈 카드 / 교훈 카드 도감 (`GL-64`, `GL-65`) | 학습 카드, 컬렉션 | 줄여서 "도감" 가능 |
| 원칙 레이더 (`GL-66`) | 특성 레이더, 레이더 차트(단독) | |
| 작성자 / 교차검증자 / 최종 결정자 (`ROL-02`~`ROL-04`) | 큐레이터, 검수자(역할 구분 없이), 승인자 | 담당: Claude Code / 기획 어시스턴트 / 사용자 |
| 검수 상태 값 초안·검수 중·승인·반려·폐기 (`VO-08`) | 대기, 보류, 완료 | 코드 `DRAFT`·`IN_REVIEW`·`APPROVED`·`REJECTED`·`RETIRED` |
| AI 초안 / AI 생성 음원 | (도구 이름을 도메인 규칙에 쓰기) | 실제 도구(Gemini, ElevenLabs)는 PRD 8장 |

---

## 4. 핵심 엔터티와 관계

### 4.1 엔터티 목록

| ID | 엔터티 | 핵심 속성(코드명) | 출처 | BC |
|---|---|---|---|---|
| `ENT-01` | Site(발전소) | siteId, nameKo, nameEn, aliasesKo[] | OPIS 원전운전현황 + 별칭표 | `BC-02` |
| `ENT-02` | Unit(호기) | unitId, siteId, unitNo, nameKo, nameEn(OPIS), reactorType, reactorModel?, grossMWe, netMWe, originalDesignNetMWe, supplier, constructionStart, operatingLicenseDate, firstCriticality, commercialOperation, shutdownDate?, operatingStatus, verifiedAt | OPIS 원전운전현황 [검증] | `BC-02` |
| `ENT-03` | Incident(사건) | incidentId, eventDateTime, facilityLabel, unitIds[], plantStateAtEvent, title, reactorPowerPct?, generatorOutputMWe?, systemSide, causeCategory, tripType, grade, status(확정/조사중), sourceRef, sourceDocumentId? | OPIS 사고·고장 목록 [검증] / 사용자 CSV·DB | `BC-01` |
| `ENT-04` | SourceDocument(보고서) | documentId, incidentId, fileName, format(pdf/hwp), localPath(로컬 전용), pageCount?, figures[] | 사용자 로컬 다운로드 [사용자데이터] | `BC-01` |
| `ENT-05` | CauseCategory(원인) | code, labelKo, definitionKo | OPIS 도움말 [검증] | `BC-01` |
| `ENT-06` | SystemCategory(계통·기기 분류) | systemCategoryId, labelKo, labelEn | 사용자 DB 파생 [사용자데이터] — 목록 확정 필요 | `BC-01` |
| `ENT-07` | SafetyCulturePrinciple(안전문화 원칙) | principleCode(`VO-10`), principleNo(1~10), statementKo(원칙 문장 원문), labelEn, sourceCitation = "사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반" | 사용자 제공 한수원 모델 [사용자제공] | `BC-03` |
| `ENT-08` | IncidentPrincipleLink(사건-원칙·속성 연결) | incidentId, principleCode, attributeCode(가급적 속성까지 지정), rationaleKo, evidenceQuote, evidencePage?, reviewStatus | 작성자(`ROL-02`) 작성 + 검수 | `BC-04` |
| `ENT-09` | Lesson(교훈) | lessonId, incidentId, principleCodes[], attributeCodes[], textKo, evidenceRefs[], reviewStatus | 작성자 작성(AI 초안 가능) + 검수 | `BC-04` |
| `ENT-10` | Scenario(시나리오) | scenarioId, incidentId, title, difficulty, role?(`VO-19`, 표지용), stageId(`ENT-27`), realityReveal(`GL-55`), lessonIds[], reviewStatus(`VO-08`), contentVersion. **v0.8: `timelineCardIds[]`·`decisionPointIds[]`·`breakpoint`는 폐기(대체: `stageId`와 `ENT-28`)** | 작성자 작성 + 검수 | `BC-04` |
| `ENT-11` | DecisionPoint(판단 지점) | **폐기(대체: `ENT-28` PrecursorBlock)**. v0.7까지: decisionPointId, scenarioId, promptKo, contextFacts[], choiceIds[] | — | `BC-04` |
| `ENT-12` | Choice(선택지) | **폐기(대체: `ENT-28`의 requiredCode, `ENT-16`의 갱신 규칙 `BR-58`)**. v0.7까지: choiceId, attributeEffects[], practiceTags[], feedbackKo, isFictional | — | `BC-04` |
| `ENT-13` | ReviewRecord(검수 기록) | reviewId, targetType, targetId, gate(`VO-09`), reviewerRole(`VO-15`), reviewer, decision(`VO-20`), note, reviewedAt, selfCheckReportRef?, contentHash(검수한 내용의 지문 — 승인 뒤 내용이 바뀌면 승인 무효, `ST-08`) | 운영 | `BC-04` |
| `ENT-14` | Player(플레이어) | localPlayerId(기기에서 생성한 무작위 ID), nickname?(기기에만 저장), createdAt | 런타임·**기기 내 저장만**(로그인 없음, 결정됨) | `BC-06` |
| `ENT-15` | PlaySession(플레이 세션) | sessionId, localPlayerId, stageId, scenarioId, contentVersion, step(`VO-21`), seed(시작 보드 결정값), movesUsed, brokenBlockIds[], result?(`VO-22`), stars?(0~3), sourceLinkOpened, startedAt, completedAt?. **v0.8: `choicesMade[]`·`breakpointPick?`·`step`의 `VO-18` 값은 폐기(대체: 위 필드)** | 런타임 | `BC-05` |
| `ENT-16` | PrincipleMastery(원칙 숙련도) | localPlayerId, principleCode, attributeScores{attributeCode: score}, score, updatedAt. v0.8: 깬 전조 블록의 필수 코드로 갱신(`BR-58`) | 런타임(파생) | `BC-06` |
| `ENT-17` | DatasetRelease(데이터셋 릴리스) | contentVersion, builtAt, sourceSnapshotDate, masterSetId(`opis_30yrs_list.csv`), counts, excludedIncidentIds[], checksum | 전처리 산출 | `BC-04` |
| `ENT-18` | SafetyCultureAttribute(안전문화 속성) | attributeCode(`VO-11`, 예: QA2), principleCode, labelKo(속성명, 예: "불확실성 확인"), statementKo(속성 문장 원문), gameTier(`VO-14`), sourceCitation | 사용자 제공 한수원 모델 [사용자제공] | `BC-03` |
| `ENT-19` | ExclusionRecord(제외 기록) | incidentId, reason(`VO-13`), evidence, decidedBy, decidedAt | 작성자 확인 + 최종 결정자(`ROL-04`) 결정 | `BC-04` |
| `ENT-20` | AudioCue(오디오 큐) | cueId(`VO-17`), kind(`VO-16`), triggerKo(재생 시점 설명), assetId, loop, defaultGainDb, visualPairKo(함께 보이는 화면 표시) | 설계 | `BC-08` |
| `ENT-21` | SoundAsset(소리 자산) | assetId, cueId, file(자산 위치), format, bytes, durationMs, loop, loudnessLufs, truePeakDbtp, provider(생성 서비스 이름), endpoint, modelId, params{...}, prompt, generatedAt, plan(생성 시점 이용 등급), licenseNote, reviewStatus(`VO-08`) | AI 생성 음원(`DS-10`) + 청취 검수 | `BC-08` |
| `ENT-22` | TimelineCard(타임라인 카드) | **폐기(대체: `ENT-28` PrecursorBlock의 factKo·evidence)**. v0.7까지: cardId, scenarioId, order, textKo, evidence{page, quote}, glossaryIds[] | — | `BC-04` |
| `ENT-23` | BreakpointKey(브레이크포인트 해설) | **폐기(대체: `ENT-28`의 requiredCode, 판정은 `BR-54`)**. v0.7까지: validCardIds[], validPrincipleCodes[], validAttributeCodes[], explanationKo, evidence[] | — | `BC-04` |
| `ENT-24` | GlossaryTerm(용어 풀이) | termId, termKo, definitionKo, sourceKind(보고서 인용/일반), source | 작성자 작성 + 검수 | `BC-04` |
| `ENT-25` | Course(코스) | courseId, titleKo, descriptionKo, scenarioIds[](순서; 각 시나리오의 스테이지가 지도 경로가 됨, `ENT-30`), unlockRule(앞 스테이지를 별 1개 이상으로 마치면 다음 열림, `BR-47`·`BR-59`) | 작성자 작성 + 검수 | `BC-04` |
| `ENT-26` | EarnedLesson(획득 교훈 카드) | localPlayerId, lessonId, earnedAt, count | 런타임·기기 내 저장 | `BC-06` |
| `ENT-27` | Stage(스테이지) | stageId, scenarioId, incidentId, boardCols·boardRows, tileKinds[](원칙 코드 5~6개, `VO-10`), precursorBlockIds[](`ENT-28`), moveLimit, advanceEvery(N), starThresholds{two, three}(남은 이동 기준), seed, reviewStatus(`VO-08`), contentVersion | 작성자 작성 + 검수 | `BC-04` |
| `ENT-28` | PrecursorBlock(전조 블록) | blockId, stageId, factKo, evidence{page, quote}(`GL-78`), requiredCode(원칙 코드 또는 속성 코드, `GL-94`), hp(1~2), startRow·startCol, order(표시 순서) | 작성자 작성 + 검수(사실은 보고서에서만, `BR-49`) | `BC-04` |
| `ENT-29` | StageProgress(스테이지 진행) | localPlayerId, stageId, attempts, bestStars(0~3), clearedAt?, lastResult?(`VO-22`) | 런타임·기기 내 저장 | `BC-06` |
| `ENT-30` | PlantMap(발전소 지도) | mapId, sites[{siteId(`ENT-01`), units[{unitId(`ENT-02`), nodes[{stageId, position, unlockRule}]}]}], routes[{courseId(`ENT-25`), stageIds[]}], drawingRef(개념도 그림, `BR-57`) | 작성자 작성 + 검수 | `BC-04` |
| `ENT-31` | FactCard(사실 카드) | blockId, factKo, evidence{page, quote}. `ENT-28`에서 파생되는 표시물이며 따로 저장하지 않는다. 플레이어가 깬 카드는 `ENT-15.brokenBlockIds`로 되짚는다 | 파생 | `BC-05` |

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
| `VO-08` | ReviewStatus | `DRAFT` 초안, `IN_REVIEW` 검수 중, `APPROVED` 승인, `REJECTED` 반려, `RETIRED` 폐기. 전이 규칙은 4.4절 | 설계 |
| `VO-10` | PrincipleCode | PA, QA, CO, LA, DM, WE, CL, PI, RC, WP (10개) | [사용자제공] 사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반 |
| `VO-11` | AttributeCode | PA1~PA3, QA1~QA4, CO1~CO4, LA1~LA8, DM1~DM3, WE1~WE4, CL1~CL4, PI1~PI4, RC1~RC2, WP1~WP4 (40개, `3.4`). 표기: 원칙 코드 + 숫자, **점 없음** | [사용자제공] |
| `VO-14` | GameTier | `CORE`(핵심 A), `SUPPORTING`(보조 B), `ORGANIZATIONAL`(조직·배경 C) — 설계 제안(`3.5`) | [가정] |
| `VO-15` | ReviewerRole | `AUTHOR_SELF_CHECK`(작성자 `ROL-02`), `CROSS_CHECK_APPROVER`(교차검증자 `ROL-03`), `OWNER_FINAL`(최종 결정자 `ROL-04`) | 결정됨 2026-12-16 |
| `VO-16` | AudioKind | `SFX`(효과음), `BGM`(배경음악) | 설계 |
| `VO-17` | AudioCueId | 효과음 `sfx.ui.tap`, `sfx.card.reveal`, `sfx.decision.select`, `sfx.feedback.insight`, `sfx.breakpoint.found`, `sfx.lesson.earned`, `sfx.radar.update` / 배경음악 `bgm.title`, `bgm.briefing`, `bgm.reveal` (초기 목록). **v0.8 추가 예정(PRD `FR-69`가 정본)**: 퍼즐용 큐(`sfx.tile.swap`, `sfx.tile.clear`, `sfx.tile.special`, `sfx.block.break`, `sfx.fact.card`, `sfx.stage.clear`, `sfx.stage.retry`). `sfx.decision.select`·`sfx.breakpoint.found`는 퍼즐에서 쓰지 않는다(ID는 유지, 재사용 안 함) | 설계 [기본값 적용, 변경 가능] |
| `VO-12` | PracticeTag | `STAR`, `PEER_CHECK`, `THREE_WAY_COMM`, `PROCEDURE_USE`, `STOP_WHEN_UNSURE`, `REPORT`, `PRE_JOB_BRIEF` (초기 목록) | [가정] 업계 통용 도구, 정의 출처 추가 필요. 원칙·속성 점수에는 반영하지 않음(`BR-38`) |
| `VO-13` | ExclusionReason | `FATALITY`(사망사고; 이전 이름 `FATALITY_OR_INJURY`는 폐기 — 부상만 있는 사건은 제외하지 않음), `UNDER_INVESTIGATION`, `NO_SOURCE_DOC`(시나리오만 제외), `OTHER` | 설계 |
| `VO-09` | ReviewGate | `G1_SOURCE`(출처·의미 검수), `G2_SCENARIO`(시나리오·교육 메시지), `G3_RELEASE`(데이터셋 릴리스) | 설계 — 사용자의 기존 H1~H4 게이트 방식을 참고한 제안 [가정] |
| `VO-18` | SessionStep | **폐기(대체: `VO-21` StageStep)**. v0.7까지: `BRIEFING`, `TIMELINE`, `DECISION`, `BREAKPOINT`, `REVEAL`, `RESULT` | 설계 |
| `VO-21` | StageStep | `INTRO` 스테이지 소개, `PLAYING` 퍼즐 플레이, `RESULT` 결과(별·고리가 이어짐 안내), `REVEAL` 실제 기록 공개, `LESSON` 교훈 카드. 전이는 4.4.2절 | 설계 [기본값 적용, 변경 가능] |
| `VO-22` | StageResult | `CLEARED` 모든 전조 블록을 깸, `CHAIN_COMPLETED` 전조 블록이 사건 발생선에 닿음, `MOVES_EXHAUSTED` 이동을 모두 쓰고 블록이 남음, `ABANDONED` 중단. `CHAIN_COMPLETED`와 `MOVES_EXHAUSTED`는 화면에서 모두 "고리가 이어졌습니다"(`GL-95`)로 안내하고, 두 값은 통계·밸런스 확인용으로만 구분한다 | 설계 |
| `VO-23` | TileKind | `PRINCIPLE`(원칙 타일, 값은 `VO-10` 코드), `INSPECTION_LINE_ROW`·`INSPECTION_LINE_COLUMN`(점검 라인, 지우는 방향), `WORK_STOP`(작업 중지) | 설계 |
| `VO-19` | PlayerPerspective | `operator` 운전원, `maintenance` 정비원 (MVP). 방사선관리·공통 관점은 후순위 | [기본값 적용, 변경 가능] PRD `PQ-07` |
| `VO-20` | ReviewDecision | `APPROVED` 승인, `REJECTED` 반려, `CHANGES_REQUESTED` 수정 요청 | 설계 |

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
    class SafetyCulturePrinciple { principleCode; principleNo; statementKo }
    class SafetyCultureAttribute { attributeCode; labelKo; statementKo; gameTier }
    class IncidentPrincipleLink { rationaleKo; evidenceQuote; reviewStatus }
    class Lesson { lessonId; textKo; reviewStatus }
    class Scenario { scenarioId; difficulty; contentVersion; reviewStatus }
    class DecisionPoint { decisionPointId; promptKo }
    class Choice { choiceId; attributeEffects; feedbackKo; isFictional }
    class ReviewRecord { gate; decision; reviewedAt }
    class Player { localPlayerId }
    class PlaySession { sessionId; contentVersion }
    class PrincipleMastery { score }
    class DatasetRelease { contentVersion; sourceSnapshotDate }

    Site "1" --> "1..*" Unit : has
    Incident "*" --> "1..*" Unit : occurredAt
    Incident "*" --> "1" CauseCategory : classifiedAs
    Incident "*" --> "0..*" SystemCategory : involves
    Incident "1" --> "0..1" SourceDocument : reportedIn
    Incident "1" --> "0..*" IncidentPrincipleLink
    IncidentPrincipleLink "*" --> "0..1" SafetyCultureAttribute
    SafetyCulturePrinciple "1" --> "2..8" SafetyCultureAttribute
    Lesson "*" --> "1" Incident : derivedFrom
    Lesson "*" --> "1..*" SafetyCultureAttribute : teaches
    Scenario "*" --> "1" Incident : basedOn
    Scenario "1" --> "1..*" DecisionPoint
    DecisionPoint "1" --> "2..*" Choice
    Choice "*" --> "0..*" SafetyCultureAttribute : affects
    ReviewRecord "*" --> "1" Scenario : reviews
    DatasetRelease "1" --> "*" Scenario : bundles
    Player "1" --> "*" PlaySession
    PlaySession "*" --> "1" Scenario
    Player "1" --> "*" PrincipleMastery
    PrincipleMastery "*" --> "1" SafetyCulturePrinciple
~~~

(ReviewRecord는 Incident·Lesson·IncidentPrincipleLink·SoundAsset에도 연결되지만 그림에서는 생략. 위 그림의 `DecisionPoint`·`Choice`와 관련 관계선은 v0.8에서 폐기됐다(아래 퍼즐 모델이 대체). `ENT-24`~`ENT-26`의 관계: Course 1 → 1..* Scenario, Player 1 → * EarnedLesson → 1 Lesson.)

**퍼즐 모델(v0.8)**:

~~~mermaid
classDiagram
    direction LR
    class Scenario { scenarioId; reviewStatus }
    class Stage { stageId; tileKinds; moveLimit; advanceEvery; starThresholds }
    class PrecursorBlock { blockId; factKo; evidence; requiredCode; hp }
    class FactCard { blockId; factKo; evidence }
    class PlantMap { mapId; sites; routes }
    class StageProgress { bestStars; attempts }
    class PlaySession { stageId; seed; movesUsed; result; stars }
    Scenario "1" --> "1" Stage : plays as
    Stage "1" --> "3..8" PrecursorBlock : contains
    PrecursorBlock "1" --> "1" FactCard : shows when broken
    PrecursorBlock "*" --> "1" SafetyCulturePrinciple : requires tile of
    Stage "*" --> "5..6" SafetyCulturePrinciple : uses as tiles
    PlantMap "1" --> "*" Stage : places
    PlantMap "*" --> "*" Unit : drawn from
    Player "1" --> "*" StageProgress
    StageProgress "*" --> "1" Stage
    PlaySession "*" --> "1" Stage
    PlaySession "*" --> "*" PrecursorBlock : brokeBlocks
~~~

전조 블록 수 3..8은 [가정, 스테이지당 근거 사실 수와 이동 제한에 맞춰 PRD `4.6`에서 조정].

### 4.4 상태 전이 규칙

#### 4.4.1 검수 상태(`VO-08`) — 대상: `ENT-08`, `ENT-09`, `ENT-10`(`ENT-27`·`ENT-28` 포함; v0.7의 `ENT-22`·`ENT-23`은 폐기), `ENT-24`, `ENT-25`, `ENT-30`, `ENT-21`

~~~mermaid
stateDiagram-v2
    [*] --> DRAFT : ST-01 작성
    DRAFT --> IN_REVIEW : ST-02 근거 검증 통과 + 자체점검 기록
    IN_REVIEW --> APPROVED : ST-03 교차검증 승인 (소리는 + 청취 승인)
    IN_REVIEW --> REJECTED : ST-04 반려
    IN_REVIEW --> DRAFT : ST-05 수정 요청
    REJECTED --> DRAFT : ST-06 다시 작성
    APPROVED --> RETIRED : ST-07 폐기 결정
    APPROVED --> DRAFT : ST-08 승인 뒤 내용 변경
    RETIRED --> DRAFT : ST-09 되살리기 결정
~~~

| ID | 전이 | 누가(`ROL-`) | 조건 | 결과 |
|---|---|---|---|---|
| `ST-01` | 없음 → `DRAFT` | 작성자 | 새 항목 작성. AI 초안도 항상 여기서 시작 | 릴리스 불가 |
| `ST-02` | `DRAFT` → `IN_REVIEW` | 작성자 | 근거 검증 실패 0건, 자체점검 완료, `AUTHOR_SELF_CHECK` 기록(`ENT-13`) | 교차검증 대기 |
| `ST-03` | `IN_REVIEW` → `APPROVED` | 교차검증자 (소리: + 최종 결정자) | 작성자와 다른 역할이 승인, `CROSS_CHECK_APPROVER` 기록. 소리 자산은 `OWNER_FINAL` 청취 승인 기록도 필요(`BR-44`). 이견이 있으면 최종 결정자가 정한다 | 다음 릴리스에 포함 가능(`BR-33`) |
| `ST-04` | `IN_REVIEW` → `REJECTED` | 교차검증자 또는 최종 결정자 | 사유(note) 필수 | 릴리스 불가 |
| `ST-05` | `IN_REVIEW` → `DRAFT` | 교차검증자 | 결정 `CHANGES_REQUESTED`, 수정 내용 note 필수 | 작성자가 고친 뒤 `ST-02`부터 다시 |
| `ST-06` | `REJECTED` → `DRAFT` | 작성자 | 반려 사유를 반영해 다시 작성 | `ST-02`부터 다시 |
| `ST-07` | `APPROVED` → `RETIRED` | 최종 결정자 | 사실 오류 확인, 제외 결정(`BR-12`) 등 | 다음 릴리스에서 빠짐. ID는 재사용하지 않음(`BR-05`) |
| `ST-08` | `APPROVED` → `DRAFT` | 작성자 | 승인된 내용을 바꾸면 기존 승인은 무효(contentHash 불일치) | `ST-02`부터 다시 |
| `ST-09` | `RETIRED` → `DRAFT` | 최종 결정자 | 폐기한 항목을 되살리기로 결정. 같은 ID를 쓴다 [기본값 적용, 변경 가능, `OQ-17`] | `ST-02`부터 다시 |

- `RETIRED`에서 나가는 전이는 `ST-09` 하나뿐이다.
- 데이터셋 릴리스(`ENT-17`)는 `APPROVED` 항목만 담고 `G3_RELEASE` 기록을 남긴다(`BR-33`).

#### 4.4.2 플레이 세션 단계(`VO-21`) — 대상: `ENT-15` (v0.8 교체)

v0.7의 `ST-10`~`ST-16`(브리핑·타임라인·판단 지점·브레이크포인트 흐름)은 **폐기**했다. 대체는 `ST-17`~`ST-28`이다.

~~~mermaid
stateDiagram-v2
    [*] --> INTRO : ST-17 지도에서 스테이지 선택
    INTRO --> PLAYING : ST-18 시작
    PLAYING --> PLAYING : ST-19 이동 처리 · ST-20 고리 진행
    PLAYING --> RESULT : ST-21 모든 블록 깸 (CLEARED)
    PLAYING --> RESULT : ST-22 블록이 사건 발생선에 닿음
    PLAYING --> RESULT : ST-23 이동 소진, 블록 남음
    RESULT --> REVEAL : ST-24 기록 보기
    RESULT --> PLAYING : ST-28 다시 도전 (고리가 이어진 경우)
    REVEAL --> LESSON : ST-25
    LESSON --> [*] : ST-26 지도로
    INTRO --> [*] : ST-27 나감
    PLAYING --> [*] : ST-27 나감(저장)
~~~

| ID | 전이 | 조건 | 규칙 |
|---|---|---|---|
| `ST-10`~`ST-16` | — | — | **폐기(대체: `ST-17`~`ST-28`)**. 번호는 재사용하지 않는다 |
| `ST-17` | 없음 → `INTRO` | 지도(`ENT-30`)에서 열린 스테이지를 고름 | 세션 생성, seed·contentVersion 기록(`BR-31`, `BR-52`). 원인·정지 유형·등급은 아직 보이지 않음(`BR-02`) |
| `ST-18` | `INTRO` → `PLAYING` | 플레이어가 시작 | 시작 보드는 seed와 스테이지 설정으로 결정되고, 이동 가능한 매치가 최소 1개 있다 |
| `ST-19` | `PLAYING` → `PLAYING` (이동 처리) | 인접한 두 타일을 맞바꿈 | 매치가 생기면 타일 제거·특수 타일 생성·낙하·연쇄를 끝까지 처리하고 이동 1회를 소모한다. 매치가 없으면 되돌리고 소모하지 않는다. 전조 블록 피해와 사실 카드는 `BR-54` |
| `ST-20` | `PLAYING` → `PLAYING` (고리 진행) | 이동 처리 뒤 소모한 이동 수가 N의 배수 | 남은 전조 블록이 한 행씩 내려간다. 같은 이동에서 `ST-21`이 먼저 성립하면 진행하지 않는다(`BR-54`). 이동 가능한 매치가 없으면 보드를 섞는다(`BR-55`) |
| `ST-21` | `PLAYING` → `RESULT` | 모든 전조 블록을 깸 | result=`CLEARED`, 별 계산(`BR-53`) |
| `ST-22` | `PLAYING` → `RESULT` | 전조 블록이 사건 발생선(`GL-87`)에 닿음 | result=`CHAIN_COMPLETED`. 차분한 안내(`BR-51`) |
| `ST-23` | `PLAYING` → `RESULT` | 이동을 모두 쓰고도 블록이 남음 | result=`MOVES_EXHAUSTED`. `ST-22`와 같은 안내 |
| `ST-24` | `RESULT` → `REVEAL` | 플레이어가 "실제 기록 보기"를 고름(`CLEARED`는 자동 안내) | 이때부터 원인·정지 유형·등급과 실제 경과를 보여준다(`BR-02`, `BR-16`). 깨지 못한 블록의 사실도 함께 보여준다(`BR-49`) |
| `ST-25` | `REVEAL` → `LESSON` | 실제 기록 공개를 마침 | completedAt 기록, 교훈 카드 획득(`ENT-26`, 같은 카드면 count +1), 원칙 숙련도 갱신(`BR-58`), 스테이지 진행 갱신(`ENT-29`) |
| `ST-26` | `LESSON` → 끝 | 교훈 카드를 확인 | 지도로 돌아가 열림 조건을 다시 계산한다(`BR-59`) |
| `ST-27` | `INTRO`·`PLAYING` → 중단 | 플레이어가 나감 | 현재 보드·이동 기록을 기기에 저장(`BR-36`). 이어하면 같은 상태에서 다시 시작. `RESULT` 전에 중단한 세션은 미완료로 남고 별·교훈 카드를 주지 않는다. 스테이지마다 미완료 세션은 최대 1개 |
| `ST-28` | `RESULT` → `PLAYING` | 고리가 이어진 뒤 "다시 도전" | 새 세션을 만들고 attempts +1, 같은 시작 보드로 시작한다 [기본값 적용, 변경 가능, `OQ-20`]. 실제 기록은 지도나 아카이브에서 언제든 볼 수 있고(`BR-51`), 교훈 카드는 실제 기록 공개를 마쳐야 얻는다 |

---

## 5. 데이터 소스와 필드 매핑

### 5.1 데이터 소스

| ID | 소스 | 접근 방식 | 확인 결과 |
|---|---|---|---|
| `DS-01` | OPIS 원전사고·고장 검색 https://opis.kins.re.kr/accident/SearchAccidentFailPresent.do | 서버 렌더링 HTML 표(페이지당 10건), 검색 파라미터: 시작/종료 일자(연·월·일), 호기 코드(`searchPwrStnUnitCd`), 사건명(`searchEventNm`). 상세는 팝업 `/accident/AccidentFailPresentDetailPop.do` | [검증] 2026-12-16. 열: 순번, 시설, 일자, 원전상태, 사건제목, 원자로 출력, 발전기 출력, 계통, 원인, 정지유형, 등급. 연도 필터 1997~2026 |
| `DS-02` | OPIS 원전운전현황 검색 https://opis.kins.re.kr/operation/SearchNationNuclearOperationPresent.do | 서버 렌더링 HTML(전 세계 원전, 페이지 단위). 원전명 검색(`searchPlantNm`)으로 국내 호기 확인 | [검증] 열: 국가명, 원전명, 노형, 총용량, 순용량, 최초설계순용량(MWe), 원자로 공급자, 착공일, 운영허가일, 임계일, 상업운전일, 정지일, 운영 상태, 상세 정보. 국내 32개 호기 확인(부록 A) |
| `DS-03` | **정본(master) 사건 집합** — 사용자 로컬: `opis_30yrs_list.csv` (결정됨 2026-12-16). 저장소 사본: `data-src/opis/opis_30yrs_list.csv` | 읽기 전용 확인 | [사용자데이터] 472행, 사건일 1996-01-23 ~ 2025-09-19. 열: 순번, 시설, 발생일자, 원전 상태, 사건제목, 원자로출력(%), 발전기 출력(MWe), 계통, 원인, 정지 유형, 등급, 다운로드 완료 여부(완료 384 / 완료(HWP) 3 / 미등록 85) |
| `DS-04` | 사용자 로컬: 원인별 폴더의 PDF/HWP(계측 결함, 기계 결함, 기타, 외부 영향, 인적 오류, 전기 결함). 보관 사본: 별도 원천 자료 저장소(PDF 393 + HWP 3, 개발 완료 후 앱 저장소로 원복, `BR-41`) | 파일명 `YYYY-MM-DD_사건제목.pdf|hwp` | [사용자데이터] 6개 폴더 내 pdf/hwp 396개 집계(하위 폴더 구조는 미확인) |
| `DS-05` | 사용자 로컬: `cause_mapping.json` | 파일명(확장자 유무 2가지 키) → 원인 분류 | [사용자데이터] |
| `DS-06` | 사용자 로컬: `opis_knowledge.db` (SQLite, 테이블 `incidents`, `diagrams`, FTS5 색인) | 읽기 전용 스키마 확인 | [사용자데이터] `incidents` 열: incident_id, seq, date, datetime_raw, year, era, facility, plant_name, unit, plant_type, plant_state, rx_power, gen_power, system_col, category, system_category, trip_type, ines_grade, title, pdf_filename, has_local_pdf, diagram_count, detected_tags_json, linked_diagrams_json, sections_json, qa_pairs_json, drill_scenario_json, self_quiz_json |
| `DS-07` | 사용자 로컬 JSONL: `master_incidents_811.jsonl`(811줄), `educational_knowledge_base.jsonl`(818), `educational_graph_cot_v1.jsonl`(811), `distilled_diagram_graphs_v1.jsonl`(1,736), `metadata.jsonl`(저장소 루트, 72줄) | 키 이름만 확인 | [사용자데이터] 키 예: qa_pairs, drill_scenario, self_quiz, system_causal_graph, branching_decision_tree, nodes/edges. **내용의 정확성은 미검증** — AI 생성 가능성이 있어 게임 사실 출처로 바로 쓰지 않음(`BR-03`) |
| `DS-08` | 안전문화 정의 | IAEA INSAG-4 정의(IAEA GNSSN 발표자료), 개개인의 자세 3요소(SNU Atomic Wiki "원자력 안전문화 구성요소") | [검증] 정의·3요소. 그 외 HU 도구(STAR 등)는 출처 추가 필요 |
| `DS-09` | 안전문화 원칙·속성 체계(**정본**) | 사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반 — `docs/ref-khnp-safety-culture-model.md` | [사용자제공] 10원칙·40속성(`3.4`). 배경: INPO 12-012(NRC 공개본), KHNP 2019 KNS 논문 |
| `DS-10` | AI 소리 생성 서비스(사전 생성 전용) — 효과음·배경음악 생성 | 작업자 PC에서만 호출(`BR-45`). 구체 서비스·API·이용 조건 출처는 PRD 8.3절(`AI-10`~`AI-13`)·8.4절 | [검증] 2026-12-16 공식 문서 확인(출처 목록은 PRD 8.4절). 생성물은 사실 자료가 아니라 표현 자산이다 |

> **정본 결정(2026-12-16)**: 사건 정본은 `DS-03` CSV 472행(1996-01-23~2025-09-19)이다. 로컬 파일(396개)·`master_incidents_811.jsonl`·SQLite는 정본이 아니며, CSV 행과 매칭될 때만 원문·보조 자료로 쓴다(`BR-35`). CSV 이후 OPIS에 올라온 2026년 사건과 "(조사중)" 사건은 MVP 범위 밖이다. CSV 다운로드 상태: 완료(PDF) 384, 완료(HWP) 3, 미등록 85 → 원문이 없는 행은 시나리오로 만들지 않는다(`BR-37`). 저장소 사본 PDF 파일 수(393)는 CSV "완료" 행 수(384)와 다르다. 게임에서 쓰는 수는 CSV 행 기준이다.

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
| `FM-13` | sourceDocument | — | 다운로드 완료 여부 | pdf_filename, has_local_pdf | 원문 PDF는 저장소에 커밋 가능(결정됨, `BR-41`), 앱 번들에는 탑재하지 않음 |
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
| `BR-02` | **출처 연결 필수**: 모든 사건 카드(`GL-50`)와 실제 기록 공개(`GL-55`)는 sourceRef(`FM-12`)를 갖고, 화면에 "OPIS 원문 보기" 링크와 출처 표기(KINS OPIS, 사건일자, 제목)를 보여준다. sourceRef가 없으면 게임에 실릴 수 없다. |
| `BR-03` | **파생 데이터 구분**: `DS-06`·`DS-07`의 요약·QA·인과 그래프·훈련 시나리오는 "초안 재료"일 뿐이다. 게임에 쓰려면 원문(`ENT-04`)의 근거 인용(evidenceQuote, 쪽수)과 함께 검수(`G1_SOURCE`)를 통과해야 한다. |
| `BR-04` | **공식 분류 우선**: 원인·계통·정지 유형·등급은 OPIS 표기를 정본으로 한다. 폴더명·cause_mapping·DB 값과 다르면 OPIS 값을 쓰고 차이를 전처리 리포트에 남긴다. |
| `BR-05` | **안정 ID**: incidentId, unitId, principleCode·attributeCode, scenarioId는 결정적으로 생성되고 데이터셋 버전이 바뀌어도 유지된다(플레이 기록 호환). |
| `BR-06` | **미확정 사건**: 원인·계통이 "조사중"이거나 등급이 "평가예정"인 사건은 시나리오 대상에서 제외한다. 카드에 표시할 경우 "조사중" 배지를 달고 결과·원인을 서술하지 않는다. |
| `BR-07` | **복수 호기 사건**: "외 N개 호기" 사건은 원문에서 호기 목록을 확인하기 전까지 대표 호기만 연결하고 isMultiUnit=true로 표시한다. |
| `BR-08` | **명칭 별칭**: 과거 명칭(예: 파일명·제목의 "영광", "울진", "신고리 3호기")은 별칭표로 현재 호기에 연결하되, 사건 제목 원문은 바꾸지 않는다. 별칭표의 각 항목은 근거를 남긴다. [별칭 대응 관계는 검증 필요 `OQ-07`] |
| `BR-09` | **상태 어휘 분리**: 사건 당시 상태(`VO-03`, 예: 고리1호기 2020년 사건의 "폐로")와 현재 운영 상태(`VO-02`, 예: Kori-1 "정지")는 다른 어휘다. 서로 변환하지 않는다. |

### 6.2 교육·표현

| ID | 규칙 |
|---|---|
| `BR-10` | **비선정성**: 폭발·공포 연출, 과장 수식어, 재난 영화식 연출을 쓰지 않는다. 결과 표현은 출처의 사실 수준을 넘지 않는다. |
| `BR-11` | **실명 존중**: 실제 발전소·조직을 조롱하거나 비난하는 연출을 하지 않는다. 개인(운전원 등)을 특정하거나 실명을 쓰지 않는다. 초점은 개인 탓이 아니라 태도·시스템·문화다. |
| `BR-12` | **사망사고 완전 제외(결정됨 2026-12-16; 같은 날 범위 조정 — 부상만 있는 사건은 포함 가능)**: 사망사고(인명 사망) 사건은 게임의 어떤 화면·모드·데이터셋(카드, 시나리오, 도감, 통계, 검색)에도 넣지 않는다. 데이터셋을 만들 때 `ExclusionRecord`(`ENT-19`, 사유 `FATALITY`)로 기록하고 릴리스 JSON에서 뺀다. 제목 키워드(인명, 사망, 부상, 안전사고 등)와 원문 전체 검색("사망", "별표 1.7")으로 후보를 뽑고 원문으로 확정한다. 확정 제외 4건: 2014-01-06 한빛5, 2014-09-27 월성3, 2017-08-31 신고리1, 2007-03-31 영광3(모두 사망 확인). 유지: 2007-05-07 영광2, 2019-03-08 한울6(부상만), 2016-07-25 한울5(부상만 — 사용자 확인(2026-12-16), 보고서 PDF 없음; 결정 2026-12-16. 원문이 없어 시나리오 대상은 아니고 사건 카드·아카이브에만 쓸 수 있다, `BR-37`). 근거 쪽수는 `OQ-14`. |
| `BR-13` | **가상 요소 표시**: 실제 사건에 없던 가상 분기·가상 요소는 isFictional=true로 두고 화면에 "가상 상황"으로 구분한다. 실제 기록 공개(`GL-55`)와 섞지 않는다. (v0.8: 퍼즐 스테이지에는 가상 분기가 없어 지금은 적용 대상이 없다. 전조 블록·사실 카드는 모두 실제 기록이므로 가상 요소를 넣지 않는다. 가상 요소를 도입하면 이 규칙을 적용한다) |
| `BR-14` | **원칙·속성 연결 근거**: 사건-원칙·속성 연결(`ENT-08`)은 원문 근거(인용·쪽)와 근거 설명이 있어야 승인된다. 원인이 "기계 결함"이어도 원칙·속성 연결은 가능하지만(예: 이상 징후 보고) 근거가 필수다. |
| `BR-15` | **정답 강요 금지**: 사실 카드·교훈의 설명은 "왜 이 태도가 안전에 도움이 되는가"를 설명하며, 실제 종사자를 깎아내리는 정답/오답 표현을 피한다. (v0.8: 퍼즐의 맞음·틀림은 타일 규칙의 결과일 뿐 사람의 판단에 대한 평가가 아니다. 이동이 매치를 만들지 못해도 "오답"·"실수" 표현을 쓰지 않는다) |
| `BR-16` | **등급 표현**: 등급은 OPIS 값 그대로 표시하고, INES 의미 설명은 공식 문구를 인용할 때만 쓴다. 등급을 게임 난이도나 "위험 점수"로 바꾸지 않는다. |

### 6.3 AI 사용 (도구는 PRD 8장)

| ID | 규칙 |
|---|---|
| `BR-20` | AI(텍스트 생성)는 **승인된 데이터를 입력으로 받아 다시 표현**(쉬운 말 요약, 피드백 문장 다듬기 등)할 때만 쓴다. 사실 질문에 자유 생성으로 답하지 않는다. |
| `BR-21` | 사전 생성 우선: 게임 콘텐츠는 게임에 싣기 전에 작업자 PC에서 만들고 검수한 뒤 승인된 데이터셋으로 탑재한다. 런타임 생성은 PRD에서 명시 승인된 기능만 허용한다. |
| `BR-22` | 런타임 AI 출력에는 "AI 생성" 표시를 하고, 입력에 없던 숫자·날짜·고유명사가 출력에 나오면 버린다(검증기). |
| `BR-23` | AI 서비스 접근 키 같은 비밀값은 서버 쪽 비밀 저장소에만 두고 플레이어 기기로 내려보내지 않는다. 구체 저장 방법은 PRD `AI-05`·`NFR-07` |

### 6.4 데이터·배포

| ID | 규칙 |
|---|---|
| `BR-30` | 게임은 실행 중에 OPIS에 접속하지 않는다. 데이터는 작업자 PC에서 미리 처리·검수해 승인된 데이터셋(`ENT-17`)으로만 싣는다. |
| `BR-31` | 데이터셋에는 contentVersion과 sourceSnapshotDate가 있어야 하며, 플레이 기록(`ENT-15`)은 사용한 contentVersion을 저장한다. |
| `BR-32` | (개정 2026-12-16) 원문 PDF는 저장소에 커밋할 수 있다(`BR-41`). 원문(PDF·HWP)은 게임에 싣지 않고, 게임은 승인된 데이터셋만 읽는다. 사용자 PC의 절대경로는 저장소·게임에 남기지 않는다. |
| `BR-33` | 검수(`VO-09`)를 통과(`APPROVED`)한 항목만 릴리스 데이터셋에 포함된다. 릴리스 시 `G3_RELEASE` 기록이 필요하다. |
| `BR-35` | **정본 사건 집합**: 게임에 쓰는 사건은 `opis_30yrs_list.csv` 472행 중에서만 고른다. 다른 자료(SQLite, JSONL, 폴더)는 CSV 행과 (일자+시설+제목)으로 매칭될 때만 보조 자료로 쓴다. |
| `BR-36` | **기기 내 진행도 저장**: 로그인 없음. 진행도·설정은 플레이어 기기의 브라우저 저장소에만 두고 서버로 보내지 않는다. 서버 쪽 계정·기록 저장은 MVP에서 쓰지 않는다. 저장 데이터에는 형식 버전을 두고 contentVersion이 바뀌어도 읽을 수 있게 한다. 구체 저장 방식은 PRD `FR-30` |
| `BR-37` | **원문 없는 사건**: CSV에서 원문이 "미등록"인 사건은 시나리오(`ENT-10`)로 만들지 않는다. 사건 카드로 보여줄 때도 OPIS 목록 값만 쓴다. HWP 3건은 수동 변환 후 검수되기 전까지 같은 취급. |
| `BR-40` | **콘텐츠 승인 흐름(결정됨 2026-12-16)**: ① 작성자(`ROL-02`, Claude Code)가 콘텐츠(시나리오·연결·교훈·용어·코스)를 작성하고 자체점검(근거 검증, 규칙 준수)한 뒤 `ReviewRecord`(`reviewerRole=AUTHOR_SELF_CHECK`)를 남긴다 → ② 교차검증자(`ROL-03`, 기획 어시스턴트)가 **독립적으로 교차검증**해 승인/반려하고 `ReviewRecord`(`reviewerRole=CROSS_CHECK_APPROVER`)를 남긴다 → ③ 이견이나 정책 판단이 필요하면 최종 결정자(`ROL-04`, 사용자, `OWNER_FINAL`)가 결정한다. 자체점검만 통과한 항목은 릴리스하지 않는다(`BR-33`). 상태 전이는 4.4.1절 |
| `BR-41` | **원문 보관 위치(결정됨 2026-12-16, 개정)**: OPIS 사건 보고서 PDF·HWP는 공개 자료이므로 저장소에 보관해도 된다. 개발 기간에는 실행 플랫폼 가져오기 제약(파일 수 제한·바이너리 손상 보고) 때문에 게임 저장소와 **분리된 원천 자료 저장소**에 두고, **개발 완료 후 게임 저장소로 원복**한다. 정본 사건 목록(`DS-03`)은 게임 저장소에 둔다. 게임은 원문을 읽지 않고 승인된 데이터셋만 쓴다(`BR-30`). 비밀값은 계속 커밋 금지(`BR-34`). 저장소 이름·경로는 PRD `PQ-11` |
| `BR-39` | **조직·배경 속성 처리**: `ORGANIZATIONAL`(C) 속성은 MVP에서 숙련도 점수 대상이 아니며, 원칙 소개·도감·해설에 표시한다. 보고서에 근거가 있을 때만 해설에 연결한다(`3.5`). |
| `BR-38` | **원칙·속성 체계 고정**: 사건-원칙·속성 연결과 선택지 효과는 `VO-10`/`VO-11` 코드만 쓰고, 원칙·속성 문구는 사용자 제공 한수원 모델 원문과 글자 단위로 일치해야 한다(데이터 테스트). 실천 태그(`VO-12`)는 표시·필터용이며 점수 계산에 쓰지 않는다. |
| `BR-34` | 비밀값(예: 클라우드 서비스 계정 키, AI 서비스 키)은 저장소에 절대 커밋하지 않는다. (참고: 기존 opis-assets 루트에 키 파일이 있음 — 새 저장소로 복사 금지) |
| `BR-47` | **코스 순서**(v0.8 개정): 코스(`ENT-25`)의 첫 스테이지는 처음부터 열려 있고, n번째 스테이지를 별 1개 이상으로 마치면(`ST-25`) n+1번째가 열린다. 코스는 지도 위 경로로 보인다. 코스 밖에서 고른 스테이지(오늘의 OE, 아카이브)는 잠기지 않는다 [기본값 적용, 변경 가능]. 호기·발전소 단위 열림은 `BR-59` |
| `BR-48` | **폐기(대체: `BR-54` 전조 블록 깨기 판정)**. v0.7까지: 브레이크포인트 선택을 검수된 정답 집합(`ENT-23`)과 비교해 "일치"로 판정 |

### 6.5 소리(효과음·배경음악)

| ID | 규칙 |
|---|---|
| `BR-42` | **차분한 톤, 경보음 모방 금지**: 소리는 차분하고 절제된 교육용 톤으로 만든다. 다음은 쓰지 않는다: 사이렌·클랙슨·경보 혼, 주제어실 경보(annunciator)나 비상 대피 신호처럼 들리는 반복 비프·고음 경고음, 폭발·굉음·붕괴음, 비명·심장박동 같은 공포 연출, 실제 경보로 착각할 수 있는 소리. 사건과 연결된 장면(브리핑·공개)에서는 사건을 소리로 재현하지 않는다(물 소리, 기계 파손음 등으로 사고 장면을 묘사하지 않음, `BR-10`·`BR-12`). MVP에는 보컬·내레이션을 넣지 않는다 [기본값 적용, 변경 가능]. |
| `BR-43` | **소리만으로 정보 전달 금지**: 모든 효과음은 같은 의미의 화면 표시(텍스트·아이콘·움직임)와 함께 나온다. 소리를 꺼도 게임 진행과 이해에 지장이 없어야 한다(WCAG 1.3.3). |
| `BR-44` | **소리 자산 승인 흐름**: `BR-40` 흐름에 **사람 청취 검수**를 더한다. ① 작성자가 생성·자동 점검(길이, 용량, 라우드니스, 피크, 무음·클리핑, 프롬프트 금지어)하고 `AUTHOR_SELF_CHECK` 기록 → ② 교차검증자가 프롬프트·자산 기록·규칙(`BR-42`) 교차검증(`CROSS_CHECK_APPROVER`) → ③ **최종 결정자(사용자)가 직접 들어 보고 승인(`OWNER_FINAL`, 청취 검수 `GL-63`)**. AI 역할은 소리를 실제로 듣지 못하므로 ③은 생략할 수 없다. 승인(`APPROVED`)된 자산만 게임의 소리 목록(오디오 매니페스트)에 들어간다. |
| `BR-45` | **AI 생성 음원은 사전 생성 전용**(v0.7 이전 제목 "ElevenLabs는 로컬 전처리 전용"): 소리는 작업자 PC에서만 미리 만든다(AI 초안과 같은 원칙, `BR-21`). 게임(클라이언트·서버)은 실행 중에 소리 생성 서비스를 호출하지 않는다. 생성 서비스 키는 작업자 PC에만 두고 게임 서버의 비밀 저장소·플레이어 기기·저장소에 넣지 않는다(`BR-23`, `BR-34`). 구체 서비스와 키 이름은 PRD `AI-10` |
| `BR-46` | **이용 조건 기록**: 각 소리 자산에는 생성 시점의 제공자·모델·플랜 확인 결과와 이용 조건 메모(licenseNote)를 남긴다. 현재 이용 조건은 비상업 이용과 출처 표기를 요구하므로, 정보 화면과 소리 고지 문서에 생성 서비스 출처를 표기하고 생성 시점 이용 등급을 기록한다(`OQ-16`). 저장소의 소리 파일은 재사용 허락 대상이 아님을 소리 고지 문서에 밝힌다(음원 라이브러리 배포 금지 조항 대응). 구체 표기 문구와 파일은 PRD `AI-13` |

### 6.6 퍼즐 스테이지·발전소 지도 (v0.8 신규)

수치는 모두 **[기본값 적용, 변경 가능]** 이며 PRD 4.6절이 정본 표를 갖는다. 도메인은 규칙의 이유와 불변식만 정한다.

| ID | 규칙 |
|---|---|
| `BR-49` | **전조 블록은 근거 사실에서만 만든다**: 전조 블록(`ENT-28`)은 승인된 시나리오의 근거 사실 하나에서 만들며, 사실 문장·쪽·원문 인용을 모두 가진다(`BR-01`, `BR-03`). 보고서에 없는 경과를 블록으로 만들지 않는다. 블록의 위치·체력·필수 코드는 게임 설계 값이라 사실이 아니지만, 사실 카드(`GL-89`)에 보이는 문장은 근거가 있는 것만이다. "전조"는 게임 표현일 뿐 그 사실을 사건의 원인이라고 단정하지 않는다(`OOS-03`). 깨지 못한 블록의 사실도 실제 기록 공개에서 보여준다(`ST-24`) |
| `BR-50` | **필수 코드는 유효해야 한다**: 전조 블록의 필수 코드(`GL-94`)는 `VO-10`/`VO-11`에 있는 코드이고, 같은 사건의 원칙·속성 연결(`ENT-08`, 근거 있음 `BR-14`) 안에서 골라야 한다. 필수 코드의 원칙은 그 스테이지의 타일 종류(`ENT-27.tileKinds`)에 들어 있어야 한다(깰 수 없는 블록 금지). 조직·배경(C) 속성은 필수 코드로 쓰지 않는다(`BR-39`). 한 스테이지의 타일 종류는 5종, 최대 6종이며, 사건과 연결된 원칙에 핵심(A) 등급 속성의 원칙을 채워 구성한다(`3.5`) |
| `BR-51` | **고리가 이어져도 차분하게**: "고리가 이어졌습니다"는 정보를 전하는 화면이다. 붉은 화면·경보·흔들림·폭발·긴장 소리를 쓰지 않고(`BR-10`, `BR-42`) "실패"·"게임 오버"라고 쓰지 않는다. 다시 도전에 횟수·시간·대기 제한을 두지 않는다. 실제 기록은 고리가 이어진 뒤에도 언제든 볼 수 있다. 사람을 탓하는 표현을 쓰지 않는다(`BR-11`) |
| `BR-52` | **시작 보드는 결정된다**: 스테이지의 시작 보드는 seed와 스테이지 설정에서 정해지고, 같은 seed면 같은 시작 보드다. 재도전(`ST-28`)과 자동 테스트가 같은 조건에서 일어나게 하기 위함이다. 시작 보드에는 이미 맞춰진 줄이 없고 이동 가능한 매치가 1개 이상 있다 |
| `BR-53` | **별과 점수는 안전문화 일치도**: 별(`GL-88`)은 클리어한 스테이지의 남은 이동 횟수로만 정한다(1개 = 클리어, 2·3개 기준은 스테이지 설정). 사건 등급·원인 분류·정지 유형을 별·난이도·점수로 바꾸지 않는다(`BR-16`). 타일을 많이 지운 수나 연쇄 수는 점수로 쓰지 않고 연출로만 쓴다 [기본값 적용, 변경 가능, `OQ-20`] |
| `BR-54` | **한 번의 이동은 정해진 순서로 처리한다**: ① 인접한 두 타일을 맞바꾼다 → ② 매치가 없으면 되돌리고 이동을 소모하지 않는다 → ③ 제거·특수 타일 생성·낙하를 새 매치가 없을 때까지 반복(연쇄) → ④ 전조 블록 피해: 블록에 상하좌우로 맞닿은 칸에서 **그 블록의 필수 원칙** 타일이 매치로 사라지면 체력 1을 줄이고, 특수 타일의 효과 범위가 블록 칸을 지나가면 필수 원칙과 상관없이 체력 1을 줄인다. 같은 블록은 이동 1회에 체력을 최대 1만 잃는다 → ⑤ 체력이 0이 된 블록은 깨지고 사실 카드가 나온다 → ⑥ 이동 1회를 소모한다 → ⑦ 모든 블록이 깨졌으면 클리어(`ST-21`, 고리 진행은 하지 않는다) → ⑧ 소모한 이동 수가 N의 배수면 고리 진행(`ST-20`) → ⑨ 블록이 사건 발생선에 닿았으면 `ST-22`, 이동을 모두 썼는데 블록이 남았으면 `ST-23`. 블록 칸에는 타일이 없고 블록은 맞바꾸기에 참여하지 않는다 |
| `BR-55` | **타일의 정체는 원칙 코드, 막힌 보드는 섞는다**: 원칙 타일의 종류는 원칙 코드(`VO-10`)가 정본이고, 색·모양은 식별을 돕는 표시일 뿐이다(색만으로 구분하지 않음). 원칙의 이름·문장은 원문 그대로 쓴다(`BR-38`). 이동 가능한 매치가 하나도 없으면 타일을 섞는다. 섞어도 전조 블록의 위치·체력과 이동 수는 바뀌지 않고, 섞은 뒤에는 맞춰진 줄이 없으며 이동 가능한 매치가 1개 이상 있다 |
| `BR-56` | **특수 타일**: 같은 종류 4개를 한 줄로 맞추면 점검 라인, L자·T자 또는 5개를 한 줄로 맞추면 작업 중지가 그 자리에 생긴다. 특수 타일은 만든 타일의 원칙 종류를 유지하고(그 종류의 매치로도 사라질 수 있고), 사라질 때 효과가 일어난다. 효과로 사라진 타일도 연쇄 처리에 포함한다. 두 특수 타일의 조합 효과는 PRD 4.6절에서 정한다 |
| `BR-57` | **지도는 개념도다**: 지도에 쓰는 발전소·호기 이름과 상태는 부록 A(OPIS 확인값)에서만 가져온다(`BR-01`, `BR-09`). 그림은 양식화한 개념도이며 실제 배치·설비와 다르다는 것을 화면에 밝힌다. 실제 사진·위성 지도·특정 설비의 재현을 쓰지 않는다(`OQ-05`). 스테이지는 사건의 호기(복수 호기는 대표 호기, `BR-07`) 지점에 놓는다 |
| `BR-58` | **숙련도와 교훈 카드**: 원칙 숙련도(`ENT-16`)는 플레이어가 **깬 전조 블록**의 필수 코드로 오른다(핵심 A·보조 B 속성만, `BR-39`). 타일을 지운 횟수나 별 수로는 오르지 않는다. 교훈 카드는 클리어든 고리가 이어졌든 실제 기록 공개를 마치면 얻고, 같은 카드는 count만 늘린다 [기본값 적용, 변경 가능, `OQ-20`] |
| `BR-59` | **지도 열림**: 스테이지를 별 1개 이상으로 마치면 같은 경로(코스)의 다음 스테이지가 열린다(`BR-47`). 한 호기의 스테이지 별 합계가 기준 이상이면 다음 호기 구역이 열린다 [기본값 적용, 변경 가능, 기준은 PRD 4.6절]. 오늘의 OE·아카이브에서 연 스테이지는 잠기지 않는다(`OQ-21`) |
| `BR-60` | **스테이지는 깰 수 있어야 한다** [가정]: 스테이지를 릴리스하기 전에, 규칙대로만 두는 단순한 자동 플레이어로 여러 번 시뮬레이션해 이동 제한 안에 클리어되는 비율이 목표 범위 안인지 확인한다(범위·판수는 PRD 4.6절). 범위 밖이면 이동 제한·블록 배치·체력을 조정한다. 작성자 자체점검(`BR-40`)의 항목이다 |

---

## 7. 경계 컨텍스트(Bounded Contexts)

| ID | 컨텍스트 | 책임 | 주요 엔터티 | 어디서 일어나나 |
|---|---|---|---|---|
| `BC-01` | 사건 아카이브 (Incident Catalog) | OPIS 사건 메타데이터 정규화, 출처 연결, 원문 근거 관리 | `ENT-03`~`ENT-06` | 작업자 PC(사전 처리) |
| `BC-02` | 원전 레지스트리 (Plant Registry) | 발전소·호기 기본정보, 명칭 별칭 | `ENT-01`, `ENT-02` | 작업자 PC(사전 처리) |
| `BC-03` | 안전문화 분류 (Safety Culture Taxonomy) | 원칙·속성 목록·정의·인용 출처 | `ENT-07`, `ENT-18` | 사람이 관리하는 정본 원문 |
| `BC-04` | 교육 콘텐츠 큐레이션 (Content Curation) | 사건-원칙·속성 연결, 교훈, 시나리오·스테이지·전조 블록·발전소 지도·용어·코스 작성, 검수, 릴리스, 스테이지 균형 점검(`BR-60`) | `ENT-08`~`ENT-10`, `ENT-13`, `ENT-17`, `ENT-19`, `ENT-24`, `ENT-25`, `ENT-27`, `ENT-28`, `ENT-30` (폐기: `ENT-11`·`ENT-12`·`ENT-22`·`ENT-23`) | 작업자 PC(AI 초안 선택) |
| `BC-05` | 게임 플레이 (Gameplay) | 스테이지 진행(교환·매치·전조 블록·고리 진행), 사실 카드, 실제 기록 공개 | `ENT-15`, `ENT-31` (+읽기: `ENT-10`, `ENT-27`, `ENT-28`, `ENT-30`) | 플레이어 기기 |
| `BC-06` | 플레이어 진행 (Player Progress) | 프로필, 스테이지 진행(별), 원칙 숙련도, 획득 교훈 카드, 설정 저장 | `ENT-14`, `ENT-16`, `ENT-26`, `ENT-29` | **플레이어 기기 저장만**(`BR-36`) |
| `BC-07` | AI 보조 (AI Assist, 선택) | AI 초안·표현 보조, 출력 검증, 출력 표시 | — | 작업자 PC(MVP) / 게임 서버(후순위) |
| `BC-08` | 사운드 (Audio Assets) | 오디오 큐 정의, AI 생성 음원 사전 생성, 청취 검수, 재생 | `ENT-20`, `ENT-21` | 작업자 PC(생성) + 플레이어 기기(재생) |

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
    BC04 -- 데이터셋 릴리스 --> REPO[(공개 저장소<br/>승인 데이터셋)]
    REPO --> BC05[BC-05 게임 플레이]
    BC05 --> BC06[BC-06 플레이어 진행]
    BC07 -. 선택적 런타임 표현 보조 .-> BC05
~~~

---

## 8. 운영 제약이 도메인에 주는 영향 (요약)

도메인 결정에 영향을 주는 제약만 적는다. 실행 플랫폼(AI Studio Build, Cloud Run 등)에 관한 사실과 저장소 구조는 PRD 10장과 `docs/3-architecture.md`로 옮겼다(v0.7).

- 데이터셋 크기 상한은 측정 후 정한다(`OQ-09`). 수치 요구는 PRD `NFR-04`.
- 모바일 우선: 보드 한 판(`ENT-27`)이 360px 폭 한 화면 안에서 세로 스크롤 없이 놀 수 있어야 하므로 보드 격자(가로 7 × 세로 8)와 전조 블록 수를 작게 유지한다. 사실 카드(`ENT-31`)는 한 번에 하나씩 보여준다.
- 오프라인 친화: 승인된 데이터셋을 미리 싣고 진행도는 기기에 저장하므로(`BR-36`) 핵심 플레이는 서버 기능 없이 동작해야 한다.

---

## 9. 가정 목록

| ID | 가정 | 확인 방법 |
|---|---|---|
| `ASM-01` | OPIS 일시는 KST다 | OPIS 안내 확인 |
| `ASM-02` | 등급 "-"는 평가 대상 아님/미평가를 뜻한다 | OPIS 등급분류 기준 페이지 확인 |
| `ASM-03` | OPIS 공개 정보를 출처 표기 후 교육 게임에 인용·요약하는 것이 허용된다 | KINS 이용 조건 확인 |
| `ASM-04` | `DS-07`의 교육용 JSONL은 AI 생성물이 포함돼 있어 원문 대조가 필요하다 | 사용자 확인 |
| `ASM-05` | 국내 노형 모델(OPR1000/APR1400/CANDU-6 등)은 별도 출처로 확정한다 | 사업자·KINS 자료 |
| `ASM-06` | 초기 MVP는 20~40개 사건 수준의 큐레이션으로 시작한다 [예시] | **해소**: PRD `PQ-06`에서 시나리오 30개로 정함 |
| `ASM-07` | 한수원 모델의 원칙·속성 구성은 2019 KNS 논문 시점 기준이며 이후 개정이 없었다 | 한수원 공개 자료 또는 사용자 확인 |
| `ASM-08` | 이 게임은 판매·광고 등 수익화를 하지 않는 교육용이므로 소리 생성 서비스 이용 조건의 "수익화된 공개 게임" 조항에 해당하지 않는다 | 사용자 확인(2026-12-16, `OQ-16`). 근거 조항은 PRD 8.4절 |

---

## 10. 열린 질문 (사용자 확인 필요)

| ID | 질문 |
|---|---|
| `OQ-01` | **[잠정 해소 2026-12-16 · v0.7에 PRD로 이동]** 저장소 구조(분리 구조 vs 단일 패키지)는 기술 결정이므로 PRD 10장과 `docs/3-architecture.md` 3절에서 다룬다. 남은 일(첫 가져오기 후 구조 확인)은 PRD `RSK-05`. |
| `OQ-02` | **[결정됨 2026-12-16] 발전소 직원·신입사원(`SH-02`).** (원래 질문) 1순위 타깃은 누구인가요? (원전 종사자·신입 / 전공 학생 / 일반 시민·청소년) — 난이도, 용어 수준, 계통 설명 깊이가 달라집니다. |
| `OQ-03` | **[결정됨 2026-12-16] `opis_30yrs_list.csv` 472행이 정본(`BR-35`).** 나머지는 정본 아님. (원래 질문) 기준 사건 집합: CSV 472건, 로컬 파일 396개, master_incidents 811건 중 무엇이 정본인가요? 811건은 어떤 범위인가요? |
| `OQ-04` | **[기본값 적용, 변경 가능]** MVP 출처 표시는 "OPIS 목록 URL + 일자·호기·제목 검색 안내"로 한다(`FM-12`). 상세 팝업 식별자는 확보되면 `detailPopupId`로 추가한다. (원래 질문) 사건별 OPIS 직접 링크(상세 팝업 식별자)를 확보할 수 있나요? | 
| `OQ-05` | **[부분 결정됨 2026-12-16] OPIS 보고서 PDF는 공개 자료이며 공개 저장소에 커밋해도 된다(`BR-41`).** 보고서 속 도면·사진은 **MVP 게임 화면에 쓰지 않는다 [기본값 적용, 변경 가능]**(텍스트 인용 + 원문 링크만). (원래 질문) KINS OPIS 자료의 인용·요약·도면 이미지 사용 범위를 어떻게 할까요? | 
| `OQ-06` | **[결정됨 2026-12-16] 한수원 원자력안전문화 모델(INPO 12-012 기반, 10개 원칙·40개 속성, `3.4`).** (원래 질문) 안전문화 특성의 기준 체계를 무엇으로 할까요? (INSAG-4 3요소만 / IAEA GSR Part 2·안전문화 특성 / KINS 안전문화 체계 / 업계 HU 도구 STAR·동료 확인 포함) 원문 출처를 지정해 주시면 `ENT-07`을 확정합니다. |
| `OQ-07` | **[기본값 적용, 변경 가능]** 별칭표의 각 항목에 근거(보고서 쪽 또는 공개 자료 URL)를 필수로 두고, 근거가 없는 별칭은 데이터셋을 만들지 못하게 한다(`BR-08`, PRD `CP-02`). (원래 질문) 명칭 별칭의 공식 근거 자료를 함께 확인할까요? | 
| `OQ-08` | **[결정됨 2026-12-16] 로그인 없음, 기기 내 저장만(`BR-36`). MVP에서 서버 쪽 계정·기록 저장 미사용(도구 결정은 PRD 10.5절).** (원래 질문) 로그인·진행도 저장: 익명 로컬 저장으로 시작할지, AI Studio의 Firebase Auth(Google 로그인)+Firestore를 처음부터 쓸지? |
| `OQ-09` | **[기본값 적용, 변경 가능]** 초기 로딩 데이터 합계 300KB(gzip) 이하, 시나리오 1개 50KB 이하, 이미지 없음(PRD `NFR-04`, `OQ-05`). 원문 PDF를 저장소에 넣은 뒤 플랫폼 가져오기가 되는지는 PRD `RSK-13`에서 확인한다. (원래 질문) 정적 데이터셋 크기 상한과 이미지 포함 여부. |
| `OQ-10` | **[결정됨 2026-12-16] 작성자(Claude Code) 작성·자체점검 → 교차검증자(기획 어시스턴트) 독립 교차검증 승인(`BR-40`, `ROL-02`~`ROL-04`).** (원래 질문) 콘텐츠 검수 게이트를 기존 영상 제작 파이프라인의 H1~H4처럼 운영할까요? 누가 승인자인가요? |
| `OQ-11` | **[결정됨 2026-12-16] 게임에서 완전히 제외(`BR-12`).** (원래 질문) 인명 사고 사건(`BR-12`)은 게임에서 완전히 제외할까요, 별도 추모·교훈 형식으로 다룰까요? |
| `OQ-13` | **[결정됨 2026-12-16] 사용자 제공 한수원 모델(10원칙·40속성, `docs/ref-khnp-safety-culture-model.md`)의 한국어 원문을 그대로 쓴다(`3.4`).** (원래 질문) 한수원 안전문화 모델의 공식 한국어 원칙·속성 명칭과 정의 문구를 제공해 주실 수 있나요? |
| `OQ-14` | **[결정됨 2026-12-16, 원문 확인 완료 + 사용자 확인]** 부상만 있는 사건은 남기고 사망사고만 제외한다(`BR-12`). 제목 키워드 후보 7건의 원문(보고서 PDF) 확인 결과는 다음과 같다(읽기 전용, 사용자 로컬 PDF의 텍스트를 추출해 확인). ① **2014-01-06 한빛5 "계획예방정비 중 방수로 작업자 인명사건 발생" → 제외(사망)**: 보고서 p.2 요약 "방수로 작업자(2인)가 사망하는 인명사고", p.3 개요에 보고규정 별표 1.7 "사망사고 발생". ② **2014-09-27 월성3 "계획예방정비 중 취수구 잠수작업자 인명사고 발생" → 제외(사망)**: p.2 요약, p.3 "잠수원(1인)이 사망하는 인명사고"와 별표 1.7 "사망사고 발생", p.5 3.2.2항(추정 사망 원인). ③ **2019-03-08 한울6 "계획예방정비 중 원자로건물 작업자 안전사고 발생" → 유지(부상)**: p.2, p.3 시간대별 경위 "22:10 원자로건물 작업자 부상(왼쪽 새끼손가락 2마디 절단)", p.4. 사망 기술 없음. ④ **2016-07-25 한울5 "현장직무교육 직원 인명사고 발생" → 유지(부상)**: CSV 원문 상태가 "미등록"이라 원문 PDF가 없다. 기획 단계에서는 보수적으로 제외하는 기본값을 두었으나, **사용자가 부상만 있는 사건이라고 확인했다(근거: "사용자 확인(2026-12-16), 보고서 PDF 없음", 결정 2026-12-16)**. 따라서 포함한다. 원문이 없으므로 시나리오로는 만들지 않고(`BR-37`), 사건 카드·아카이브에 OPIS 목록 값만 쓸 수 있다. ⑤ **2017-08-31 신고리1 "순환수 거품제거장치 작업 중 작업자 사망" → 제외(제목에 사망 명시)**. ⑥ **2007-03-31 영광3 "해수위 급상승으로 직원 사망사고 발생" → 제외(제목에 사망 명시)**. ⑦ **2007-05-07 영광2 작업자 부상 → 유지**(사용자 결정). 확정 제외 목록(4건): 2014-01-06, 2014-09-27, 2017-08-31, 2007-03-31(모두 사망 확인). 유지(3건): 2007-05-07, 2019-03-08, 2016-07-25(부상만). 참고: 보고서의 "보고규정 별표 1.7 사망사고 발생" 문구는 사망사고 판별에 쓸 수 있는 원문 표지다. 제목에 드러나지 않은 사망사고가 있는지는 원문 전체 텍스트에서 "사망" 키워드를 검색해 다시 확인한다(PRD `CP-04`). | 
| `OQ-15` | **[기본값 적용, 변경 가능]** 속성 게임 적용 등급(`3.5`)을 그대로 쓰고, 조직·배경(C) 속성은 MVP 점수에서 뺀다(`BR-39`). (원래 질문) 이 안에 동의하나요? | 
| `OQ-16` | **[결정 2026-12-16 — 사용자 확인: 개인 교육용 게임, 개인 이메일로 가입, 수익화 없음]** 소리 생성 서비스는 현재 이용 등급(비상업 이용·출처 표기 필요) 조건으로 쓴다. 판매·광고·유료 이용이 없고 출처를 표기하면 공개 교육 게임에 쓸 수 있다고 판단한다. 소속 기관 업무로 바뀌거나 수익화하면 상업 이용이 되는 등급으로 다시 생성한다. 서비스 이름·요금제·크레딧 계산·출처 URL 등 세부 확인 결과는 v0.7에 PRD 8.4절로 옮겼다(`PQ-10`). |
| `OQ-12` | **[결정됨 2026-12-16]** 기존 opis-assets 자산 중 PDF 텍스트 추출·호기명 정규화 같은 **추출 로직만** 참고·이식하고, 기존 SQLite·JSONL의 AI 생성 요약·QA는 정본으로 쓰지 않는다(`BR-03`). 사전 처리 언어(Python)와 위치는 기술 결정이므로 PRD 10.5절·`docs/3-architecture.md` 5절에서 다룬다. |
| `OQ-17` | **[기본값 적용, 변경 가능 · v0.7 신규]** 상태 전이 기본값: 폐기 항목은 최종 결정자 결정으로만 같은 ID로 되살린다(`ST-09`); 판단 지점에서 확정한 선택은 바꿀 수 없다(`ST-12`; v0.8에서 `ST-12`가 폐기돼 이 항목은 사라짐); 코스 밖 스테이지는 잠그지 않는다(`BR-47`, 보충 `OQ-21`). 바꾸려면 알려 주세요. |
| `OQ-18` | **[기본값 적용, 변경 가능 · v0.7 신규]** 표기 통일(3.6절): "실제 경과 공개" 대신 PRD·스타일 가이드·계획에서 이미 쓰던 "실제 기록 공개"를, "특성" 대신 "원칙·속성"을 정본으로 했다. 반대로 하고 싶으면 알려 주세요. |
| `OQ-19` | **[기본값 적용, 변경 가능 · v0.8 신규]** 플레이어 관점 역할(운전원·정비원, `GL-76`, `VO-19`, 기존 `PQ-07`)은 퍼즐 규칙에 영향이 없다. 스테이지 설명과 코스 분류용 표지로만 남기고, 첫 실행 때 역할을 고르는 단계는 만들지 않는다. 역할별로 다른 스테이지를 보이고 싶으면 알려 주세요. |
| `OQ-20` | **[기본값 적용, 변경 가능 · v0.8 신규]** ① 고리가 이어진 뒤에도 실제 기록 공개를 마치면 교훈 카드를 준다(`BR-58`). ② 같은 시작 보드로 다시 도전한다(`ST-28`, `BR-52`). ③ 타일·연쇄 수는 점수로 쓰지 않고 별과 깬 전조 수만 보여준다(`BR-53`). 다르게 하고 싶으면(예: 클리어해야만 교훈 카드, 재도전마다 새 보드) 알려 주세요. |
| `OQ-21` | **[열림 · v0.8 신규]** 오늘의 OE와 사건 아카이브에서 스테이지를 바로 열 수 있게 하면(`BR-47`) 지도의 별 해금이 약해진다. 지도에서 아직 열리지 않은 스테이지는 아카이브에서도 잠글지 정해 주세요. 기본값은 "잠그지 않음"(원문을 보려는 현장 직원의 접근성 우선)이다. |

---

## 11. 변경 이력

v0.7부터 문서 상단 "버전 변경 이력"으로 옮겼다.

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

(운영허가일·임계일·최초설계순용량도 OPIS에 있으며 데이터셋을 만들 때 함께 수집한다.)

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
- IAEA, "IAEA Approach to Culture and Leadership for Safety"(GNSSN 발표자료) — INSAG-4(1991) 안전문화 정의 인용: https://gnssn.iaea.org/NSNI/SC/WSLMSC/Presentations/03%20The%20IAEA%20Approach%20to%20Culture%20and%20Leadership%20for%20Safety.pdf
- 사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반 — 「한국수력원자력 원자력안전문화 10원칙 및 40속성」, 사본 `docs/ref-khnp-safety-culture-model.md`
- (배경) INPO 12-012, *Traits of a Healthy Nuclear Safety Culture*, December 2012 (NRC 공개본): https://www.nrc.gov/docs/ml1303/ml13031a707.pdf
- 김영갑(KHNP 중앙연구원), "Development of Safety Culture Questionnaire for Each Job Position", Transactions of the Korean Nuclear Society Autumn Meeting, 2019: https://www.kns.org/files/pre_paper/42/19A-155-%EA%B9%80%EC%98%81%EA%B0%91.pdf
- 서울대 Atomic Wiki, "원자력 안전문화 구성요소"(INSAG-4 기반 개개인의 자세 3요소): https://atomic.snu.ac.kr/index.php/원자력_안전문화_구성요소
