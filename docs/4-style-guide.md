# 4. 스타일 가이드 — opis-edu-game (모바일 우선)

| 항목 | 값 |
|---|---|
| 문서 ID | DOC-4 (`docs/4-style-guide.md`) |
| 문서 버전 | **v0.3** (2026-12-16) · 시각 콘셉트 "기록철" 도입 |
| 선행 문서 | 도메인 v0.7, PRD v0.6, `docs/3-architecture.md` v0.3 |
| 적용 | `/develop-feature` 스킬은 UI 작업마다 이 문서를 **반드시** 적용한다(`CLAUDE.md` 5장). |

### 버전 변경 이력

| 버전 | 일자 | 변경 내용 | 사유 |
|---|---|---|---|
| v0.1 | 2026-12-16 | 최초 작성: 톤, 색 토큰(명암비 계산), 타이포그래피, 간격·브레이크포인트, 아이콘, 움직임, 핵심 컴포넌트, 접근성(WCAG 2.2 AA), 문구 규칙, 사운드 디자인(ElevenLabs 프롬프트·라우드니스·금지어·청취 검수), Tailwind v4 토큰 | 최초 작성 |
| v0.2 | 2026-12-16 | 10.4절 부상 사건 예시에 2016-07-25 추가, 10.2절·11.4절에 Pay as you go(무료 등급 조건) 출처 표기와 후보 수 반영 | 사용자 결정(2016-07-25 사건 유지), ElevenLabs 요금제 출처 조건 |
| v0.3 | 2026-12-16 | 시각 콘셉트 "기록철"과 모티프 5종(1.2~1.3절), 종이·먹·청인 잉크 팔레트로 색 토큰 교체와 명암비 재계산, 원칙 색 10종 재설계(색각 이상 구분 개선), 글꼴 3종(본문 고딕·제목 명조·메타 고정폭), 괘선·각진 모서리·그림자 없는 높이 체계(4절), 아이콘·이미지 정책(5절), 컴포넌트 모양 재정의(7절), 화면 패턴(8절), 12절에 실제 기록 공개 행 추가, 13절 토큰 갱신, 14절 "AI 느낌 점검표" 신설. 변경 이력을 문서 위로 옮김. 절 번호·컴포넌트 이름·FR 참조는 그대로 | 사용자 요청 — AI가 디자인한 느낌을 줄이고 고유한 시각 언어 정의 |

> 표시: **[기본값 적용, 변경 가능]** = 기획 단계 기본값, **[가정]** = 확인 필요. 명암비 수치는 WCAG 2.x 상대 휘도 공식으로 계산한 값이다(2026-12-16 재계산). 색 구분 수치는 CIEDE2000(ΔE00), 색각 이상 모의는 Machado 2009 제2색맹(deuteranopia) 행렬.

---

## 1. 원칙과 톤

### 1.1 톤 원칙

| # | 원칙 | 화면에서의 의미 | 근거 |
|---|---|---|---|
| T1 | **존중** | 실제 발전소·종사자를 비난하거나 조롱하지 않는다. 개인이 아니라 태도·체계에 초점 | `BR-11`, `BR-15` |
| T2 | **비선정성** | 붉은 경고 화면, 폭발·흔들림 효과, 경보음, 공포 연출 금지. 사건은 차분한 기록처럼 보여 준다 | `BR-10`, `NFR-14`, `BR-42` |
| T3 | **교육적 명료함** | 한 화면에 한 가지 일. 짧은 문장, 용어 풀이, 근거 표시 | `FR-03`, `FR-21` |
| T4 | **근거가 보이게** | 사실 문장 옆에 "보고서 p.N", 공개 화면에 "OPIS 원문 보기". 가상 요소는 항상 "가상 상황" 배지 | `BR-02`, `BR-13` |
| T5 | **누구나** | 360px 한 손 조작, 키보드·스크린리더, 소리 없이도 완전한 이해 | `NFR-01`, `NFR-05`, `BR-43` |

### 1.2 콘셉트: "기록철(記錄綴)"

> 이 게임은 앱이 아니라 **잘 관리된 운전 기록철**처럼 보인다. 교대 근무일지, 사건조사보고서 양식, 계통 도면, 현장 지침서의 시각 언어를 빌린다. 종이 위에 먹으로 쓰고, 꼭 필요한 곳에만 **청인(靑印) 잉크** 한 색을 쓴다. 장식은 없고, 모든 선과 숫자에는 이유가 있다. 사건을 극적으로 만들지 않고, **기록을 정성껏 읽는 경험**을 만든다.

- 비유의 출처: 국내 사무 현장의 청색 고무인(접수·검인 도장), 괘선 근무일지, 양식의 칸 머리표, 도면의 표제란, 지침서의 여백 번호.
- 성격 키워드: 정확함, 차분함, 손으로 정리한 흔적, 한 가지 강조색. **아닌 것**: SaaS 대시보드, 관제실 경보판, 복고풍 흉내(누렇게 바랜 종이 사진, 커피 얼룩, 찢긴 가장자리).
- 비율 규칙: 화면 면적의 약 90%는 종이·먹(무채색 계열), 청인 잉크는 5% 이하(주 버튼 1개, 선택 상태, 근거 표시, 도장), 원칙 색은 배지·레이더에서만.

### 1.3 시각 모티프

| ID | 모티프 | 쓰는 곳 | 이렇게 | 이렇게 하지 않음 |
|---|---|---|---|---|
| M1 | **괘선** — 구획은 상자가 아니라 선으로 | 모든 카드·목록·표 | 1px 가는 선으로 칸을 나눈다. 구획이 바뀌는 곳은 위쪽 2px 먹선, 큰 전환(실제 기록 시작)은 이중선 | 그림자로 카드 띄우기, 카드 안에 카드 중첩, 둥근 상자 나열 |
| M2 | **여백 열** — 왼쪽 여백에 번호·시각 | `TimelineCard`, 아카이브 목록, 공개 패널 경과 | 왼쪽 56px 열에 고정폭 숫자(`03`, `14:32`), 본문과 1px 세로선으로 구분 | 원형 숫자 아이콘, 세로 타임라인 점·선 그래픽, 데이터에 없는 시각 만들기 |
| M3 | **양식 머리표** — 라벨이 붙은 칸 | `IncidentBriefCard`, 분류값 표, 설정 | 칸마다 작은 고정폭 라벨(`01 호기`) 위에 값. 공개 전 칸은 빗금 + "기록 공개 후 표시" | 아이콘 + 큰 숫자 KPI 타일, 검은 먹칠(비밀·스캔들 연상) |
| M4 | **각주 표시** — 근거는 각주처럼 | `EvidenceChip`, 인용 시트 | 문장 끝 `[p.3]` 고정폭, 청인 잉크, 점선 밑줄. 인용은 왼쪽 2px 선 들여쓰기 | 알약 모양 칩, 문서 아이콘 + 배경색 칩 |
| M5 | **검인 도장** — 확인의 표시는 드물게 | `RevealPanel`, 결과 비교의 "검수 해설" | 청인 잉크 이중 테두리 사각 도장, 최대 2° 기울임, 한 화면에 하나 | 빨간 도장, 거친 고무 질감 이미지, 합격·불합격·"CLASSIFIED" 류 도장, 장식용 남발 |

보조 모티프(필요할 때만): **절취선**(점선, `BreakpointSelector`의 끊는 지점), **연필 초안**(점선 테두리, 가상 요소), **색인 카드**(`LessonCard`).

---

## 2. 색 토큰

### 2.1 기본 토큰 (라이트 테마)

