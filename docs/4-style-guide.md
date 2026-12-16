# 4. 스타일 가이드 — opis-edu-game (모바일 우선)

| 항목 | 값 |
|---|---|
| 문서 ID | DOC-4 (`docs/4-style-guide.md`) |
| 버전 / 상태 | v0.2 · 2016-07-25 유지 결정·ElevenLabs 출처 표기 반영(2026-12-16) |
| 선행 문서 | 도메인 v0.5, PRD v0.4, `docs/3-architecture.md` v0.2 |
| 적용 | `/develop-feature` 스킬은 UI 작업마다 이 문서를 **반드시** 적용한다(`CLAUDE.md` 5장). |

> 표시: **[기본값 적용, 변경 가능]** = 기획 단계 기본값, **[가정]** = 확인 필요. 명암비 수치는 WCAG 2.x 상대 휘도 공식으로 계산한 값이다(2026-12-16).

---

## 1. 원칙과 톤

| # | 원칙 | 화면에서의 의미 | 근거 |
|---|---|---|---|
| T1 | **존중** | 실제 발전소·종사자를 비난하거나 조롱하지 않는다. 개인이 아니라 태도·체계에 초점 | `BR-11`, `BR-15` |
| T2 | **비선정성** | 붉은 경고 화면, 폭발·흔들림 효과, 경보음, 공포 연출 금지. 사건은 차분한 기록처럼 보여 준다 | `BR-10`, `NFR-14`, `BR-42` |
| T3 | **교육적 명료함** | 한 화면에 한 가지 일. 짧은 문장, 용어 풀이, 근거 표시 | `FR-03`, `FR-21` |
| T4 | **근거가 보이게** | 사실 문장 옆에 "보고서 p.N", 공개 화면에 "OPIS 원문 보기". 가상 요소는 항상 "가상 상황" 배지 | `BR-02`, `BR-13` |
| T5 | **누구나** | 360px 한 손 조작, 키보드·스크린리더, 소리 없이도 완전한 이해 | `NFR-01`, `NFR-05`, `BR-43` |

시각적 성격: 밝은 바탕, 차분한 청록·남색 계열, 넉넉한 여백, 둥근 모서리(8~16px), 그림자는 아주 약하게. "관제실 경보판"이 아니라 "잘 정리된 교육 노트" 느낌.

---

## 2. 색 토큰

### 2.1 기본 토큰 (라이트 테마)