| 토큰 | 값 | 이름·용도 | 명암비 (`surface` / `bg` / `surface-muted`) |
|---|---|---|---|
| `bg` | #F2EFE8 | 종이 — 앱 배경 | — |
| `surface` | #FBFAF6 | 새 종이 — 카드·시트·표 | — |
| `surface-muted` | #E7E3DA | 묵은 종이 — 보조 영역, 비활성 칸 | — |
| `text` | #1A1D21 | 먹 — 본문·제목 | 16.19 / 14.73 / 13.21 |
| `text-secondary` | #43474D | 연한 먹 — 보조 문장 | 8.95 / 8.14 / 7.30 |
| `text-muted` | #5A5E64 | 회먹 — 캡션·메타·양식 라벨 | 6.24 / 5.68 / 5.09 |
| `primary` | #2A3D9C | 청인 잉크 — 주 버튼, 링크, 선택 상태, 근거 표시 | 8.95 / 8.14 / — (`info-bg` 위 7.70) |
| `primary-hover` | #1F2E78 | 버튼 hover·pressed | 11.69 / — / — |
| `on-primary` | #FFFFFF | 주 버튼 글자 | `primary` 위 9.35, `primary-hover` 위 12.21 |
| `border` | #D3CEC2 | 가는 괘선(장식, 정보 전달 X) | 1.50 |
| `border-strong` | #7A766D | 입력·선택지·칸 테두리(비텍스트 UI 3:1) | 4.33 / 3.94 / 3.53 |
| `rule-ledger` | #C9D3E3 | 색인 카드 줄(장식) | 1.45 |
| `hatch` | #D9D4C8 | 공개 전 칸 빗금(장식) | — |
| `focus` | #1A1D21 | 포커스 링(먹, 3px, 2px 간격) | 16.19 / 14.73 |
| `info-bg` | #E6E9F2 | 인용·안내 상자 바탕 | `primary` 글자 7.70 |
| `evidence-text` / `evidence-bg` | #2A3D9C / #E6E9F2 | 각주 표시 `[p.N]` / 눌림 바탕 | 8.95(`surface`) / 7.70 |
| `stamp` | #2A3D9C | 검인 도장 선·글자 | 8.95 |
| `fictional-text` / `fictional-bg` | #6B4410 / #F1E6CC | "가상 상황" 연필 초안 | 6.88 (`surface` 위 8.18) |
| `success-text` / `success-bg` | #2C5A36 / #E2EBDF | 안전에 도움이 되는 판단 피드백 | 6.55 |
| `error-text` / `error-bg` | #A3271C / #F6E3DF | **폼 오류·데이터 로딩 오류에만** | 5.93 (`surface` 위 7.02) |
| `scrim` | rgb(26 29 33 / 0.45) | 시트 뒤 가림막 | — |

- 빨간색(`error-*`)은 게임 결과·사건 표현에 쓰지 않는다(T2). "덜 적절한 판단"도 빨간색이 아니라 중립색(`surface-muted` + 설명)으로 보여 준다(`BR-15`).
- 포커스 링은 **먹색**이라 청인 잉크(선택 테두리 2px)와 색·두께 모두 다르다. 링은 항상 2px 바탕색 간격(`outline-offset: 2px`)을 두고 바깥에 그리므로, 맞닿는 색은 `bg`/`surface`(14.73 이상)다.
- 빗금 칸의 글자는 빗금 위에 바로 두지 않고 `surface` 바탕 띠 위에 `text-secondary`로 쓴다(빗금 색 위 `text-secondary` 6.32, `text-muted`는 4.41이라 금지).
- 색만으로 의미를 전달하지 않는다: 상태는 항상 텍스트·기호를 함께(WCAG 1.4.1).

### 2.2 원칙 색 (10원칙 배지·레이더)
안료 잉크 계열 10색. 모든 색은 흰 글자와 4.5:1 이상, `surface` 위 도형 3:1 이상이다. 배지는 **색 + 코드 문자(PA 등) + 원칙명**을 함께 보여 준다. 10색 사이 최소 ΔE00 = **19.7**(DM–RC), 제2색맹 모의에서도 최소 ΔE00 = **9.9**(DM–CL)로 v0.2(PA–QA 2.0)보다 크게 개선했다. 그래도 색만으로 구분하지 않고 코드 문자를 항상 함께 쓴다.

| 코드 | 토큰 | 값 | 색 이름 | 흰 글자 대비 | `surface` 위 (속성 배지 글자) |
|---|---|---|---|---|---|
| PA | `principle-pa` | #0F4E80 | 감청 | 8.67 | 8.30 |
| QA | `principle-qa` | #765A9B | 등꽃 보라 | 5.67 | 5.43 |
| CO | `principle-co` | #007C7B | 청록 | 5.04 | 4.82 |
| LA | `principle-la` | #794B00 | 황토 | 7.45 | 7.13 |
| DM | `principle-dm` | #116C36 | 짙은 초록 | 6.52 | 6.24 |
| WE | `principle-we` | #AE456B | 자주 | 5.44 | 5.20 |
| CL | `principle-cl` | #5A3531 | 고동 | 10.56 | 10.11 |
| PI | `principle-pi` | #AF533B | 대자(赭) | 5.09 | 4.88 |
| RC | `principle-rc` | #3D4203 | 국방 올리브 | 10.61 | 10.16 |
| WP | `principle-wp` | #4B514F | 회청 | 8.11 | 7.77 |

- 속성 배지처럼 원칙 색을 **글자**로 쓸 때는 바탕이 반드시 `surface`다(`bg` 위에서는 CO 4.39, PI 4.44로 미달).
- 청인 잉크 `primary`와 PA의 차이는 ΔE00 10.0. 같은 화면에서 PA 배지와 주 버튼이 헷갈리지 않도록 배지는 항상 코드 문자를 쓴다.
- 원칙 이름·문장은 `principles.json` 값을 그대로 쓴다(`BR-38`). 이 문서에 원칙명을 따로 적지 않는다.

### 2.3 고대비 모드 (`FR-34`)
설정에서 켜면: `text` #000000, `text-secondary`·`text-muted` #1A1D21, `border`·`border-strong` #1A1D21(2px), 빗금·색인 줄 제거(빈 칸 + "기록 공개 후 표시" 글자만), 레이더 채움 제거(선 2px), 배지는 `surface` 바탕 + 원칙 색 2px 테두리 + 검은 글자. 청인 잉크와 도장은 그대로(이미 8.95 이상). 다크 테마는 MVP 범위 밖 [기본값 적용, 변경 가능].

---

## 3. 타이포그래피

세 가지 글꼴이 각자 역할을 맡는다. 한 화면에서 섞는 방식이 이 가이드의 개성이다: **제목은 명조(보고서 표제), 본문은 고딕(읽기), 메타는 고정폭(기록 번호)**.

| 역할 | 글꼴 | 라이선스 | 자체 호스팅 파일 [기본값 적용, 변경 가능] |
|---|---|---|---|
| 본문·UI (`--font-sans`) | **Pretendard Variable** | SIL OFL 1.1 | KS X 1001 한글 2,350자 + 영숫자 하위 집합 woff2, ≤300KB |
| 제목 (`--font-serif`) | **마루 부리(MaruBuri) SemiBold** 1굵기 | SIL OFL 1.1 (NAVER 배포) [가정: 배포 패키지의 `OFL.txt`로 확인] | 같은 하위 집합 woff2, ≤350KB. 대안: Noto Serif KR SemiBold(SIL OFL 1.1) |
| 메타·숫자 (`--font-mono`) | **IBM Plex Mono** Regular·Medium | SIL OFL 1.1 | 라틴·숫자·기호만 하위 집합, 각 ≤25KB. 한글은 Pretendard로 대체 표시 |

- 모든 글꼴은 `public/fonts/`에 두고 라이선스 파일(`OFL.txt`)을 함께 둔다(CSP `font-src 'self'`, 외부 CDN 금지 `NFR-06`). woff2는 바이너리이므로 AI Studio 가져오기 전후 blob 해시 비교 대상이다(`docs/3-architecture.md` 12.2절).
- `font-display: swap`. 미리 불러오기(`preload`)는 Pretendard만. 명조는 제목에만 쓰므로 늦게 와도 레이아웃이 크게 흔들리지 않게 대체 글꼴 `"Noto Serif KR", "AppleMyungjo", "Batang", serif`의 크기를 맞춘다(`size-adjust`는 구현 때 측정).
- 한국어 줄바꿈: `word-break: keep-all; overflow-wrap: anywhere;` 본문 줄 길이 최대 34em.
- 숫자: 시각·출력값·쪽수는 고정폭 또는 `font-variant-numeric: tabular-nums`.
- 명조는 **20px 이상 제목에만**. 본문·버튼·14px 이하에는 쓰지 않는다(작은 크기의 가는 획은 화면에서 흐려진다).

| 토큰 | 크기/줄높이 | 글꼴·굵기 | 용도 |
|---|---|---|---|
| `text-meta` | 13px / 1.4 | mono 500, 자간 0.02em | 일자·시각·호기 코드·쪽수·양식 라벨·진행 `02 / 06` |
| `text-caption` | 13px / 1.5 | sans 500 | 캡션, 보조 라벨(최소 크기) |
| `text-small` | 14px / 1.55 | sans 400 | 보조 문장 |
| `text-body` | 16px / 1.65 | sans 400 | 본문 기본(모바일에서도 16px 미만 금지) |
| `text-lead` | 18px / 1.6 | sans 500 | 카드 핵심 문장 |
| `text-title` | 20px / 1.4 | serif 600, 자간 -0.01em | 카드·섹션 제목 |
| `text-headline` | 24px / 1.35 | serif 600, 자간 -0.01em | 화면 제목 |
| `text-display` | 30px / 1.3 | serif 600, 자간 -0.015em | 타이틀·결과 화면(드물게) |

- 메타 표기 형식: 일자 `YYYY-MM-DD`, 시각 `HH:MM`(KST, 데이터에 있을 때만), 쪽수 `p.3`, 진행 `02 / 06`, 원칙·속성 코드 `PA`, `PA1`. 영어 대문자 라벨("UNIT", "DATE")을 장식으로 만들지 않는다 — 라벨은 한국어.
- 글자 크기 설정(`FR-34`): 루트 `font-size` 100% / 112.5% / 125%. 모든 크기는 `rem`. 200% 확대에서도 가로 스크롤 없이 읽혀야 한다(WCAG 1.4.4, 1.4.10).
- 사건 제목 원문은 따옴표 없이 그대로(명조 `text-title`), 현재 호기명은 그 아래 `text-small`로 "현재 명칭: 한빛3호기"(`PQ-08`).

---

## 4. 간격·그리드·괘선·브레이크포인트

### 4.1 간격·그리드
- 간격 단위 4px: `1`=4, `2`=8, `3`=12, `4`=16, `5`=20, `6`=24, `8`=32, `10`=40, `12`=48. 화면 좌우 여백 모바일 16px, 태블릿 24px, 데스크톱 32px.
- **여백 열(M2)**: 기록형 카드 안쪽 왼쪽 56px(`--spacing-margin`, 고정폭 13px `14:32` 다섯 글자 + 여유) + 12px 간격, 1px `border` 세로선. 360px 화면에서 본문 폭은 약 240px(한 줄 약 15자)로, 그 이하로 줄이지 않는다. 200% 확대 시 여백 열은 본문 위 한 줄로 접힌다.
- 정렬은 **왼쪽 기준**. 가운데 정렬은 타이틀 화면 한 줄과 구분선 라벨에만.

### 4.2 괘선
| 이름 | 모양 | 용도 |
|---|---|---|
| 가는 괘선 | 1px `border` | 칸·목록 행 구분(장식) |
| 테두리 | 1px `border-strong` | 선택지·입력·버튼 등 조작 대상의 경계(3:1) |
| 머리 괘선 | 위쪽 2px `text` | 양식·카드의 시작(보고서 머리) |
| 이중 괘선 | 3px `double` `text` | 큰 전환: "여기부터는 실제 기록입니다" |
| 점선(dashed 4/3) | 1px | 가상 요소 테두리, 절취선, 미획득 카드 |
| 점찍기(dotted) | 1px | 용어 밑줄, 각주 밑줄, 레이더의 조직·배경 축 |

### 4.3 모서리 — 의도적으로 각지게
- `radius-card` 0, `radius-sheet` 0(카드·시트·표·패널은 종이처럼 직각).
- `radius-button`·`radius-chip` 2px(버튼·입력·선택지·배지 — 인쇄된 양식 칸 정도의 아주 작은 둥글림).
- `radius-stamp` 3px(고무인 모서리). **999px 알약 모양은 쓰지 않는다**(네이티브 슬라이더 손잡이만 예외).

### 4.4 높이(층) — 그림자 대신 선
- 층 0 = `bg`, 층 1 = `surface` + 1px 테두리, 층 2(시트) = `surface` + 위쪽 2px 머리 괘선 + `scrim` 가림막. **흐린 그림자(`box-shadow` 블러) 금지.**
- 유일한 예외 `shadow-stack`: 블러 없는 3px 어긋난 사본 테두리로 "아래에 종이가 한 장 더 있다"를 표시. `TimelineCard` 카드 묶음에만 쓴다.

### 4.5 터치·안전 영역·브레이크포인트
- 터치 대상 최소 44×44px(`NFR-01`, WCAG 2.5.8은 24px이지만 더 엄격하게), 인접 대상 사이 8px 이상. 각주 표시처럼 보이는 크기가 작은 요소도 누르는 영역은 44px.
- 안전 영역: 하단 탭·고정 버튼에 `padding-bottom: max(16px, env(safe-area-inset-bottom))`.

| 이름 | 폭 | 레이아웃 |
|---|---|---|
| 기본(모바일) | 360~639px | 1단, 하단 탭, 카드 전체 폭 |
| `sm` | ≥640px | 1단, 카드 최대 560px, 왼쪽 정렬 기준선 유지(가운데 배치는 허용, 내용은 왼쪽 정렬) |
| `md` | ≥768px | 1단 + 넓은 여백, 도감 그리드 3열 |
| `lg` | ≥1024px | **플레이 2단**: 왼쪽 기록(5/12, 지금까지 본 카드가 근무일지처럼 쌓임), 오른쪽 작업 시트(7/12, 판단·피드백). 두 단 사이 1px 세로 괘선. 하단 탭 → 왼쪽 레일 |
| `xl` | ≥1280px | 콘텐츠 최대 폭 1200px, 도감 5열 |

360px 기준으로 먼저 만들고 넓혀 간다. 1440px까지 깨짐 없음(`NFR-01`).

---

## 5. 아이콘·이미지

### 5.1 아이콘
- **글자가 먼저**. 아이콘은 기능 조작에만 쓴다: 닫기 `X`, 뒤로 `ArrowLeft`, 원문 `ExternalLink`, 소리 `Volume2`/`VolumeX`, 설정 `Settings`, 선택 `Check`. `lucide-react`(ISC), 선 두께 1.5, 18/20px, `currentColor`.
- 제목·카드 머리·목록 글머리·빈 상태에 아이콘을 달지 않는다. 의미 표시는 활자 기호로: 각주 `[p.3]`, 선택 `✓`(또는 `Check`), 절취선 점선, 구분 `·`.
- v0.2의 근거 `FileText`, 가상 `PenLine`, 교훈 `BookmarkCheck`, 브레이크포인트 `Scissors`, 오류 신고 `Flag` 아이콘은 **쓰지 않는다**(글자 레이블로 대체).
- 아이콘만 있는 버튼은 `aria-label` 필수, 가능하면 텍스트 레이블을 함께.
- 쓰지 않는 기호: 해골·경고 삼각형·불꽃·폭발·방사능 경고 표지(트레포일)를 장식으로 쓰지 않는다(T2). 방사능 표지는 실제 의미를 설명할 때만. 이모지는 UI에 쓰지 않는다.