| 토큰 | 값 | 용도 | 명암비(흰 바탕 / `bg` #F6F7F9) |
|---|---|---|---|
| `bg` | #F6F7F9 | 앱 배경 | — |
| `surface` | #FFFFFF | 카드·시트 | — |
| `surface-muted` | #EEF1F4 | 보조 영역, 비활성 칩 | — |
| `text` | #1B2430 | 본문·제목 | 15.65 / 14.60 |
| `text-secondary` | #4A5565 | 보조 문장 | 7.56 / 7.05 |
| `text-muted` | #5F6875 | 캡션·메타(14px 이상) | 5.64 / 5.26 (`surface-muted` 위 4.97) |
| `primary` | #1F5F8B | 주 버튼, 링크, 선택 상태 | 6.84 / 6.39 |
| `primary-hover` | #174A6D | 버튼 hover·pressed | 9.39 / 8.76 |
| `on-primary` | #FFFFFF | 주 버튼 글자 | `primary` 위 6.84 |
| `border` | #D5DAE1 | 장식용 구분선(정보 전달 X) | 1.41 |
| `border-strong` | #7A8494 | 입력·선택지 테두리(비텍스트 UI 3:1) | 3.78 / 3.53 |
| `focus` | #0B5FCC | 포커스 링(3px, 2px 간격) | 5.96 / 5.56 |
| `info-bg` | #E8F1F8 | 근거·안내 상자 바탕 | `primary` 글자 5.99 |
| `evidence-text` / `evidence-bg` | #38506B / #EEF2F7 | "보고서 p.N" 인용 칩 | 7.39 |
| `fictional-text` / `fictional-bg` | #7A4B00 / #FFF3D6 | "가상 상황" 배지 | 6.72 |
| `success-text` / `success-bg` | #1E6B45 / #E6F4EC | 안전에 도움이 되는 판단 피드백 | 5.71 |
| `error-text` / `error-bg` | #B42318 / #FDECEA | **폼 오류·데이터 로딩 오류에만** | 5.75 |

- 빨간색(`error-*`)은 게임 결과·사건 표현에 쓰지 않는다(T2). "덜 적절한 판단"도 빨간색이 아니라 중립색(`surface-muted` + 설명)으로 보여 준다(`BR-15`).
- 포커스 링은 주 버튼 색과 비슷하므로(대비 1.15) 반드시 2px 바탕색 간격(`outline-offset: 2px`)을 두고 바깥에 그린다.
- 색만으로 의미를 전달하지 않는다: 상태는 항상 아이콘·텍스트를 함께(WCAG 1.4.1).

### 2.2 원칙 색 (10원칙 배지·레이더)
모든 색은 흰 글자와 4.5:1 이상, 흰 바탕 위 도형 3:1 이상이다. 배지는 **색 + 코드 문자(PA 등) + 원칙명**을 함께 보여 준다.

| 코드 | 토큰 | 값 | 흰 글자 대비 |
|---|---|---|---|
| PA | `principle-pa` | #1F5F8B | 6.84 |
| QA | `principle-qa` | #6B4FA3 | 6.42 |
| CO | `principle-co` | #0F6F78 | 5.89 |
| LA | `principle-la` | #7A5200 | 6.92 |
| DM | `principle-dm` | #2F6B3B | 6.39 |
| WE | `principle-we` | #9B3762 | 6.74 |
| CL | `principle-cl` | #3B57A0 | 6.87 |
| PI | `principle-pi` | #A2401C | 6.39 |
| RC | `principle-rc` | #556218 | 6.67 |
| WP | `principle-wp` | #4B5563 | 7.56 |

원칙 이름·문장은 `principles.json` 값을 그대로 쓴다(`BR-38`). 이 문서에 원칙명을 따로 적지 않는다.

### 2.3 고대비 모드 (`FR-34`)
설정에서 켜면: `text` #000000, `text-secondary`·`text-muted` #1B2430, `border`·`border-strong` #1B2430(2px), 그림자 제거, 배지는 흰 바탕 + 원칙 색 2px 테두리 + 검은 글자. 다크 테마는 MVP 범위 밖 [기본값 적용, 변경 가능].

---

## 3. 타이포그래피

- 글꼴: **Pretendard Variable**(SIL OFL 1.1)을 `public/fonts/`에 자체 호스팅(CSP `font-src 'self'`). 대체: `-apple-system, "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", system-ui, sans-serif`. 한글 하위 집합(KS X 1001 2,350자 + 영숫자) woff2로 300KB 이하 목표 [기본값 적용, 변경 가능].
- 한국어 줄바꿈: `word-break: keep-all; overflow-wrap: anywhere;` 본문 줄 길이 최대 34em.
- 숫자: 시각·출력값은 `font-variant-numeric: tabular-nums`.

| 토큰 | 크기/줄높이 | 굵기 | 용도 |
|---|---|---|---|
| `text-caption` | 13px / 1.5 | 500 | 근거 칩, 메타(최소 크기) |
| `text-small` | 14px / 1.55 | 400 | 보조 문장 |
| `text-body` | 16px / 1.65 | 400 | 본문 기본(모바일에서도 16px 미만 금지) |
| `text-lead` | 18px / 1.6 | 500 | 카드 핵심 문장 |
| `text-title` | 20px / 1.4 | 700 | 카드·섹션 제목 |
| `text-headline` | 24px / 1.35 | 700 | 화면 제목 |
| `text-display` | 30px / 1.3 | 800 | 타이틀·결과 화면(드물게) |

- 글자 크기 설정(`FR-34`): 루트 `font-size` 100% / 112.5% / 125%. 모든 크기는 `rem`. 200% 확대에서도 가로 스크롤 없이 읽혀야 한다(WCAG 1.4.4, 1.4.10).
- 사건 제목 원문은 따옴표 없이 그대로, 현재 호기명은 그 아래 `text-small`로 "현재 명칭: 한빛3호기"(`PQ-08`).

---

## 4. 간격·그리드·브레이크포인트

- 간격 단위 4px: `1`=4, `2`=8, `3`=12, `4`=16, `5`=20, `6`=24, `8`=32, `10`=40, `12`=48. 화면 좌우 여백 모바일 16px, 태블릿 24px, 데스크톱 32px.
- 모서리: 칩 999px, 버튼 12px, 카드 16px, 시트 상단 20px. 그림자: `shadow-card` = 0 1px 2px rgba(27,36,48,.06), 0 2px 8px rgba(27,36,48,.06).
- 터치 대상 최소 44×44px(`NFR-01`, WCAG 2.5.8은 24px이지만 더 엄격하게), 인접 대상 사이 8px 이상.
- 안전 영역: 하단 탭·고정 버튼에 `padding-bottom: max(16px, env(safe-area-inset-bottom))`.

| 이름 | 폭 | 레이아웃 |
|---|---|---|
| 기본(모바일) | 360~639px | 1단, 하단 탭, 카드 전체 폭 |
| `sm` | ≥640px | 1단, 카드 최대 560px 가운데 |
| `md` | ≥768px | 1단 + 넓은 여백, 도감 그리드 3열 |
| `lg` | ≥1024px | **플레이 2단**: 왼쪽 타임라인(5/12), 오른쪽 판단·피드백(7/12). 하단 탭 → 왼쪽 레일 |
| `xl` | ≥1280px | 콘텐츠 최대 폭 1200px, 도감 5열 |

360px 기준으로 먼저 만들고 넓혀 간다. 1440px까지 깨짐 없음(`NFR-01`).

---

## 5. 아이콘

- `lucide-react`(ISC 라이선스), 선 두께 1.75, 크기 20/24px. 아이콘만 있는 버튼은 `aria-label` 필수, 가능하면 텍스트 레이블을 함께.
- 쓰는 아이콘(예): 근거 `FileText`, 원문 `ExternalLink`, 가상 `Sparkles` 대신 `PenLine`(창작 표시), 교훈 `BookmarkCheck`, 브레이크포인트 `Scissors` 또는 `Unlink`, 소리 `Volume2`/`VolumeX`, 설정 `Settings`, 오류 신고 `Flag`.
- 쓰지 않는 아이콘: 해골·경고 삼각형 남용·불꽃·폭발·방사능 경고 표지(트레포일)를 장식으로 쓰지 않는다(T2). 방사능 표지는 실제 의미를 설명할 때만.

---

## 6. 움직임

| 토큰 | 값 | 용도 |
|---|---|---|
| `duration-fast` | 120ms | 버튼 눌림, 칩 선택 |
| `duration-base` | 200ms | 카드 넘김, 시트 열기 |
| `duration-slow` | 320ms | 공개 패널 펼침, 레이더 변화 |
| `ease-standard` | cubic-bezier(0.2, 0, 0, 1) | 기본 |

- 허용: 짧은 이동(≤16px)·투명도 변화, 카드 넘김, 레이더 값이 부드럽게 바뀌는 정도. 금지: 화면 흔들림, 번쩍임(초당 3회 초과 금지, WCAG 2.3.1), 붉은 점멸, 패럴랙스, 자동 재생 반복 애니메이션.
- **움직임 줄이기**: `prefers-reduced-motion: reduce` 또는 설정 "움직임 줄이기"가 켜지면 이동·크기 변화는 없애고 투명도 변화만(≤120ms) 남긴다. `motion` 라이브러리는 `useReducedMotion()`과 설정값을 함께 본다.
- 소리와 움직임은 같은 이벤트에 맞추되, 어느 하나가 꺼져도 의미가 전달돼야 한다(`BR-43`).

---

## 7. 핵심 컴포넌트

공통: 상태(기본·hover·pressed·focus·disabled·selected)를 모두 정의하고, 터치 대상 44px 이상, 키보드로 같은 동작 가능.

### 7.1 사건 브리핑 카드 `IncidentBriefCard` (`FR-02`)
- 내용: 호기(현재 한글명 + 원문 시설명), 일시(KST), 사건 당시 상태, 원자로·발전기 출력, 계통. **원인·정지유형·등급은 공개 전 숨김**.
- 모양: `surface` 카드, 위쪽에 작은 라벨 "실제 사건 기록 · KINS OPIS", 아래에 근거 칩. 경고색 없음.

### 7.2 타임라인 카드 `TimelineCard` (`FR-03`)
- 카드 한 장 = 사실 한 덩어리(1~3문장). 오른쪽 아래 근거 칩 `보고서 p.3`(탭하면 인용문을 시트로 보여 줌).
- 카드 묶음 위에 진행 점(●○○○, 스크린리더 "카드 2 / 6"). 넘기기: 스와이프, "다음" 버튼, 키보드 ←/→. 스와이프만으로 조작하게 만들지 않는다(WCAG 2.5.7).
- 용어는 점선 밑줄 `GlossaryTerm` → 탭하면 짧은 정의 팝오버(`FR-21`). 정의 출처 표시.

### 7.3 판단 선택지 `DecisionChoice` (`FR-04`)
- 세로 목록 버튼 2~4개, 최소 높이 56px, 왼쪽 정렬 문장, `border-strong` 1px 테두리. 선택하면 `primary` 2px 테두리 + 체크 아이콘 + "선택함" 텍스트.
- 가상 선택지에는 `FictionalBadge`("가상 상황")를 문장 앞에(`BR-13`).
- 선택 후 피드백 시트: 관련 속성 배지(`PA1` 형식 + 속성명 원문), "왜 안전에 도움이 되는가" 설명. "정답/오답", "틀렸습니다" 같은 표현 금지(`BR-15`). 피드백 제목 예: "이 선택이 지키는 것", "다른 관점도 있어요".

### 7.4 브레이크포인트 선택기 `BreakpointSelector` (`FR-05`)
- 1단계: 타임라인 축소 목록(카드 제목 한 줄씩)에서 "여기서 고리를 끊을 수 있었다" 지점 1개 선택(라디오 그룹).
- 2단계: 원칙 칩 10개(가로 스크롤 금지, 2~5열 그리드) 중 1개, 필요하면 속성 칩.
- 결과: 검수된 해설과 비교. 일치하면 "검수 해설과 같은 지점이에요", 다르면 "검수 해설은 이 지점을 봤어요"와 함께 두 지점을 나란히. 복수 정답 지원.

### 7.5 실제 기록 공개 패널 `RevealPanel` (`FR-06`, `FR-32`)
- 실제 경과 요약(각 문장 근거 칩), 분류값 표(원인·정지유형·등급 — OPIS 값 그대로, `BR-16`).
- 주 버튼 **"OPIS 원문 보기"**(`ExternalLink` 아이콘, 새 탭). 아래에 출처 문구(10.2절)와 검색 안내(`OQ-04`).
- 보조 링크 "내용 오류 신고"(`Flag`).
- 가상 분기 내용과 섞지 않는다. 패널 위에 "여기부터는 실제 기록입니다" 구분선.

### 7.6 교훈 카드 `LessonCard` (`FR-07`, `FR-17`)
- 앞면: 원칙 색 띠(왼쪽 6px), 교훈 제목, 관련 속성 배지, 출처 사건(일자·호기). 뒷면/펼침: 교훈 본문, 근거 인용.
- 미획득: 회색 실루엣 + "아직 만나지 않은 교훈" + 원칙 코드만. 조직·배경(C) 속성 카드는 "배경" 라벨(`BR-39`).
- 획득 연출: 200ms 투명도·살짝 위로(움직임 줄이기 시 투명도만) + `sfx.lesson.earned` + 화면 문구 "교훈 카드를 얻었어요".

### 7.7 원칙 레이더 `PrincipleRadar` (`FR-18`)
- 10축 SVG, 축 레이블은 코드(PA…) + 툴팁에 원칙명. 값 영역은 `primary` 20% 채움 + 2px 선.
- 조직·배경 원칙(점수 없음)은 축을 점선으로, 값 대신 "알아봄" 표시.
- **같은 정보를 표로도 제공**: 차트 아래 "표로 보기" 토글(원칙·점수·획득 카드 수). SVG에는 `role="img"` + 요약 `aria-label`.
- 변화 연출은 ≤320ms, 움직임 줄이기 시 즉시 반영.

### 7.8 원칙 배지 `PrincipleBadge` (10종)
- 크기: sm(높이 24px, 코드만 + `aria-label` 원칙명), md(32px, 코드 + 원칙명). 색은 2.2절, 글자는 흰색. 고대비 모드는 2.3절.
- 속성 배지 `AttributeBadge`: 바탕 `surface` + 원칙 색 1.5px 테두리 + 원칙 색 글자(대비는 2.2절 값 그대로 적용).

### 7.9 기타
- `FictionalBadge`: `fictional-bg` + `fictional-text` + `PenLine` 아이콘 + "가상 상황".
- `EvidenceChip`: `evidence-bg` + `evidence-text` + `FileText` + "보고서 p.N".
- `SourceLink`: 외부 링크 아이콘 + 새 탭 안내 문구(스크린리더 "새 탭에서 열림").
- `Sheet`(하단 시트): 모바일 하단에서 올라옴, 데스크톱은 오른쪽 패널. 포커스 가둠, `Esc` 닫기.
- `BottomTabBar`: 홈·도감·아카이브·설정, 높이 56px + 안전 영역. `lg` 이상은 왼쪽 레일.
- `SoundToggle`: 상단 바 44×44px, 아이콘 + 시각적 텍스트 또는 `aria-pressed`(`FR-43`).
- `VolumeSlider`: 네이티브 `input type="range"`, 0~100, 레이블·현재값 표시(`FR-42`).

---

## 8. 화면 패턴

- 모바일 플레이: 상단 바(나가기 "저장됨", 진행 단계, 소리 토글) → 본문 카드 → 하단 고정 주 버튼("다음", "선택 확정"). 한 화면에 주 버튼 하나.
- 데스크톱 플레이(`lg`): 왼쪽 타임라인 목록(지금까지 본 카드), 오른쪽 현재 단계. 키보드 단축키는 화면에 표시(예: "→ 다음").
- 빈 상태·오류: 일러스트 대신 아이콘 + 한 줄 설명 + 행동 버튼. 데이터 로딩 실패 문구 예: "자료를 불러오지 못했어요. 연결을 확인하고 다시 시도해 주세요."
- 로딩: 스켈레톤(투명도 맥동, 움직임 줄이기 시 정지).

---

## 9. 접근성 (WCAG 2.2 AA, `NFR-05`, `NFR-17`)

| 항목 | 기준 |
|---|---|
| 명암비 | 본문 4.5:1, 큰 글자(24px 또는 19px 굵게) 3:1, 비텍스트 UI 3:1 — 2절 토큰 사용 시 충족 |
| 포커스 | 모든 대화형 요소에 보이는 포커스(3px `focus` + 2px 간격), 포커스가 고정 헤더·하단 탭에 가려지지 않음(2.4.11) |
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
- 성격: **차분함, 따뜻함, 절제**. "잘 정리된 교육 노트를 넘기는 소리". 보상감은 작고 부드럽게(축하 팡파르·잭팟 소리 아님).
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
6. 큐마다 효과음 후보 3개, 배경음악 후보 2개를 만들고(Pay as you go 10,000 크레딧 예산, 도메인 `OQ-16`), 프롬프트를 바꾸면 `cues.yaml`에 변경 이유를 남긴다.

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
| 카드 넘김 | 진행 점 갱신, 새 카드 | 200ms 이동(줄이기: 투명도) | `sfx.card.reveal` |
| 선택 확정 | 테두리·체크·"선택함" | 120ms | `sfx.decision.select` |
| 도움 되는 판단 피드백 | 시트 제목 "이 선택이 지키는 것" | 시트 200ms | `sfx.feedback.insight` |
| 브레이크포인트 일치 | 문구 "검수 해설과 같은 지점이에요" | 320ms 강조 테두리 | `sfx.breakpoint.found` |
| 교훈 카드 획득 | 카드 + "교훈 카드를 얻었어요" | 200ms | `sfx.lesson.earned` |
| 레이더 갱신 | 레이더 + 표 값 | 320ms | `sfx.radar.update` |

---

## 13. Tailwind 토큰 매핑 (Tailwind v4, `src/index.css`)

~~~css
@import "tailwindcss";

@theme {
  --color-bg: #F6F7F9;
  --color-surface: #FFFFFF;
  --color-surface-muted: #EEF1F4;
  --color-text: #1B2430;
  --color-text-secondary: #4A5565;
  --color-text-muted: #5F6875;
  --color-primary: #1F5F8B;
  --color-primary-hover: #174A6D;
  --color-on-primary: #FFFFFF;
  --color-border: #D5DAE1;
  --color-border-strong: #7A8494;
  --color-focus: #0B5FCC;
  --color-info-bg: #E8F1F8;
  --color-evidence-text: #38506B;
  --color-evidence-bg: #EEF2F7;
  --color-fictional-text: #7A4B00;
  --color-fictional-bg: #FFF3D6;
  --color-success-text: #1E6B45;
  --color-success-bg: #E6F4EC;
  --color-error-text: #B42318;
  --color-error-bg: #FDECEA;

  --color-principle-pa: #1F5F8B;
  --color-principle-qa: #6B4FA3;
  --color-principle-co: #0F6F78;
  --color-principle-la: #7A5200;
  --color-principle-dm: #2F6B3B;
  --color-principle-we: #9B3762;
  --color-principle-cl: #3B57A0;
  --color-principle-pi: #A2401C;
  --color-principle-rc: #556218;
  --color-principle-wp: #4B5563;

  --font-sans: "Pretendard Variable", Pretendard, -apple-system, "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", system-ui, sans-serif;
  --text-caption: 0.8125rem;  --text-caption--line-height: 1.5;
  --text-small: 0.875rem;     --text-small--line-height: 1.55;
  --text-body: 1rem;          --text-body--line-height: 1.65;
  --text-lead: 1.125rem;      --text-lead--line-height: 1.6;
  --text-title: 1.25rem;      --text-title--line-height: 1.4;
  --text-headline: 1.5rem;    --text-headline--line-height: 1.35;
  --text-display: 1.875rem;   --text-display--line-height: 1.3;

  --radius-chip: 999px;
  --radius-button: 12px;
  --radius-card: 16px;
  --radius-sheet: 20px;
  --shadow-card: 0 1px 2px rgb(27 36 48 / 0.06), 0 2px 8px rgb(27 36 48 / 0.06);
  --ease-standard: cubic-bezier(0.2, 0, 0, 1);
}

html { word-break: keep-all; overflow-wrap: anywhere; }
:focus-visible { outline: 3px solid var(--color-focus); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 1ms !important; transition-duration: 1ms !important; }
}
[data-contrast="high"] { --color-text: #000000; --color-text-secondary: #1B2430; --color-text-muted: #1B2430; --color-border: #1B2430; --color-border-strong: #1B2430; }
~~~

- 사용 예: `bg-surface text-text rounded-card shadow-card`, `bg-primary text-on-primary hover:bg-primary-hover`, `text-body`, `bg-principle-pa`.
- 브레이크포인트는 Tailwind 기본값(sm 640, md 768, lg 1024, xl 1280)을 그대로 쓴다.
- 임의 색 값(`bg-[#...]`) 금지. 새 색이 필요하면 이 문서에 토큰과 명암비를 먼저 추가한다.

---

## 14. 변경 이력

| 버전 | 날짜 | 변경 |
|---|---|---|
| v0.1 | 2026-12-16 | 최초 작성: 톤, 색 토큰(명암비 계산), 타이포그래피, 간격·브레이크포인트, 아이콘, 움직임, 핵심 컴포넌트, 접근성(WCAG 2.2 AA), 문구 규칙, 사운드 디자인(ElevenLabs 프롬프트·라우드니스·금지어·청취 검수), Tailwind v4 토큰 |
| v0.2 | 2026-12-16 | 10.4절 부상 사건 예시에 2016-07-25 추가, 10.2절·11.4절에 Pay as you go(무료 등급 조건) 출처 표기와 후보 수 반영 |