### 5.2 이미지·일러스트
- 쓰지 않는 것: 발전소·종사자 사진(특정 시설·사람 연상, T1), **AI 생성 이미지**(사실 기록처럼 보일 위험, T4), 3D·아이소메트릭 일러스트, 마스코트, 그라데이션 배경·블롭, 종이 질감 비트맵(바랜 종이·얼룩·찢김).
- 쓸 수 있는 것: (a) **계통 개념도** — 기술 도면식 선 그림(1.5px 먹 선, 채움 없음, 강조는 청인 잉크 한 곳, 라벨 고정폭). 반드시 "개념도 · 실제 설비 배치와 다름" 캡션과 출처 표기. 특정 호기 도면을 재현하지 않는다. (b) **활자 구성** — 큰 명조 제목, 고정폭 번호, 괘선만으로 만든 화면.
- 종이 느낌은 이미지가 아니라 **바탕색 + 괘선 + 활자**로 낸다.
- 이미지를 넣으면 대체 텍스트 필수, CSP `img-src 'self' data:` 안에서.

---

## 6. 움직임

성격: **종이를 다루는 손놀림**. 짧게 놓이고, 튕기지 않는다.

| 토큰 | 값 | 용도 |
|---|---|---|
| `duration-fast` | 120ms | 버튼 눌림, 칸 선택, 도장 찍힘의 마무리 |
| `duration-base` | 200ms | 카드 넘김, 시트 열기 |
| `duration-slow` | 320ms | 공개 패널 펼침, 레이더 변화 |
| `ease-standard` | cubic-bezier(0.2, 0, 0, 1) | 기본(감속, 넘침 없음) |

- 카드 넘김: 새 기록이 8px 아래에서 올라오며 불투명해짐(종이를 내려놓음). 이전 카드는 투명도만 낮춤.
- 도장(M5): 투명도 0→1 + 크기 1.03→1, 160ms, 한 번만. 쿵 하는 반동·흔들림 없음.
- 허용: 짧은 이동(≤16px)·투명도 변화, 레이더 값이 부드럽게 바뀌는 정도. 금지: 화면 흔들림, 번쩍임(초당 3회 초과 금지, WCAG 2.3.1), 붉은 점멸, 패럴랙스, 자동 재생 반복 애니메이션, **스프링 반동(overshoot)**, **글자가 한 자씩 찍히는 타자기 효과**, 반짝이는 그라데이션 스켈레톤(shimmer).
- **움직임 줄이기**: `prefers-reduced-motion: reduce` 또는 설정 "움직임 줄이기"가 켜지면 이동·크기 변화는 없애고 투명도 변화만(≤120ms) 남긴다. `motion` 라이브러리는 `useReducedMotion()`과 설정값을 함께 본다.
- 소리와 움직임은 같은 이벤트에 맞추되, 어느 하나가 꺼져도 의미가 전달돼야 한다(`BR-43`).

---

## 7. 핵심 컴포넌트

공통: 상태(기본·hover·pressed·focus·disabled·selected)를 모두 정의하고, 터치 대상 44px 이상, 키보드로 같은 동작 가능. hover는 바탕을 `surface-muted`로, pressed는 테두리를 `text`로 바꾼다(그림자·떠오름 없음).

### 7.1 사건 브리핑 카드 `IncidentBriefCard` (`FR-02`) — 보고서 양식 머리
- 내용: 호기(현재 한글명 + 원문 시설명), 일시(KST), 사건 당시 상태, 원자로·발전기 출력, 계통. **원인·정지유형·등급은 공개 전 숨김**.
- 모양: 위쪽 2px 머리 괘선 → 한 줄 메타(`text-meta`): 왼쪽 "실제 사건 기록 · KINS OPIS", 오른쪽 일자 → 명조 제목(사건명 원문) + "현재 명칭" → **양식 칸 격자**(모바일 2열, `sm` 이상 3열). 칸 = 고정폭 번호·라벨(`01 호기`, `text-muted`) 위에 값(`text-body`), 칸 사이 1px `border`.
- 숨긴 칸(원인·정지유형·등급): `hatch` 빗금 + 가운데 `surface` 띠에 "기록 공개 후 표시"(`text-secondary`). 스크린리더 "원인: 기록 공개 후 표시".
- 아래 끝에 각주 표시 줄. 경고색·아이콘 없음. 카드 아래 주 버튼 "근무 시작"(`SCR-03`).

### 7.2 타임라인 카드 `TimelineCard` (`FR-03`) — 근무일지 한 줄
- 카드 한 장 = 사실 한 덩어리(1~3문장). **여백 열**에 기록 번호 `03`(고정폭)과, 데이터에 있을 때만 시각 `14:32`. 데이터에 없는 시각·초를 만들지 않는다.
- 본문 아래 오른쪽 정렬로 각주 표시 `[p.3]`(탭하면 인용문을 시트로 보여 줌).
- 진행 표시(진행 점): 카드 묶음 위에 `02 / 06`(`text-meta`) + 눈금 막대(칸 6개, 높이 2px, 지난 칸 `text`, 남은 칸 `border`). 스크린리더 "카드 2 / 6". 둥근 점(●○○) 대신 눈금을 쓴다.
- 카드 묶음은 `shadow-stack`으로 "아래에 다음 장이 있음"을 표시. 넘기기: 스와이프, "다음" 버튼, 키보드 ←/→. 스와이프만으로 조작하게 만들지 않는다(WCAG 2.5.7).
- 용어는 점찍기 밑줄 `GlossaryTerm` → 탭하면 짧은 정의 팝오버(`FR-21`). 팝오버는 직각, 1px `border-strong`, 머리 괘선. 정의 출처 표시.

### 7.3 판단 선택지 `DecisionChoice` (`FR-04`) — 양식의 선택 칸
- 세로 목록 2~4개, 최소 높이 56px, 왼쪽에 20px 네모 칸 + 고정폭 기호 `A`~`D`, 왼쪽 정렬 문장, 1px `border-strong` 테두리, 2px 모서리.
- 선택하면: 테두리 `primary` 2px, 네모 칸을 `primary`로 채우고 흰 `✓`, 오른쪽에 `text-meta` "선택함". 포커스(먹 3px 링)와 선택(청인 2px 테두리)은 색·두께로 구분된다.
- 가상 선택지에는 `FictionalBadge`("가상 상황")를 문장 앞에(`BR-13`), 선택지 테두리도 점선.
- 선택 후 피드백 시트: 관련 속성 배지(`PA1` 형식 + 속성명 원문), "왜 안전에 도움이 되는가" 설명. "정답/오답", "틀렸습니다" 같은 표현 금지(`BR-15`). 피드백 제목(명조) 예: "이 선택이 지키는 것", "다른 관점도 있어요".

### 7.4 브레이크포인트 선택기 `BreakpointSelector` (`FR-05`) — 절취선
- 1단계: 타임라인 축소 목록(여백 열 번호 + 카드 제목 한 줄, 가는 괘선 행)에서 "여기서 고리를 끊을 수 있었다" 지점 1개 선택(라디오 그룹). 선택한 행 아래에 청인 잉크 **절취선**(1px 점선, 전체 폭)과 라벨 "여기서 끊을 수 있었다"(`text-meta`)가 나타난다.
- 2단계: 원칙 칸 10개(가로 스크롤 금지, 2~5열 격자). 칸 = 고정폭 코드(크게) + 원칙명(작게), 1px `border-strong`, 왼쪽 위 3px 원칙 색 눈금. 선택 시 청인 2px 테두리 + `✓`. 필요하면 속성 칸.
- 결과: 검수된 해설과 비교. 두 열 표 "내 선택 | 검수 해설", 검수 해설 쪽 머리에만 작은 검인 도장(M5). 일치하면 "검수 해설과 같은 지점이에요", 다르면 "검수 해설은 이 지점을 봤어요"와 함께 두 지점을 나란히. 복수 정답 지원.

### 7.5 실제 기록 공개 패널 `RevealPanel` (`FR-06`, `FR-32`) — 도장 찍힌 기록
- 패널 위에 **이중 괘선 구분선** + 가운데 라벨 "여기부터는 실제 기록입니다". 가상 분기 내용과 섞지 않는다.
- 오른쪽 위 **검인 도장**: `stamp` 색 이중 테두리, 3px 모서리, -2° 기울임, 세 줄 `text-meta` — "실제 기록" / "OPIS 원문 대조" / 원문 스냅샷 날짜(데이터 값). 도장은 장식(`aria-hidden`)이고 같은 정보는 구분선 라벨과 출처 문구에 글자로 있다. 거친 고무 질감 없음.
- 실제 경과 요약: 타임라인과 같은 여백 열 형식, 각 문장 각주 표시. 분류값 표(원인·정지유형·등급 — OPIS 값 그대로, `BR-16`): 왼쪽 96px 라벨 열(`text-meta`), 가는 괘선 행.
- 주 버튼 **"OPIS 원문 보기"**(`ExternalLink`, 새 탭, 모바일 전체 폭). 아래에 출처 문구(10.2절)와 검색 안내(`OQ-04`).
- 보조 텍스트 링크 "내용 오류 신고"(아이콘 없음).

### 7.6 교훈 카드 `LessonCard` (`FR-07`, `FR-17`) — 색인 카드
- 비율 5:3(색인 카드), 직각, 1px `border-strong`. 위쪽 머리 줄 아래 **3px 원칙 색 괘선**(색인 카드의 머리 선), 오른쪽 위 고정폭 분류 번호(`PA1`), 명조 교훈 제목, 관련 속성 배지, 출처 사건(일자 고정폭·호기). 뒷면/펼침: 교훈 본문을 `rule-ledger` 줄 위에(줄 간격 = 본문 줄높이), 근거 인용.
- 미획득: 바탕 없는 점선 테두리 카드 + "아직 만나지 않은 교훈" + 원칙 코드만. 조직·배경(C) 속성 카드는 "배경" 라벨(`BR-39`).
- 획득 연출: 200ms 투명도·8px 위로(움직임 줄이기 시 투명도만) + `sfx.lesson.earned` + 화면 문구 "교훈 카드를 얻었어요".

### 7.7 원칙 레이더 `PrincipleRadar` (`FR-18`) — 계측 도표
- 10축 SVG, 기술 도표처럼: 25/50/75/100% 십각형 눈금선(1px `border`), 축선(1px `border`), 축 끝 고정폭 코드(PA…, `text-secondary`) + 툴팁에 원칙명, 100% 눈금에 작은 숫자 표기.
- 값 영역: `primary` 1.5px 선 + `primary` 10% 채움, 꼭짓점 4×4px 네모 표식. 결과 화면에서는 이전 값을 `border-strong` 점선 다각형으로 함께 보여 변화를 읽게 한다. 그라데이션·빛 번짐·원형 점 없음.
- 조직·배경 원칙(점수 없음)은 축을 점찍기 선으로, 값 대신 "알아봄" 표시.
- **같은 정보를 표로도 제공**: 차트 아래 "표로 보기" 토글(원칙·점수·획득 카드 수, 괘선 표). SVG에는 `role="img"` + 요약 `aria-label`.
- 변화 연출은 ≤320ms, 움직임 줄이기 시 즉시 반영.

### 7.8 원칙 배지 `PrincipleBadge` (10종) — 꼬리표
- 크기: sm(높이 24px, 고정폭 코드만 + `aria-label` 원칙명), md(32px, 고정폭 코드 + 원칙명). 2px 모서리, 원칙 색 바탕, 흰 글자. 고대비 모드는 2.3절.
- 속성 배지 `AttributeBadge`: 바탕 `surface` + 원칙 색 1px 테두리 + 원칙 색 글자(대비는 2.2절 `surface` 열 값, `bg` 위 배치 금지).

### 7.9 기타
- `FictionalBadge`(연필 초안): `fictional-bg` + `fictional-text` + 1px 점선 테두리 + "가상 상황"(`text-meta`). 아이콘 없음.
- `EvidenceChip`(각주 표시, M4): `evidence-text` 고정폭 `[p.N]`, 점찍기 밑줄, 바탕 없음(눌림·hover 때 `evidence-bg`). 보이는 높이 24px, 누르는 영역 44×44px. 스크린리더 "보고서 N쪽 근거". 인용 시트: 왼쪽 2px `border-strong` 들여쓴 인용문 + "— 사건조사보고서 N쪽"(`text-meta`).
- `SourceLink`: 밑줄 텍스트 링크 + `ExternalLink` + 새 탭 안내 문구(스크린리더 "새 탭에서 열림").
- `Sheet`(하단 시트): 모바일 하단에서 올라옴(직각, 위쪽 2px 머리 괘선, `scrim`), 데스크톱은 오른쪽 패널(왼쪽 1px 괘선). 포커스 가둠, `Esc` 닫기.
- `BottomTabBar`(색인 탭): 홈·도감·아카이브·설정 **글자 레이블**, 높이 56px + 안전 영역, 위쪽 1px 괘선. 현재 탭은 위쪽 2px `primary` 선 + 굵게 + `aria-current="page"`. `lg` 이상은 왼쪽 레일(같은 규칙, 왼쪽 선).
- `SoundToggle`: 상단 바 44×44px, 아이콘 + 시각적 텍스트 또는 `aria-pressed`(`FR-43`).
- `VolumeSlider`: 네이티브 `input type="range"`(`accent-color: primary`), 0~100, 레이블·현재값 고정폭 표시(`FR-42`).

---

## 8. 화면 패턴

- 모바일 플레이: 상단 바(왼쪽 "나가기 · 저장됨", 가운데 `text-meta` "단계 2 / 5", 오른쪽 소리 토글, 아래 1px 괘선) → 본문 카드 → 하단 고정 주 버튼("다음", "선택 확정", 직각에 가까운 2px 모서리, 전체 폭). 한 화면에 주 버튼 하나.
- 홈(`SCR-02`): 가운데 히어로 + 기능 카드 3장 구성을 쓰지 않는다. 위에서부터 날짜 줄(`text-meta`) → 명조 화면 제목 → "오늘의 기록" 양식 카드 1장 → 코스는 **목차**처럼(번호, 제목, 점선 리더, 진행 `2 / 5`).
- 도감(`SCR-09`): 색인 카드 서랍 — 원칙 탭(글자) × 카드 격자. 아카이브(`SCR-10`): 장부형 목록 — 여백 열에 일자(고정폭), 본문에 사건명, 가는 괘선 행.
- 데스크톱 플레이(`lg`): 왼쪽 기록 단(지금까지 본 카드가 근무일지처럼 쌓임), 오른쪽 작업 시트(현재 단계). 키보드 단축키는 화면에 `text-meta`로 표시(예: "→ 다음").
- 빈 상태·오류: 일러스트·아이콘 대신 빈 양식(괘선 2~3줄 + "기록 없음") + 한 줄 설명 + 행동 버튼. 데이터 로딩 실패 문구 예: "자료를 불러오지 못했어요. 연결을 확인하고 다시 시도해 주세요."
- 로딩: 괘선 모양 스켈레톤(`surface-muted` 막대, 투명도 맥동 1.2초, 움직임 줄이기 시 정지). 반짝임 그라데이션 금지.

---

## 9. 접근성 (WCAG 2.2 AA, `NFR-05`, `NFR-17`)

| 항목 | 기준 |
|---|---|
| 명암비 | 본문 4.5:1, 큰 글자(24px 또는 19px 굵게) 3:1, 비텍스트 UI 3:1 — 2절 토큰 사용 시 충족 |
| 포커스 | 모든 대화형 요소에 보이는 포커스(3px `focus` 먹색 + 2px 간격, 선택 상태의 청인 2px 테두리와 구분), 포커스가 고정 헤더·하단 탭에 가려지지 않음(2.4.11) |
| 키보드 | 모든 기능 키보드로 가능, 포커스 순서 = 시각 순서, 시트·대화상자 포커스 가둠·복귀 |
| 끌기 대체 | 스와이프·끌기에는 버튼 대안(2.5.7) |
| 대상 크기 | 44×44px 이상(2.5.8보다 엄격) |
| 스크린리더 | 랜드마크(header·nav·main), 화면 제목 `h1`, 단계 변경은 `aria-live="polite"`로 알림, 근거 칩은 "보고서 3쪽 근거" |
| 소리 | 소리만으로 정보 전달 금지(1.3.3), 배경음악·전체 음소거 제어(1.4.2), 첫 사용자 동작 전 무음 |
| 움직임 | 6절, 번쩍임 금지(2.3.1) |
| 언어 | `<html lang="ko">`, 영문 코드(PA1 등)는 그대로 읽혀도 되게 `aria-label`에 원칙명 병기 |
| 오류 | 가져오기 실패 등은 원인과 해결 방법을 텍스트로(3.3.1, 3.3.3) |
| 인증 | 로그인 없음(3.3.8 해당 없음) |

E2E에서 `@axe-core/playwright`로 serious·critical 위반 0건을 확인한다.

---

## 10. 문구 규칙

### 10.1 기본
- 존댓말 해요체. 짧은 문장(한 문장 40자 안팎). 능동형. 전문 용어는 처음 나올 때 풀이(`FR-21`).
- 사람을 탓하지 않는다: "운전원이 실수했다" → "절차 확인 단계가 빠졌다"(원문에 근거가 있을 때만). 실명·개인 특정 금지(`BR-11`).
- 사실 문장은 원문을 넘지 않는다. 추측·과장 금지(`BR-01`, `BR-10`).

### 10.2 출처 표기 형식
- 사실 문장 근거 칩: "보고서 p.3". 인용 시트: "“(원문 인용)” — 사건조사보고서 3쪽".
- 공개 패널 출처 문구: "출처: KINS 원자력안전정보공개센터(OPIS) 원전 사고·고장 현황, YYYY-MM-DD ○○호기 사건. 원문은 OPIS에서 일자·호기로 검색해 확인할 수 있어요." (형식 예시 — 일자·호기는 데이터 값으로 채움)
- 원칙·속성: "한수원 원자력안전문화 10원칙 및 40속성 (INPO 12-012 기반)"(`FR-22`).
- 앱 정보 화면: 데이터 버전(contentVersion), 원문 스냅샷 날짜, 소리 출처. 현재 계정(Pay as you go, 무료 등급 조건)은 출처 표기가 필요하므로 "Sound effects: elevenlabs.io"와 "Music: Eleven Music"(배경음악)을 적는다(도메인 `BR-46`, `OQ-16`).

### 10.3 가상 요소 표시
- 가상 선택지·가상 분기: 앞에 "가상 상황" 배지. 피드백에 "이 선택지는 학습을 위해 만든 가상 상황이에요"를 첫 사용 때 한 번 안내.
- 테스트용 가상 사건(`SCN-FIXTURE`)은 제목에 "[테스트용 가상 사건]"을 붙이고 릴리스 데이터에 넣지 않는다.

### 10.4 금지 표현 (근거 검증기 `verify.py`가 자동 검사)
- 선정적 수식어: "끔찍한", "충격적인", "참사", "대재앙", "아찔한", "공포의", "죽음의".
- 판정·비난: "정답", "오답", "틀렸습니다", "실패자", "책임자는 ○○".
- 사망·부상 묘사: 게임 데이터에는 사망사고 사건이 없다(`BR-12`). 부상 사건(예: 2007-05-07, 2019-03-08, 2016-07-25)은 원문 수준을 넘는 신체 묘사 금지.
- 위 목록은 시작점이며 `scripts/preprocess/verify.py`의 금지어 목록과 함께 관리한다.

### 10.5 예시
| 상황 | 쓰는 문구 | 쓰지 않는 문구 |
|---|---|---|
| 판단 피드백(도움 되는 선택) | "작업 전에 한 번 더 확인하면, 놓친 이상 징후를 잡을 수 있어요." | "정답! 완벽해요!" |
| 판단 피드백(다른 선택) | "이 선택도 이해돼요. 다만 이 상황에서는 절차서를 먼저 확인하는 쪽이 더 안전했어요." | "오답입니다." |
| 공개 화면 도입 | "여기부터는 실제 기록입니다." | "충격적인 진실이 밝혀집니다!" |

---

## 11. 사운드 디자인 (`FR-40`~`FR-43`, `BR-42`~`BR-46`)

### 11.1 팔레트와 성격
- 성격: **차분함, 따뜻함, 절제**. 화면의 "기록철" 콘셉트(1.2절)와 같은 재료감 — "조용한 사무실에서 기록철을 넘기는 소리": 종이, 나무 책상, 펠트, 부드러운 나무 타악. 보상감은 작고 부드럽게(축하 팡파르·잭팟 소리 아님).
- 재료: 펠트 피아노, 마림바·칼림바 같은 나무·부드러운 타악, 종이·나무 질감의 폴리, 따뜻한 패드. 음역은 중음 위주, 날카로운 고음 금속성 소리 피함.
- 조성 통일: 음이 있는 효과음과 배경음악은 같은 계열(예: D 장조 5음 음계)로 맞춰 겹쳐도 거슬리지 않게 한다 [기본값 적용, 변경 가능].
- **쓰지 않는 소리**(`BR-42`): 사이렌, 경보 혼·클랙슨, 반복 비프·버저, 주제어실 경보음과 비슷한 단음 반복, 카운트다운, 폭발·굉음·지진음, 물이 밀려드는 소리·기계 파손음 같은 사고 재현, 비명·심장박동·긴장감 고조용 드론, 방사선 계측기 클릭음.
- 보컬·내레이션 없음(MVP).

### 11.2 기술 사양 [기본값 적용, 변경 가능]
| 항목 | 효과음(SFX) | 배경음악(BGM) |
|---|---|---|
| 형식 | MP3, 모노, 44.1kHz, 96kbps | MP3, 스테레오, 44.1kHz, 128kbps |
| 길이 | 0.15~1.6초(생성은 API 최소 0.5초로 하고 후처리에서 자름) | 45~75초 루프(기본 60초) |
| 라우드니스 | -18 LUFS(±1.5), true peak ≤ -3 dBTP | -24 LUFS(±1.5), true peak ≤ -2 dBTP |
| 용량 | 1개 ≤30KB, 합계 ≤250KB | 1곡 ≤1.2MB, 합계 ≤3.6MB |
| 처리 | 앞 무음 ≤10ms, 끝 페이드 20~50ms | 루프 이음새 교차 페이드, 클릭 없음 |
| 기본 볼륨 | 60% | 30% |

- 동시에 나는 효과음은 최대 2개. 같은 효과음은 80ms 안에 다시 울리지 않게 묶는다(연타 방지).
- 배경음악 교차 페이드 ≤1초. 페이지가 숨겨지면 멈춤(`NFR-15`).

### 11.3 큐별 사양과 예시 프롬프트
프롬프트는 영어로 쓴다(공식 문서 예시가 영어이고, 동작·재료·공간·분위기를 묘사하라고 안내함 — https://elevenlabs.io/docs/capabilities/sound-effects). 아래는 **첫 생성용 예시**이며, 청취 검수 결과에 따라 고친다.

| cueId | 재생 시점 / 함께 보이는 화면 표시 | 목표 길이 | 예시 프롬프트 |
|---|---|---|---|
| `sfx.ui.tap` | 주요 버튼 탭 / 버튼 눌림 상태 | 0.15초 | "A single soft tap of a fingertip on a felt-covered wooden desk, very short, dry, close and quiet" |
| `sfx.card.reveal` | 타임라인 카드 넘김 / 카드 이동·진행 점 | 0.35초 | "A paper index card sliding gently across a smooth wooden desk, soft and brief, quiet room" |
| `sfx.decision.select` | 선택지 확정 / 선택 테두리·체크·"선택함" | 0.4초 | "One mellow muted marimba note, soft attack, warm wooden tone, short natural decay" |
| `sfx.feedback.insight` | 안전에 도움이 되는 판단 피드백 / 피드백 시트 제목 | 0.9초 | "Two soft ascending felt piano notes, warm and calm, a quiet feeling of understanding" |
| `sfx.breakpoint.found` | 브레이크포인트가 검수 해설과 일치 / "검수 해설과 같은 지점이에요" | 1.1초 | "A soft wooden click followed by one low warm marimba note, like a small wooden latch gently opening" |
| `sfx.lesson.earned` | 교훈 카드 획득 / 카드 등장·"교훈 카드를 얻었어요" | 1.4초 | "Three gentle ascending kalimba notes with a soft warm pad tail, calm, modest and respectful" |
| `sfx.radar.update` | 레이더 값 변화 / 레이더 영역 변화·표 값 | 0.8초 | "A soft airy breath of wind with a faint warm tone rising slightly, subtle and quiet" |
| `bgm.title` | 타이틀·홈·도감·아카이브 | 60초 루프 | "Calm and hopeful ambient instrumental for a learning app. Soft felt piano over a warm string pad, slow tempo around 70 BPM, gentle, steady and respectful, light and open, suitable for seamless looping" |
| `bgm.briefing` | 브리핑~브레이크포인트 | 60초 루프 | "Focused and thoughtful ambient instrumental. Sparse muted piano motifs over a soft low pad with light felt mallets, about 80 BPM, attentive and neutral mood, even dynamics, suitable for seamless looping" |
| `bgm.reveal` | 실제 기록 공개~결과 | 60초 루프 | "Quiet reflective instrumental. Slow warm strings and soft piano, about 64 BPM, contemplative and respectful, gentle resolution, even dynamics, suitable for seamless looping" |

- 효과음 파라미터 시작값: `model_id: eleven_text_to_sound_v3`, `prompt_influence: 0.4`, `duration_seconds: 0.5~1.5`, `loop: false`. 배경음악: `model_id: music_v2_5`, `music_length_ms: 60000`, `force_instrumental: true`. 대안: 배경음악이 너무 "곡"처럼 들리면 Sound Effects API의 `loop: true`(최대 30초) 앰비언트 패드로 바꾼다.
- "오답" 효과음은 만들지 않는다(`BR-15`).

### 11.4 프롬프트 작성 규칙
1. **재료·동작·공간·분위기**를 쓴다: 무엇이(펠트 피아노), 어떻게(부드럽게 두 음 올라감), 어디서(조용한 방), 어떤 느낌(차분함).
2. 길이·반복 횟수 지시는 정확히 지켜지지 않을 수 있으니(공식 문서) 길이는 파라미터와 후처리로 맞춘다.
3. **금지어는 부정문으로도 쓰지 않는다**("no alarm"도 금지). 모델이 단어 자체에 끌릴 수 있고, 자동 검사도 막는다. 대신 원하는 성질을 긍정형으로 쓴다("even dynamics", "calm").
4. 실존 아티스트·작곡가·곡·앨범·레이블 이름 금지(Music Terms 2.1).
5. 사건·발전소·사람 이름을 프롬프트에 넣지 않는다(소리는 특정 사건을 묘사하지 않음, `BR-42`).
6. 큐마다 효과음 후보 3개, 배경음악 후보 2개를 만들고(Pay as you go 10,000 크레딧 예산, 도메인 `OQ-16`, PRD 8.4절·`AI-13`), 프롬프트를 바꾸면 `cues.yaml`에 변경 이유를 남긴다.

### 11.5 금지어 목록 (자동 검사, 대소문자·복수형 포함)
영어: siren, alarm, klaxon, horn, alert, warning, beep, buzzer, countdown, emergency, evacuation, explosion, blast, boom, crash, rumble, earthquake, collapse, scream, heartbeat, gunshot, geiger, radiation, panic, horror, dread, tension, tense, thriller, suspense, braam, epic, cinematic hit, glitch, drone.
한국어(설명·주석에 쓸 때도 검사): 사이렌, 경보, 경고음, 비상, 대피, 폭발, 굉음, 지진, 붕괴, 비명, 심장박동, 방사선, 공포, 긴장.

### 11.6 사용자 청취 검수 체크리스트 (`OWNER_FINAL`, `BR-44`)
휴대폰 스피커와 이어폰 두 가지로, 기본 볼륨(효과음 60%, 배경음악 30%)에서 듣는다.
- [ ] 실제 발전소 경보·비상 신호·사이렌과 비슷하게 들리지 않는다
- [ ] 놀라거나 불안해지는 소리가 아니다(갑자기 큰 소리, 날카로운 고음 없음)
- [ ] 사고 장면을 떠올리게 하는 소리(물, 파손, 충격)가 아니다
- [ ] 반복해서 들어도 거슬리지 않는다(효과음 20회, 배경음악 3회 반복)
- [ ] 배경음악 루프 이음새가 들리지 않는다
- [ ] 효과음이 배경음악 위에서 잘 들리지만 튀지 않는다
- [ ] 보상 소리가 경박하거나 도박 게임처럼 들리지 않는다

---

## 12. 화면 문구·소리·움직임 연결표

| 이벤트 | 화면 표시(필수) | 움직임 | 소리 |
|---|---|---|---|
| 카드 넘김 | 진행 표시 `02 / 06`·눈금 갱신, 새 카드 | 200ms 8px 이동(줄이기: 투명도) | `sfx.card.reveal` |
| 선택 확정 | 청인 테두리·`✓`·"선택함" | 120ms | `sfx.decision.select` |
| 도움 되는 판단 피드백 | 시트 제목 "이 선택이 지키는 것" | 시트 200ms | `sfx.feedback.insight` |
| 브레이크포인트 일치 | 문구 "검수 해설과 같은 지점이에요" + 절취선 | 320ms 강조 테두리 | `sfx.breakpoint.found` |
| 실제 기록 공개 | 이중 괘선 구분선 "여기부터는 실제 기록입니다" + 검인 도장 | 패널 320ms, 도장 160ms(줄이기: 투명도만) | 효과음 없음, `bgm.reveal`로 교차 페이드 |
| 교훈 카드 획득 | 카드 + "교훈 카드를 얻었어요" | 200ms | `sfx.lesson.earned` |
| 레이더 갱신 | 레이더(이전 값 점선) + 표 값 | 320ms | `sfx.radar.update` |

---

## 13. Tailwind 토큰 매핑 (Tailwind v4, `src/index.css`)

~~~css
@import "tailwindcss";

@font-face { font-family: "Pretendard Variable"; src: url("/fonts/PretendardVariable-subset.woff2") format("woff2-variations"); font-weight: 400 700; font-display: swap; }
@font-face { font-family: "MaruBuri"; src: url("/fonts/MaruBuri-SemiBold-subset.woff2") format("woff2"); font-weight: 600; font-display: swap; }
@font-face { font-family: "IBM Plex Mono"; src: url("/fonts/IBMPlexMono-Regular-latin.woff2") format("woff2"); font-weight: 400; font-display: swap; }
@font-face { font-family: "IBM Plex Mono"; src: url("/fonts/IBMPlexMono-Medium-latin.woff2") format("woff2"); font-weight: 500; font-display: swap; }

@theme {
  /* 종이·먹·청인 잉크 */
  --color-bg: #F2EFE8;
  --color-surface: #FBFAF6;
  --color-surface-muted: #E7E3DA;
  --color-text: #1A1D21;
  --color-text-secondary: #43474D;
  --color-text-muted: #5A5E64;
  --color-primary: #2A3D9C;
  --color-primary-hover: #1F2E78;
  --color-on-primary: #FFFFFF;
  --color-border: #D3CEC2;
  --color-border-strong: #7A766D;
  --color-rule-ledger: #C9D3E3;
  --color-hatch: #D9D4C8;
  --color-focus: #1A1D21;
  --color-info-bg: #E6E9F2;
  --color-evidence-text: #2A3D9C;
  --color-evidence-bg: #E6E9F2;
  --color-stamp: #2A3D9C;
  --color-fictional-text: #6B4410;
  --color-fictional-bg: #F1E6CC;
  --color-success-text: #2C5A36;
  --color-success-bg: #E2EBDF;
  --color-error-text: #A3271C;
  --color-error-bg: #F6E3DF;
  --color-scrim: rgb(26 29 33 / 0.45);

  /* 원칙 색(안료 잉크) */
  --color-principle-pa: #0F4E80;
  --color-principle-qa: #765A9B;
  --color-principle-co: #007C7B;
  --color-principle-la: #794B00;
  --color-principle-dm: #116C36;
  --color-principle-we: #AE456B;
  --color-principle-cl: #5A3531;
  --color-principle-pi: #AF533B;
  --color-principle-rc: #3D4203;
  --color-principle-wp: #4B514F;

  /* 글꼴 */
  --font-sans: "Pretendard Variable", Pretendard, -apple-system, "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", system-ui, sans-serif;
  --font-serif: "MaruBuri", "Noto Serif KR", "AppleMyungjo", "Batang", serif;
  --font-mono: "IBM Plex Mono", "Pretendard Variable", ui-monospace, "SFMono-Regular", Menlo, monospace;

  --text-meta: 0.8125rem;     --text-meta--line-height: 1.4;   --text-meta--letter-spacing: 0.02em;
  --text-caption: 0.8125rem;  --text-caption--line-height: 1.5;
  --text-small: 0.875rem;     --text-small--line-height: 1.55;
  --text-body: 1rem;          --text-body--line-height: 1.65;
  --text-lead: 1.125rem;      --text-lead--line-height: 1.6;
  --text-title: 1.25rem;      --text-title--line-height: 1.4;   --text-title--letter-spacing: -0.01em;
  --text-headline: 1.5rem;    --text-headline--line-height: 1.35; --text-headline--letter-spacing: -0.01em;
  --text-display: 1.875rem;   --text-display--line-height: 1.3;  --text-display--letter-spacing: -0.015em;

  /* 모서리: 의도적으로 각지게 */
  --radius-chip: 2px;
  --radius-button: 2px;
  --radius-card: 0px;
  --radius-sheet: 0px;
  --radius-stamp: 3px;

  /* 높이: 그림자 대신 선 */
  --shadow-card: none;
  --shadow-stack: 3px 3px 0 -1px var(--color-surface), 3px 3px 0 0 var(--color-border-strong);

  --spacing-margin: 3.5rem; /* 여백 열 56px */
  --ease-standard: cubic-bezier(0.2, 0, 0, 1);
}

@utility rule-head { border-top: 2px solid var(--color-text); }
@utility rule-double { border-top: 3px double var(--color-text); }
@utility hatch { background-image: repeating-linear-gradient(-45deg, var(--color-hatch) 0 1px, transparent 1px 6px); }
@utility ledger { background-image: repeating-linear-gradient(to bottom, transparent 0 calc(1.65em - 1px), var(--color-rule-ledger) calc(1.65em - 1px) 1.65em); }

html { word-break: keep-all; overflow-wrap: anywhere; background: var(--color-bg); color: var(--color-text); }
:focus-visible { outline: 3px solid var(--color-focus); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 1ms !important; transition-duration: 1ms !important; }
}
[data-contrast="high"] { --color-text: #000000; --color-text-secondary: #1A1D21; --color-text-muted: #1A1D21; --color-border: #1A1D21; --color-border-strong: #1A1D21; --color-hatch: transparent; --color-rule-ledger: transparent; }
~~~

- 사용 예: `bg-surface border border-border rounded-card` (그림자 클래스 없음), `rule-head`, `font-serif text-title`, `font-mono text-meta text-text-muted`, `bg-primary text-on-primary hover:bg-primary-hover rounded-button`, `bg-principle-pa`, `shadow-stack`(타임라인 묶음만).
- 금지 클래스(리뷰에서 거절): `shadow-sm`~`shadow-2xl`, `rounded-lg` 이상·`rounded-full`(슬라이더 제외), `bg-gradient-*`, `backdrop-blur-*`, `from-*`/`via-*`/`to-*`.
- 브레이크포인트는 Tailwind 기본값(sm 640, md 768, lg 1024, xl 1280)을 그대로 쓴다.
- 임의 색 값(`bg-[#...]`) 금지. 새 색이 필요하면 이 문서에 토큰과 명암비를 먼저 추가한다.
- `--text-*--letter-spacing`은 Tailwind v4 `@theme` 텍스트 하위 속성이다. 고대비 모드에서 빗금·색인 줄은 투명해지고 글자로만 표시된다(2.3절).

---

## 14. AI 느낌 점검표 (UI 리뷰용)

UI 작업 결과물(화면 캡처 360px·1280px)을 아래로 확인한다. **하나라도 "예"면 고친 뒤 다시 리뷰**한다.

| # | 거절 신호 | 대신 |
|---|---|---|
| A1 | 흐린 그림자로 떠 있는 둥근 카드가 반복된다 | 직각 + 괘선, 층은 바탕색·선으로(4.3·4.4절) |
| A2 | 모든 모서리가 같은 둥글기(8~16px), 알약 모양 칩·버튼 | 카드 0, 조작 요소 2px |
| A3 | 그라데이션 배경·블롭·유리 효과(blur)·빛 번짐 | 단색 종이 바탕 |
| A4 | 제목마다 아이콘·이모지가 붙어 있다 | 활자와 번호(5.1절) |
| A5 | 청록·슬레이트·보라-파랑 계열 SaaS 색, 강조색이 여러 개 | 종이·먹 + 청인 잉크 하나(1.2절 비율) |
| A6 | 한 글꼴(굵기만 바꾼 고딕)로 모든 위계를 만든다 | 명조 제목 + 고딕 본문 + 고정폭 메타 |
| A7 | 가운데 정렬 히어로 + 기능 카드 3장 | 왼쪽 정렬, 양식·목차·장부 패턴(8절) |
| A8 | 큰 숫자 KPI 타일·도넛 차트·진행 원 | 양식 칸, 눈금 막대, 계측 도표식 레이더 |
| A9 | 근거가 배경색 칩 + 문서 아이콘으로 표시된다 | 각주 표시 `[p.N]` |
| A10 | 날짜·코드·쪽수가 본문 글꼴로 섞여 있다 | `text-meta` 고정폭 |
| A11 | 장식용 영어 대문자 라벨, 의미 없는 일련번호·바코드 | 한국어 라벨, 데이터에 있는 값만 |
| A12 | 바랜 종이 사진·커피 얼룩·타자기 효과 같은 복고 흉내 | 색·선·활자만으로 종이 느낌 |
| A13 | 도장이 한 화면에 둘 이상이거나 장식으로 쓰인다 | 공개 패널·검수 해설에만(M5) |
| A14 | 붉은색·점멸·흔들림으로 긴박감을 만든다 | T2, 6절 |
| A15 | 스프링 반동·shimmer 스켈레톤·자동 반복 애니메이션 | 6절 종이 손놀림 |
| A16 | 사진·AI 생성 이미지·3D 일러스트 | 개념도(캡션·출처) 또는 활자 구성(5.2절) |

통과 조건에는 기존 접근성(9절)과 문구 규칙(10절)이 그대로 포함된다.
