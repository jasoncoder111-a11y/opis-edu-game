# 3. 아키텍처 — opis-edu-game

| 항목 | 값 |
|---|---|
| 문서 ID | DOC-3 (`docs/3-architecture.md`) |
| 버전 / 상태 | v0.6 · 홈 화면 설치 결정(7.2절) 추가 · v0.5: 작업 5~9(전처리 기반·스키마, 인벤토리, CP-01~CP-03) 반영(2026-12-16) |
| 선행 문서 | `docs/1-domain-definition.md` v0.7(이하 "도메인"), `docs/2-prd.md` v0.6(이하 "PRD"), `CLAUDE.md` |
| 후속 문서 | `docs/4-style-guide.md`, `docs/5-plan.md` |
| 독자 | Claude Code(`/develop-feature`), 기획 검토자(사용자), 교차검증 담당(기획 어시스턴트) |

> **읽는 법**
> - 이 문서는 "어디에 무엇을 두고, 데이터가 어떻게 흐르는가"의 정본이다. 저장소 구조가 `CLAUDE.md` 2장과 다르면 이 문서와 `CLAUDE.md`를 함께 고친다.
> - 표시: **[결정]** 사용자 결정 또는 이 문서에서 확정한 설계, **[기본값 적용, 변경 가능]** 기획 단계에서 정한 기본값(사용자가 바꿀 수 있음), **[가정]** 확인되지 않은 전제, **[검증]** 출처 확인됨.
> - 요구사항 ID는 PRD(`FR-`, `NFR-`, `CP-`, `AI-`, `SCR-`), 도메인 ID는 도메인(`ENT-`, `VO-`, `BR-`, `FM-`)을 그대로 인용한다.

---

## 1. 아키텍처 원칙

| # | 원칙 | 근거 |
|---|---|---|
| A1 | **AI Studio Build 단일 패키지**: 루트 `package.json` 하나, `server.ts`(Express, 포트 3000, 0.0.0.0), `src/`(React+Vite+Tailwind), `metadata.json`. `frontend/`·`backend/` 분리 없음 | `CLAUDE.md` 2장, `NFR-13` |
| A2 | **런타임은 정적 데이터만**: 앱은 `public/data/*.json`과 `public/audio/*`만 읽는다. 런타임에 PDF 파싱·OPIS 접속·Gemini·ElevenLabs 호출 없음(MVP) | `BR-21`, `BR-30`, `BR-45` |
| A3 | **무거운 일은 로컬에서**: 데이터 전처리(Python)와 소리 생성(Python)은 사용자 PC에서 실행하고 결과만 커밋 | `BR-30`, `CP-01`~`CP-10` |
| A4 | **근거 없는 사실은 빌드 실패**: 모든 사실 문장은 원문 인용·쪽으로 자동 검증하고, 승인 기록이 없으면 릴리스하지 않음 | `BR-01`~`BR-03`, `BR-33`, `BR-40`, `NFR-08` |
| A5 | **플레이어 데이터는 기기에만**: 로그인·서버 저장·추적 없음 | `BR-36`, `NFR-06` |
| A6 | **게임 규칙은 순수 함수**: `src/game/`은 React·브라우저 API에 의존하지 않아 90% 커버리지로 검증 | `NFR-10` |
| A7 | **스키마가 계약**: `shared/schemas/*.schema.json`(JSON Schema 2020-12)이 Python 생성기와 TS 앱 사이의 유일한 계약 | `NFR-11` |

---

## 2. 런타임 구조

~~~mermaid
flowchart LR
    subgraph Local[사용자 PC - 로컬 전용]
      SRC[(data-src/opis<br/>CSV·PDF·HWP)] --> PRE[scripts/preprocess<br/>Python CP-01~CP-09]
      CON[(content/<br/>시나리오·검수 기록)] --> PRE
      CUE[(content/audio/cues.yaml)] --> AUD[scripts/audio<br/>Python CP-10]
      AUD -- HTTPS, 로컬 키 --> EL[ElevenLabs API]
      PRE -. 선택: 초안 .-> GM[Gemini API]
      PRE --> PD[(public/data/*.json)]
      AUD --> PA[(public/audio/*)]
    end
    PD -- git push --> GH[(GitHub 공개 저장소)]
    PA -- git push --> GH
    GH <-- Import / Sync --> AIS[AI Studio Build]
    AIS -- 배포 --> CR
    subgraph CR[Cloud Run - server.ts]
      EX[Express: 정적 서빙 + SPA fallback<br/>보안 헤더 + /api/health]
    end
    subgraph BR[브라우저 - 모바일/데스크톱]
      UI[React 화면] --> GAME[src/game 순수 로직]
      UI --> AUDP[src/lib/audio 재생]
      UI --> ST[(localStorage<br/>진행도·설정)]
    end
    BR -- GET 정적 파일 --> EX
~~~

- 서버의 역할(MVP): 빌드 결과 `dist/` 정적 서빙, SPA fallback, 보안 헤더(11절), `GET /api/health`. 그 외 API 없음. `server/`에는 서버 보조 모듈(보안 헤더, 캐시 정책)만 둔다. Gemini 설명 API(`FR-26`)는 Later.
- AI Studio Build 관련 사실 [검증: https://ai.google.dev/gemini-api/docs/aistudio-build-mode (2026-10-26 갱신본), 2026-12-16 확인]: React 클라이언트 + Node.js 서버 런타임, npm 패키지, Settings의 Secrets(서버 측, `GEMINI_API_KEY` 자동 설정), Cloud Run 배포, Build 모드 프롬프트 입력창 `+`(Add files) 메뉴의 Import from GitHub, Settings의 GitHub 탭에서 양방향 동기화·충돌 해결. 첫 동기화의 Force push는 공식 문서에 없고 실사용 관찰이다 [가정](`CLAUDE.md` 6장). 파일 수·바이너리 제약은 12.4절.
- AI Studio가 관리하는 형태(`metadata.json`, `vite.config.ts`의 `DISABLE_HMR` 처리, `server.ts`의 포트·정적 서빙)는 바꾸지 않는다. 첫 Import 뒤 실제 형태를 확인해 이 문서를 고친다(12절, `docs/5-plan.md` 작업 1).

---

## 3. 저장소 구조 [결정]

~~~text
opis-edu-game/
├── CLAUDE.md · README.md · package.json · package-lock.json · metadata.json · index.html
├── vite.config.ts · tsconfig.json · vitest.config.ts · playwright.config.ts · server.ts
├── .env.example · .gitignore
├── src/                          # React 클라이언트
│   ├── main.tsx · App.tsx · index.css     # index.css = Tailwind v4 @theme 토큰(스타일 가이드 13절)
│   ├── app/                      # 라우터, 앱 셸(하단 탭·상단 바), 전역 Provider
│   ├── features/                 # 화면 단위: onboarding, home, play(briefing·timeline·decision·breakpoint·reveal·result),
│   │                             #   collection, principles, archive, courses, settings, about
│   ├── components/               # 공용 UI: Card, Sheet, Badge, PrincipleBadge, RadarChart, SourceLink, FictionalBadge …
│   ├── game/                     # 순수 로직: scenarioMachine, scoring, mastery, dailyPick, breakpointJudge, courseUnlock
│   ├── data/                     # 정적 JSON 로더·캐시, 로딩 상태
│   └── lib/
│       ├── storage/              # 기기 내 저장(스키마 버전, 마이그레이션, 내보내기·가져오기)
│       └── audio/                # 소리 재생(9절)
├── server/                       # app.ts(API·정적 서빙), start.ts(listen·Vite 연결), securityHeaders.ts, staticCache.ts (server.ts가 사용)
├── shared/
│   ├── types/                    # ENT 대응 TS 타입(스키마에서 생성 또는 수기 + 일치 테스트)
│   └── schemas/                  # JSON Schema 정본 (Python·TS 공용)
├── public/
│   ├── data/                     # CP-09 산출 정적 JSON (커밋)
│   ├── audio/                    # CP-10 산출: sfx/*.mp3, bgm/*.mp3, manifest.json, NOTICE.md (커밋)
│   └── fonts/                    # Pretendard·마루 부리·IBM Plex Mono(자체 호스팅, OFL)
├── content/                      # 사람이 검수하는 콘텐츠 소스 (커밋)
│   ├── scenarios/<scenarioId>.yaml
│   ├── reviews/<scenarioId>.review.yaml   # ReviewRecord(ENT-13) 목록
│   ├── audio/cues.yaml           # 오디오 큐·프롬프트(ENT-20)
│   ├── audio/reviews.yaml        # 소리 자산 검수 기록(BR-44)
│   ├── exclusions.yaml           # ExclusionRecord(ENT-19)
│   ├── aliases.yaml              # 발전소 명칭 별칭 + 근거(BR-08)
│   ├── game-tiers.yaml           # 속성 게임 적용 등급(VO-14)
│   ├── glossary.yaml · courses.yaml
├── data-src/                     # 정본 CSV(커밋). opis/reports/는 opis-edu-data 저장소 로컬 링크(커밋 안 함, BR-41·PQ-11) — data-src/README.md
│   └── opis/opis_30yrs_list.csv · opis/plants_opis_2026-12-16.csv(작업 8) · opis/SHA256SUMS·INVENTORY.md(작업 6) · opis/reports/<원인 폴더 6개>/*.pdf|*.hwp
├── scripts/
│   ├── __init__.py
│   ├── check-dist-secrets.ts     # dist/ 키 패턴 검사(Node, `npm run check:dist`, 작업 3)
│   ├── preprocess/               # Python 패키지: CP-01~CP-09 (로컬 전용)
│   │   ├── requirements.txt · cli.py · paths.py · jsonio.py · schemas.py · opiscsv.py · inventory.py
│   │   ├── normalize.py · plants.py · principles.py · exclusions.py
│   │   ├── extract.py · verify.py · review.py · release.py · draft_gemini.py(선택)
│   │   └── tests/                # pytest
│   ├── audio/                    # Python 패키지: CP-10 (로컬 전용, ElevenLabs)
│   │   ├── requirements.txt · cli.py · elevenlabs_client.py · postprocess.py · checks.py · manifest.py
│   │   └── tests/
│   └── pilot/                    # 파일럿 집계(Python): aggregate.py, tests/
├── tests/                        # Vitest: unit/, integration/, contract/(public/data 스키마 검증), fixtures/(가상 시나리오, BR-01)
├── e2e/                          # Playwright: 모바일·데스크톱 프로젝트, helpers/a11y.ts(axe)
├── docs/                         # 1-domain-definition, 2-prd, 3-architecture, 4-style-guide, 5-plan, ref-khnp-safety-culture-model
└── .claude/                      # agents, skills, CHANGES.md
~~~

- Python 의존성 파일은 **루트가 아니라** `scripts/preprocess/requirements.txt`, `scripts/audio/requirements.txt`에 둔다. 루트에 `requirements.txt`·`pyproject.toml`이 있으면 빌드 도구가 앱을 Python 앱으로 오인할 수 있기 때문이다 [가정, 예방 조치].
- `data-src/opis/plants_opis_2026-12-16.csv`는 도메인 부록 A 표(OPIS 원전운전현황 확인값)를 그대로 옮긴 것이며 값을 바꾸지 않는다(`FM-20`~`FM-27`).
- 쪽별 텍스트 캐시(`scripts/preprocess/.cache/`)와 소리 원본(`scripts/audio/.raw/`)은 커밋하지 않는다 [기본값 적용, 변경 가능].
- **파일 수 예산**: AI Studio 가져오기는 파일 1,000개까지만 받는다는 보고가 있다(12.4절). 원천 PDF·HWP 396개를 별도 저장소 `opis-edu-data`로 옮겨(PRD `PQ-11`, 2026-12-16) 추적 파일은 58개다(작업 3 기준, 2026-12-16). 알파벳 순서상 `data-src/`가 `src/`·`server.ts`·`vite.config.ts`보다 앞이므로, 개발 완료 후 원복할 때 합계가 1,000개를 넘지 않는지 다시 확인한다.

---

## 4. 정적 JSON 스키마 (`public/data/`)

### 4.1 공통 규칙
- 모든 파일은 UTF-8 JSON, 최상위에 `schemaVersion`(정수)과 `contentVersion`(예: `2026.12.16-1`)을 둔다. 스키마 정본은 `shared/schemas/<파일명>.schema.json`.
- Python 생성기(`release.py`)는 쓰기 전에 `jsonschema`로 검증하고, Vitest 계약 테스트(`tests/contract/`)는 커밋된 파일을 같은 스키마로 다시 검증한다(`NFR-11`).
- 날짜·시각은 KST 기준 ISO 문자열(형식 예: `YYYY-MM-DDTHH:mm+09:00`), OPIS 원래 값은 바꾸지 않는다(도메인 `ASM-01`).
- 안정 ID(`BR-05`):
  - `incidentId` = `INC-YYYYMMDD-HHMM-<unitId>` (`FM-01`). 같은 값이 겹치면 제목 사전순으로 `-b`, `-c`를 붙인다.
  - `unitId` = 영문 OPIS 이름 소문자·하이픈(예: `hanbit-5`, `shin-kori-1`, `saeul-1`).
  - `scenarioId` = `SCN-<incidentId에서 INC- 뺀 값>`, `lessonId` = `LSN-<scenarioId 뒷부분>-<n>`, `decisionPointId` = `<scenarioId>-DP<n>`, `choiceId` = `<decisionPointId>-C<n>`, 타임라인 카드 = `<scenarioId>-T<n>`.
- 제외 사건(`ENT-19`)의 ID는 `manifest.json`의 `excludedIncidentIds`에만 나오고 다른 파일에는 나오지 않는다. 단, 사망사고 사건은 제목 등 어떤 정보도 앱에 보이지 않게 ID만 남긴다(`BR-12`).

### 4.2 파일 목록과 엔터티 대응

| 파일 | 내용 | 엔터티·필드 매핑 | 로딩 | 크기 예산 [기본값 적용, 변경 가능] |
|---|---|---|---|---|
| `manifest.json` | 데이터셋 릴리스 정보 | `ENT-17` DatasetRelease: contentVersion, builtAt, sourceSnapshotDate, masterSetId, counts{incidents, scenarios, lessons, glossary}, excludedIncidentIds[], files[{path, sha256, bytes}], sources[{label, url}] | 앱 시작 | 5KB |
| `incidents.json` | 아카이브용 사건 목록(제외 반영) | `ENT-03` + `FM-01`~`FM-14`: incidentId, eventDateTime, facilityLabel(원문), unitIds[], isMultiUnit, plantStateAtEvent(`VO-03`), title(원문, 엔터티 디코딩, "(조사중)" 접두어는 status로 분리), reactorPowerPct(값 없으면 null), generatorOutputMWe(값 없으면 null), systemSide(`VO-04`), causeCategory(`VO-05`), tripType(`VO-06`), grade(`VO-07`), status(`CONFIRMED`/`UNDER_INVESTIGATION`), sourceRef{listUrl, eventDate, facilityLabel, title(OPIS 표시 제목), detailPopupId?}(`FM-12`), hasSourceDocument(CSV 완료·완료(HWP)), sourceDocumentFormat(`pdf`/`hwp`/null), scenarioId?. **작업 11·13 전에는 `scripts/preprocess/.cache/incidents.draft.json`(초안, 커밋 안 함)에만 쓴다** | 아카이브 진입 시 | 120KB gzip |
| `plants.json` | 발전소·호기 | source{label, url, verifiedAt} / `ENT-01` siteId, nameKo, nameEn, aliases[{aliasKo, evidence}] / `ENT-02` unitId, siteId, unitNo, nameKo, nameEn, reactorType(`VO-01`), grossMWe, netMWe, supplier, constructionStart, commercialOperation, shutdownDate(빈 칸·"-"은 null), operatingStatus(`VO-02`), verifiedAt, aliases[{aliasKo, evidence}](옛 호기명). evidence.kind = `OPIS_LIST_ROW`(정본 CSV 행)·`REPORT_PAGE`·`PUBLIC_URL` | 앱 시작 | 10KB |
| `principles.json` | 한수원 10원칙·40속성 + 게임 등급 | `ENT-07` principleCode(`VO-10`), principleNo, statementKo, labelEn(원문의 영문 원칙명 — 원문에 한국어 원칙명이 없어 nameKo는 두지 않음), attributeCodes[] / `ENT-18` attributeCode(`VO-11`), principleCode, labelKo(대괄호 뺀 속성명), statementKo, gameTier(`VO-14`). source = "사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반" | 앱 시작 | 15KB |
| `scenarios/index.json` | 시나리오 목록(가벼운 정보) | `ENT-10` 일부: scenarioId, incidentId, titleKo, difficulty, role(운전원/정비원), principleCodes[], estMinutes, courseIds[] | 앱 시작 | 10KB |
| `scenarios/<scenarioId>.json` | 시나리오 본문 | `ENT-10` + 브리핑(`FR-02`), timeline[{cardId, textKo, evidence{page, quote}, glossaryIds[]}], decisionPoints[`ENT-11`{decisionPointId, promptKo, contextFacts[{textKo, evidence}], choices[`ENT-12`{choiceId, textKo, isFictional, attributeEffects[{attributeCode, delta}], practiceTags[](`VO-12`), feedbackKo}]}], breakpoint{validCardIds[], validPrincipleCodes[], validAttributeCodes[], explanationKo, evidence[]}(`FR-05`), reveal{summaryKo[{textKo, evidence}], causeCategory, tripType, grade, sourceRef}(`FR-06`), links[`ENT-08`{principleCode, attributeCode, rationaleKo, evidence}], lessonIds[], reviewSummary{selfCheckedAt, crossCheckedAt} | 플레이 시작 시 | 파일당 50KB |
| `lessons.json` | 교훈 카드 전체(도감 실루엣용) | `ENT-09` lessonId, scenarioId, incidentId, principleCodes[], attributeCodes[], titleKo, textKo, evidenceRefs[{page, quote}] | 도감 진입 시 | 60KB gzip |
| `glossary.json` | 용어 풀이 | id(`TERM-xxx`), termKo, definitionKo, sourceKind(`REPORT_QUOTE`/`GENERAL`), source{scenarioId?, page?, url?} | 앱 시작(지연 가능) | 20KB |
| `courses.json` | 코스 | id(`CRS-01`…), titleKo, descriptionKo, scenarioIds[](순서), unlockRule(`SEQUENTIAL`) | 앱 시작 | 3KB |

초기 로딩 합계 = manifest + plants + principles + scenarios/index + glossary + courses ≈ 65KB(비압축 상한 기준) → `NFR-04`(300KB gzip) 안.

### 4.3 시나리오 소스(`content/scenarios/<scenarioId>.yaml`)
- 4.2의 시나리오 본문 구조에 작성 메타데이터를 더한다: `incidentId`, `sourceDocument`(`data-src/opis/reports/...` 상대 경로, `FM-13`), `authoring{author: "claude-code", draftTool: none|gemini, model?, promptVersion?, createdAt}`(`AI-04`), `status`(`VO-08`).
- 모든 사실 문장(타임라인 카드, contextFacts, reveal.summary, links, lessons)은 `evidence: {page: N, quote: "원문 그대로"}` 필수. 선택지·피드백처럼 사실이 아닌 교육 문장은 evidence 대신 `isFictional` 또는 `kind: pedagogy` 표시.
- `content/reviews/<scenarioId>.review.yaml`: ReviewRecord(`ENT-13`) 목록 — reviewId, gate(`VO-09`), reviewerRole(`VO-15`), reviewer, decision(`APPROVED`/`REJECTED`/`CHANGES_REQUESTED`), note, reviewedAt, selfCheckReportRef(`AUTHOR_SELF_CHECK`일 때 검증 리포트 경로), contentHash(검수 대상 YAML의 sha256 — 승인 뒤 내용이 바뀌면 승인 무효).
- `content/exclusions.yaml`: `[{incidentKey: {date, facilityLabel, title}, reason: FATALITY, evidence: {file, pages, quote}, decidedBy, decidedAt, note}]`. 2026-12-16 확정 4건(도메인 `OQ-14`)을 작업 11에서 옮긴다.

---

## 5. 전처리 파이프라인 (Python, `scripts/preprocess/`) [결정: 도메인 `OQ-12`]

### 5.1 실행 환경
- Python 3.11 이상, 의존성: `pyyaml`, `jsonschema`, `pypdf`, `pytest`, `pytest-cov`. 선택: `google-genai`(Gemini 초안, `requirements-draft.txt`).
- PDF 텍스트 추출 [기본값 적용, 변경 가능]: 1순위 poppler `pdftotext -layout`(시스템 도구, subprocess 호출), 2순위 `pypdf`. 사용자 PC에 둘 다 있음을 확인했다(2026-12-16, `/opt/homebrew/bin/pdftotext`, pypdf 6.7.5). 기존 opis-assets 코드가 쓰는 PyMuPDF는 AGPL 라이선스라 공개 저장소 의존성에서 뺀다.
- 하위 명령(작업 5·6): `build`(CP-03 → CP-02 → CP-01, 출력 `public/data/principles.json`·`plants.json`, 사건 초안 `.cache/incidents.draft.json`, 분포 `.cache/reports/normalize.json`), `inventory`(CSV ↔ 보고서 대조, `data-src/opis/INVENTORY.md`·`SHA256SUMS`·`.cache/reports/inventory.json`, 보고서 링크 필요), `checksums --verify`, `extract`(작업 10, CP-05), `verify [scenarioId…]`(작업 12, CP-07 — `npm run data:verify -- <scenarioId>`), `release [--out]`(작업 13, CP-08·CP-09 — `npm run data:release`). `build`는 작업 11부터 CP-04 제외를 사건 초안에 반영한다. 종료 코드: 0 성공, 1 검사 실패, 2 입력 없음(원인·해결 안내 출력). `contentVersion`은 실행 날짜가 아닌 고정값(`scripts/preprocess/paths.py`)이라 같은 입력이면 같은 바이트가 나온다.
- npm 연결: `npm run data:build` = `python3 -m scripts.preprocess.cli build`, `npm run data:verify` = `python3 -m scripts.preprocess.cli verify`, `npm run test:py` = `python3 -m pytest scripts --cov=scripts --cov-fail-under=90`. Python 테스트는 `npm test`(Vitest)와 따로 돈다.
- AI Studio·Cloud Run에서는 Python을 실행하지 않는다. 결과 JSON만 커밋돼 있으면 된다.

### 5.2 단계

| 단계 | 모듈 | 입력 → 출력 | 검사(실패 시 빌드 중단) |
|---|---|---|---|
| CP-01 정규화 | `normalize.py` | `data-src/opis/opis_30yrs_list.csv` → 사건 레코드 | 472행 모두 파싱, HTML 엔터티 디코딩, 열 값이 `VO-03`~`VO-07` 허용값 안, incidentId 유일 |
| CP-02 호기 | `plants.py` | `data-src/opis/plants_opis_2026-12-16.csv` + `content/aliases.yaml` → `plants.json`, 사건 unitIds | 모든 "시설" 값이 호기에 매칭, "외 N개 호기"는 대표 호기+isMultiUnit(`BR-07`), 별칭마다 근거(`BR-08`, `OQ-07`) |
| CP-03 원칙·속성 | `principles.py` | `docs/ref-khnp-safety-culture-model.md` + `content/game-tiers.yaml` → `principles.json` | 10원칙·40속성, 원문과 글자 단위 일치(`BR-38`), 40개 모두 등급 지정 |
| CP-04 제외 | `exclusions.py` | 사건 레코드 + `content/exclusions.yaml` → 제외 반영 | 제외 4건이 어떤 출력에도 없음, 제목 키워드(사망·인명·안전사고 등) 후보 중 결정 안 된 것 있으면 실패 |
| CP-05 텍스트 추출 | `extract.py` | `data-src/opis/reports/**.pdf` → `scripts/preprocess/.cache/pages/<incidentId>.json`({page, text}[]) + 추출 품질 리포트 | 쪽 번호 보존, 쪽당 글자 수로 스캔본 판별(MVP 제외, `PQ-04`), HWP 3건은 목록만(`BR-37`) |
| CP-06 초안(선택) | `draft_gemini.py` | 쪽별 텍스트 + CSV 행 → `content/scenarios/*.yaml` 초안(`status: DRAFT`) | `AI-01`~`AI-04`, `AI-09`. 키 없으면 건너뜀 |
| CP-07 근거 검증 | `verify.py` | 시나리오 YAML + 쪽별 텍스트 + 사건 레코드 → `scripts/preprocess/.cache/reports/<scenarioId>.verify.json` | 5.3절 |
| CP-08 검수 게이트 | `review.py` | 시나리오 + `content/reviews/*.review.yaml` → 승인 여부 | `AUTHOR_SELF_CHECK` 통과 + `CROSS_CHECK_APPROVER` `APPROVED`, contentHash 일치(`BR-40`) |
| CP-09 릴리스 | `release.py` | 승인 항목 → `public/data/*.json` | 4.2절 스키마, 크기 예산, sha256, 미승인 0건(`BR-33`) |

### 5.3 근거 검증기(CP-07) 규칙
1. **인용 존재**: `quote`를 NFKC 정규화·공백 제거·줄바꿈 하이픈 제거한 뒤, 같은 방식으로 정규화한 `page` 텍스트에 부분 문자열로 있어야 한다. 길이 8~200자.
2. **숫자·날짜 일치**: 사실 문장(`textKo`)에 나온 숫자·날짜·시각·퍼센트는 그 문장의 quote 또는 CSV 행에 같은 값으로 있어야 한다.
3. **호기·고유명사**: 문장에 나온 발전소·호기명은 `plants.json` 이름·별칭 중 하나이고 해당 사건 호기와 같아야 한다.
4. **코드 유효성**: 원칙·속성 코드는 `principles.json`에 있고, 화면 문구로 속성명을 쓰면 원문과 같아야 한다(`BR-38`). `ORGANIZATIONAL` 속성은 attributeEffects에 쓸 수 없다(`BR-39`).
5. **사건 자격**: 제외 사건 아님(`BR-12`), 원문 있음(`BR-37`), 조사중·평가예정 아님(`BR-06`).
6. **표현 규칙**: 금지 표현 목록(`docs/4-style-guide.md` 10절)과 실명 개인 패턴 검사(`BR-10`, `BR-11`). 가상 선택지는 `isFictional: true`(`BR-13`).
7. 리포트는 규칙별 통과·실패와 실패 문장 위치를 담는다. Claude Code 자체점검과 기획 어시스턴트 교차검증은 이 리포트와 원문 PDF를 함께 본다.

### 5.4 기존 opis-assets 자산 재사용
- 참고·이식: 호기명 정규화 아이디어(`resolve_plant_group` 등), 보고서 섹션 구분 아이디어(`extract_pdf_sections`). 코드는 새로 작성하고 테스트로 검증한다.
- 쓰지 않음: `opis_knowledge.db`·JSONL의 AI 생성 요약·QA·훈련 시나리오(`BR-03`, `ASM-04`), GCS 동기화 코드, `opis_config`(버킷 이름 등). 키 파일은 복사 금지(`BR-34`).

---

## 6. 상태 관리와 기기 내 저장

### 6.1 상태 계층
| 계층 | 위치 | 방식 |
|---|---|---|
| 정적 콘텐츠 | `src/data/` | `fetch` + 메모리 캐시(모듈 단위 Map). 시나리오 파일은 플레이 시작 시 한 번 받아 끝까지 메모리에 둔다(`NFR-09`) |
| 플레이 진행(한 판) | `src/game/scenarioMachine.ts` | 순수 상태기계 `reduce(state, event) → state`. 단계: `BRIEFING → TIMELINE → DECISION(n) → BREAKPOINT → REVEAL → RESULT`. React에서는 `useReducer`로 감싼다 |
| 앱 전역(진행도·설정) | `src/app/ProgressProvider.tsx` | React Context + reducer. 변경 시 `src/lib/storage`로 저장(디바운스 300ms) |
외부 상태 라이브러리는 쓰지 않는다 [기본값 적용, 변경 가능].

### 6.2 저장 스키마 [기본값 적용, 변경 가능]
- 저장소: localStorage 단일 키 `opis-edu-game:v1`(`FR-30`, `BR-36`). 예상 크기는 수십 KB라 충분하다. 1MB를 넘으면 IndexedDB 전환을 검토한다.
- 구조:
~~~json
{
  "schemaVersion": 1,
  "player": { "localPlayerId": "uuid", "createdAt": "ISO", "role": "operator|maintenance" },
  "settings": { "fontScale": 1, "reducedMotion": "system|on|off", "highContrast": false,
                "sound": { "enabled": true, "sfxVolume": 0.6, "bgmVolume": 0.3 }, "onboardingDone": true },
  "sessions": [ { "sessionId": "uuid", "scenarioId": "SCN-…", "contentVersion": "…", "startedAt": "ISO",
                  "completedAt": "ISO|null", "choicesMade": [ { "decisionPointId": "…", "choiceId": "…" } ],
                  "breakpoint": { "cardId": "…", "principleCode": "PA", "attributeCode": "PA2|null", "matched": true },
                  "sourceLinkOpened": false } ],
  "lessons": { "LSN-…": { "earnedAt": "ISO", "count": 1 } },
  "mastery": { "PA": { "attributeScores": { "PA1": 3 }, "score": 3, "updatedAt": "ISO" } },
  "pilot": { "visitDays": [ "2026-12-16" ] }
}
~~~
- 대응 엔터티: player=`ENT-14`, sessions=`ENT-15`, mastery=`ENT-16`. contentVersion 저장(`BR-31`).
- 마이그레이션: `migrations[n]: (v_n) → v_n+1` 순수 함수 배열. 읽은 값이 스키마 검증에 실패하면 원본을 `opis-edu-game:corrupt-<시각>` 키로 보관하고 새로 시작하며 사용자에게 알린다.
- 내보내기·가져오기(`FR-31`): 위 JSON 그대로 `opis-edu-game-progress-YYYYMMDD.json` 파일로 저장. 가져오기는 스키마 검증 → 마이그레이션 → 덮어쓰기 확인 대화상자. 파일럿 지표(KPI-01·03·04)는 이 파일을 `scripts/pilot/aggregate.py`로 집계한다. 개인 식별 정보는 없다(무작위 ID만, `NFR-06`).
- 숙련도 계산(`src/game/mastery.ts`): 속성 점수 = 선택지 attributeEffects 합(속성당 0~10으로 자름), 원칙 점수 = 소속 `CORE`·`SUPPORTING` 속성 점수 합을 0~100으로 정규화. `ORGANIZATIONAL` 속성은 점수 없이 "알아봄" 표시(`BR-39`, `FR-18`). 같은 교훈 카드 재획득은 count만 증가(`FR-07`).

---

## 7. 라우팅·화면, PWA/오프라인

### 7.1 라우트 (React Router, BrowserRouter + 서버 SPA fallback)
| 경로 | 화면 | 요구사항 |
|---|---|---|
| `/welcome` | 첫 실행 안내(3장 + 소리 설정) | `SCR-01`, `FR-35`, `FR-42` |
| `/` | 홈 | `SCR-02`, `FR-01` |
| `/play/:scenarioId` | 플레이(단계는 상태기계가 관리, URL 쿼리 `?step=`는 표시용) | `SCR-03`~`SCR-08`, `FR-02`~`FR-07`, `FR-43` |
| `/collection`, `/collection/:principleCode` | 도감 | `SCR-09`, `FR-17`, `FR-18` |
| `/principles`, `/principles/:code` | 원칙·속성 소개 | `FR-22` |
| `/archive`, `/archive/:incidentId` | 아카이브 | `SCR-10`, `FR-19` |
| `/courses/:courseId` | 코스 | `FR-20` |
| `/settings`, `/about` | 설정·정보 | `SCR-11`, `FR-30`~`FR-34`, `FR-42` |
- 첫 실행이면 `/welcome`으로 보낸다. 하단 탭: 홈·도감·아카이브·설정. 플레이 중에는 탭 숨김.
- 라우트별 코드 분할(`React.lazy`): 아카이브·도감·레이더 차트는 지연 로딩(`NFR-03`).

### 7.2 PWA/오프라인 결정 [기본값 적용, 변경 가능]
- **MVP에서 웹 앱 매니페스트는 쓰고(`FR-44` 홈 화면 설치, 사용자 결정 2026-12-16), 서비스 워커는 쓰지 않는다.** 이유: AI Studio 미리보기(iframe)와 캐시 충돌 위험, 콘텐츠 갱신 시 오래된 캐시 문제, MVP 요구(`NFR-09`)는 "진행 중 시나리오를 끝까지"뿐이다.
- **매니페스트**: `public/manifest.webmanifest`(`display: standalone`, `start_url`·`scope` `/`, `theme_color` `#2A3D9C`), 아이콘 `public/icons/`(192·512·maskable 512·apple-touch 180). 아이콘은 임시 디자인이며 `python3 -m scripts.pwa.make_icons`(Pillow, 로컬 전용)로 다시 만든다. 서버는 `application/manifest+json`, `Cache-Control: no-cache`로 서빙한다(8절). `index.html`에 `manifest`·`theme-color`·`apple-touch-icon`·`apple-mobile-web-app-capable` 메타를 둔다.
- **서비스 워커 결정**: 설치 가능 조건에 fetch 핸들러가 있는 서비스 워커는 필요 없다고 판단하고 넣지 않는다. 근거: Chrome 설치 기준 변경(데스크톱 Chrome 108, Android Chrome 이후 버전부터 매니페스트 조건만으로 설치 가능; web.dev "What does it take to be installable?"·Chrome for Developers 블로그 "Changes to Chrome's install criteria" 내용) **[미검증: 이 작업 환경에서 해당 사이트 접속이 막혀 직접 확인하지 못했고 기억에 근거함. 배포 URL에서 Android Chrome 메뉴에 "앱 설치"가 뜨는지 사용자가 확인한다]**. iOS Safari는 서비스 워커와 무관하게 "홈 화면에 추가"가 된다. 설치 항목이 "홈 화면에 바로가기 추가"로만 나오면(WebAPK 아님) 대비책으로 **캐시 없이 네트워크로 그대로 통과시키는 최소 서비스 워커**(`/sw.js`, 프로덕션에서만, iframe 안이 아닐 때만 등록, 사전 캐시 없음)를 추가한다. 이 경우 CSP는 `worker-src`가 `script-src 'self'`로 대체되므로 11절 CSP 변경이 필요 없다.
- **CSP**: `manifest-src`는 `default-src 'self'`, `worker-src`는 `script-src 'self'`로 대체되어 11절 CSP를 바꾸지 않는다(E2E에서 콘솔 오류 0건 확인).
- **설치 환경**: 배포된 Cloud Run URL(HTTPS)에서만 설치를 보장한다. AI Studio 미리보기(iframe)는 보장하지 않는다.
- `NFR-09` 충족 방식: 플레이 시작 시 시나리오 JSON 전체를 받아 메모리에 두고, 진행은 네트워크 없이 처리, 저장은 localStorage. 소리 로딩 실패는 무시(`NFR-16`).
- 전체 오프라인 플레이(`FR-24`)는 Next. 그때 `public/data`와 `public/audio`를 contentVersion 단위로 사전 캐시한다.

---

## 8. 서버(`server.ts`)
- 개발: `tsx server.ts` — Vite 미들웨어 모드. 프로덕션: `vite build` 후 `dist/` 정적 서빙 + SPA fallback. 포트 3000, 0.0.0.0(`NFR-13`). `process.env.PORT`가 있으면 그 값을 쓴다(Cloud Run 컨테이너 계약) — AI Studio가 고정값 형태로 바꾸면 그 형태를 유지하고 작업 1에서 기록한다.
- 정적 서빙 루트는 `dist/`만이다. 저장소 루트·`data-src/`·`content/`·`scripts/`를 서빙하지 않는다. `build`·`start`·`postinstall`·`prepare`는 Python을 호출하지 않고 `data-src/`를 읽지 않는다(AI Studio·Cloud Run 빌드 환경에 Python 보장 없음 [가정]).
- `metadata.json`: `name`, `description`, `requestFramePermissions`(빈 배열 — 카메라·마이크 등 Navigator 권한 불필요, 오디오 재생은 권한 대상 아님). 공식 문서가 밝힌 필드는 `requestFramePermissions`뿐이며 나머지는 AI Studio가 만든 형태를 따른다.
- 캐시: `/assets/*`(해시 파일명) `max-age=31536000, immutable`; `/data/*`, `/audio/manifest.json`, `/manifest.webmanifest`, `/index.html` `no-cache`(ETag 재검증); `/audio/**/*.mp3` `max-age=604800`.
- `GET /api/health` → `{ok: true, contentVersion}`. 그 밖의 `/api/*`는 404 JSON.
- 캐시 보충: SPA fallback으로 내보내는 `index.html`은 위 목록에 없지만 새 배포의 해시 파일을 바로 받도록 `no-cache`로 둔다. 규칙에 없는 파일은 express 기본값(`public, max-age=0`)을 유지한다.
- 모듈 구성(작업 3): `server.ts`는 `PORT`(`Number(process.env.PORT) || 3000`)·`HOST`(0.0.0.0)·`NODE_ENV`·`DISABLE_HMR` 값만 정해 `server/start.ts`의 `startServer()`에 넘긴다. `startServer()`가 `server/app.ts`의 `createApp({ production })`(API·보안 헤더)과 `serveDist()`(정적 서빙·캐시·SPA fallback) 또는 Vite 미들웨어를 붙이고 listen한다. 개발·프로덕션 두 경로를 테스트에서 실행하려고 나눴다. AI Studio가 `server.ts`를 다른 형태로 바꾸면 그 형태를 따르고 이 항목을 고친다.
- 테스트: supertest로 헬스, SPA fallback, 캐시 헤더, 보안 헤더(11절), 404를 검증(80%). `server.ts` 자체는 import 즉시 listen하므로 단위 테스트에서 실행하지 않고, 같은 레이어(`{server.ts,server/**}`) 합산으로 80%를 맞춘다.

---

## 9. 소리: 생성 파이프라인과 재생 (`CP-10`, `FR-40`~`FR-43`)

### 9.1 생성 파이프라인 (`scripts/audio/`, Python, 로컬 전용) [기본값 적용, 변경 가능: 언어 Python]
- 같은 Python 도구·테스트 체계를 쓰려고 전처리와 같은 언어로 정했다. 의존성: `requests`, `pyyaml`, `jsonschema`, `python-dotenv`, `pytest`; 시스템 도구 `ffmpeg`(라우드니스 측정·정규화·인코딩).
- 키: `ELEVENLABS_API_KEY`를 로컬 `.env.local`에서만 읽는다. AI Studio Secrets·클라이언트 번들·저장소에 넣지 않는다(`BR-45`, `AI-10`). 로그에 키·요청 헤더를 남기지 않는다.
- 명령: `npm run audio:build -- [--only <cueId>]` = `python3 -m scripts.audio.cli build`. 하위 명령 `generate` → `process` → `check` → `publish`.

| 단계 | 내용 |
|---|---|
| 1. 큐 정의 | `content/audio/cues.yaml`: cueId(`VO-17`), kind(`VO-16`), triggerKo, visualPairKo, prompt, api(`sfx`/`music`), params, target{durationMs, loop, lufs, truePeak, maxBytes}. 금지어 검사(`AI-11`, 스타일 가이드 11.5절) |
| 2. 생성(generate) | 효과음: `POST https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128`, 본문 `{text, model_id: "eleven_text_to_sound_v3", duration_seconds, prompt_influence, loop}`. 배경음악: `POST https://api.elevenlabs.io/v1/music`, 본문 `{prompt, music_length_ms, model_id: "music_v2_5", force_instrumental: true}`. 응답은 오디오 바이트. 큐마다 효과음 후보 3개, 배경음악 후보 2개를 만들어(크레딧 예산, 도메인 `OQ-16`, PRD 8.4절·`AI-13`) `scripts/audio/.raw/<cueId>/<n>.mp3` + 요청 기록 JSON(응답 헤더 `song-id`·`character-cost` 포함) 저장 [검증: https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert, https://elevenlabs.io/docs/api-reference/music/compose, 2026-12-16] |
| 3. 후처리(process) | ffmpeg: 앞뒤 무음 자르기, 페이드(효과음 끝 20~50ms, 배경음악 루프 이음새 교차 페이드), EBU R128 라우드니스 정규화(효과음 -18 LUFS·-3 dBTP, 배경음악 -24 LUFS·-2 dBTP), 인코딩(효과음 MP3 모노 44.1kHz 96kbps, 배경음악 MP3 스테레오 44.1kHz 128kbps) |
| 4. 자동 점검(check) | 길이, 용량(`NFR-16`), 라우드니스·true peak 허용 범위 ±1.5 LU(`NFR-18`), 클리핑, 300ms 넘는 무음, 루프 이음새 진폭 차이. 결과는 `AUTHOR_SELF_CHECK` 기록에 첨부 |
| 5. 검수 | `content/audio/reviews.yaml`에 큐별 후보 선택과 기록: ① `AUTHOR_SELF_CHECK`(Claude Code, 자동 점검·프롬프트 규칙) → ② `CROSS_CHECK_APPROVER`(기획 어시스턴트, 프롬프트·매니페스트·라이선스 메모·`BR-42` 검토) → ③ `OWNER_FINAL` **사용자 청취 검수**(톤, 불쾌감, 경보음 유사성, 루프 자연스러움). ③ 없이 공개 불가(`BR-44`) |
| 6. 공개(publish) | 승인된 후보만 `public/audio/sfx/<cueId>.mp3`, `public/audio/bgm/<cueId>.mp3`로 복사하고 `public/audio/manifest.json` 생성. `public/audio/NOTICE.md`(생성 출처 "elevenlabs.io"·"Eleven Music", 비상업 이용, 재사용 허락 없음) 유지(`BR-46`) |

- 2026-12-16 공식 문서 확인 사항: 효과음 길이 0.5~30초(API 참조), `loop` 옵션, `prompt_influence` 기본 0.3; `eleven_text_to_sound_v2`는 2027-03-01 제거 예정이라 v3를 쓴다(https://elevenlabs.io/docs/capabilities/sound-effects). 음악은 3초~10분(API 참조, 기능 문서는 최대 5분), `prompt`와 `seed`는 함께 쓸 수 없고, `music_v1`은 2027-01-31 제거 예정이라 `music_v2_5`를 쓴다(https://elevenlabs.io/docs/capabilities/music). Music API는 유료 플랜 전용이지만 Pay as you go를 켜면 무료 등급에서도 쓸 수 있다(https://elevenlabs.io/docs/overview/administration/pay-as-you-go FAQ, 2026-12-16 확인). 모델 ID는 실행 시점에 다시 확인한다(`AI-12`).
- 이용 조건 [검증: https://help.elevenlabs.io/hc/en-us/articles/13313564601361, https://elevenlabs.io/music-terms (2026-10-09 갱신)]: 유료 플랜 생성물은 상업적 이용 가능, 무료 플랜은 불가·출처 표기 필요. Music Terms는 Starter~Pro를 "개인 사용 전용"으로 두고, 수익화된 공개 게임("Studio Game")과 음원 라이브러리 배포를 제한한다. 사용자 계정은 Pay as you go이며 기본 플랜은 무료 등급으로 판단된다(PAYG는 별도 플랜이 아님). 무료 등급 생성물은 비상업적 이용만 가능하고 출처 표기가 필요하다. 수익화하지 않는 공개 교육 게임(`ASM-08`)이면 출처 표기 조건으로 쓸 수 있다고 판단했다(도메인 `OQ-16`, PRD 8.4절·`AI-13`).

### 9.2 오디오 매니페스트 (`public/audio/manifest.json`, 스키마 `shared/schemas/audio-manifest.schema.json`)
~~~json
{
  "schemaVersion": 1,
  "audioVersion": "2026.12.16-1",
  "generatedBy": "scripts/audio",
  "cues": [
    {
      "cueId": "sfx.lesson.earned", "kind": "SFX", "file": "/audio/sfx/sfx.lesson.earned.mp3",
      "format": "audio/mpeg", "bytes": 21500, "durationMs": 1400, "loop": false,
      "loudnessLufs": -18.2, "truePeakDbtp": -3.4, "defaultGainDb": 0,
      "provider": "ElevenLabs", "endpoint": "POST /v1/sound-generation", "modelId": "eleven_text_to_sound_v3",
      "params": { "duration_seconds": 1.5, "prompt_influence": 0.4, "loop": false, "output_format": "mp3_44100_128" },
      "prompt": "(content/audio/cues.yaml의 프롬프트 원문)",
      "generatedAt": "2026-12-20T10:00+09:00", "plan": "Pay as you go (기본 플랜: 무료 등급으로 판단)",
      "licenseNote": "비상업적 이용만 가능(무료 등급 조건), 출처 표기 필요: 효과음 elevenlabs.io / 음악 Eleven Music. 재배포·재사용 허락 없음",
      "review": { "selfCheck": "2026-12-20", "crossCheck": "2026-12-20", "ownerListening": "2026-12-21" }
    }
  ]
}
~~~
대응 엔터티: 큐 = `ENT-20` AudioCue, 파일 = `ENT-21` SoundAsset. 값은 예시다.

### 9.3 재생 모듈 (`src/lib/audio/`) [기본값 적용, 변경 가능]
- **결정: Web Audio API 위에 얇은 자체 래퍼**(외부 라이브러리 없음). 이유: (1) `AudioBufferSourceNode.loop`로 배경음악을 끊김 없이 반복(HTML `<audio loop>`은 이음새가 생길 수 있음), (2) 효과음 지연이 짧음, (3) iOS에서 Web Audio는 무음 스위치를 따르는 것으로 알려져 있고 Safari 17+의 `navigator.audioSession.type = "ambient"`로 보강 가능 [가정 — 작업 40에서 실기기 확인], (4) 의존성·번들 크기 최소화. Howler.js는 대안으로 남긴다.
- 구성: `AudioEngine`(AudioContext, master·sfx·bgm GainNode), `loadManifest()`, `unlock()`(첫 사용자 동작에서 `resume()` — 그 전에는 아무 소리도 내지 않음, `NFR-15`), `playSfx(cueId)`, `playBgm(cueId)`(교차 페이드 ≤1초, 한 번에 한 곡만 디코딩해 메모리 제한), `stopBgm()`, `setVolumes({enabled, sfx, bgm})`, `visibilitychange` 시 일시정지·재개.
- 화면 연결: `src/lib/audio/cueMap.ts`가 게임 이벤트(상태기계 전이) → cueId를 매핑. UI는 `useSound()` 훅으로만 접근. 모든 큐는 같은 의미의 화면 표시와 함께 실행(`BR-43`).
- 로딩: 효과음 7개는 `unlock()` 직후 미리 받아 디코딩(합계 ≤250KB), 배경음악은 구간 진입 시 지연 로딩(≤1.2MB/곡). 실패하면 조용히 무시하고 게임은 계속(`NFR-16`).
- 테스트: AudioContext 가짜 객체로 unlock 전 무음, 볼륨·음소거 반영, 교차 페이드 일정, 실패 무시를 단위 테스트(90%). E2E는 소리 설정 UI·저장만 확인(실제 소리는 청취 검수).
- 캐시·PWA: 소리 파일은 `max-age=604800`(8절), 오디오·웹 앱 매니페스트는 `no-cache`. 파일 이름에 audioVersion이 바뀌면 쿼리(`?v=`)를 붙여 갱신. 서비스 워커 사전 캐시는 `FR-24`(Next)에서.

---

## 10. 테스트 전략 (`NFR-10`)

| 레이어 | 대상 | 도구 | 기준 |
|---|---|---|---|
| 게임 로직·데이터·공용 | `src/game/**`, `src/data/**`, `src/lib/**`, `shared/**` | Vitest | 라인 90% |
| 전처리·소리 생성·집계 | `scripts/preprocess/**`, `scripts/audio/**`, `scripts/pilot/**` | pytest + pytest-cov | 라인 90% |
| 데이터 계약 | `public/data/*.json`, `public/audio/manifest.json` | Vitest + ajv(`tests/contract/`) | 모든 파일 스키마 통과, 크기 예산, 제외 사건 부재 |
| 서버 | `server.ts`, `server/**` | Vitest + supertest | 라인 80% |
| UI | `src/components/**`, `src/features/**`, `src/app/**` | Vitest + React Testing Library | 라인 70% |
| E2E | 핵심 흐름 | Playwright: `mobile-chrome`(Pixel 7), `mobile-safari`(iPhone 13, WebKit), `desktop-chrome`(1280×800) + `@axe-core/playwright` | 시나리오 완주, 저장·복원, 내보내기·가져오기, 소리 설정, 접근성 위반 0(serious 이상) |

- 커버리지 임계값은 `vitest.config.ts`의 디렉터리별 `thresholds`와 `pytest --cov-fail-under`로 강제한다. 기준을 낮춰 통과시키지 않는다(`CLAUDE.md` 7장).
- 테스트 데이터: `tests/fixtures/`에 **가상 시나리오 1개**(`SCN-FIXTURE`, 제목에 "[테스트용 가상 사건]" 명시)를 두고 UI·E2E에 쓴다. 실제 사건 사실을 꾸며 넣지 않는다(`BR-01`).
- npm 스크립트: `lint`, `test`, `test:coverage`, `test:e2e`, `test:py`, `data:build`, `data:verify`, `audio:build`, `build`, `dev`, `start`, `check:dist`. `data:build`(작업 5)·`data:verify`(작업 12)·`audio:build`(작업 38)는 구현 전까지 안내 문구만 출력한다.
- 구성(작업 2):
  - `vitest.config.ts` `coverage.thresholds`는 글롭 키로 레이어 기준을 건다: `src/game/**`·`src/data/**`·`src/lib/**`·`shared/**` 각 90%, `{server.ts,server/**}` 합산 80%, `src/components/**`·`src/features/**`·`src/app/**` 각 70%. 맞는 파일이 아직 없는 글롭은 검사하지 않는다. `src/main.tsx`는 진입점이라 제외한다. 일부러 덜 덮인 표본(`src/game`, `src/components`)을 넣어 `test:coverage`가 실패(종료 코드 1)하는 것을 확인했다(2026-12-16).
  - `playwright.config.ts`의 `webServer`는 `npm run build && PORT=4173 npm start`(프로덕션)로 띄운다. CSP가 붙은 상태에서 콘솔 오류(CSP 위반 포함)가 없는지 같이 본다. 포트는 `E2E_PORT`로 바꿀 수 있다. 브라우저 내려받기가 막힌 환경에서는 `PLAYWRIGHT_CHROMIUM_EXECUTABLE`에 설치된 Chromium 경로를 넣어 Chromium 프로젝트만 돌릴 수 있다(로컬 우회, WebKit 대체 수단 없음).
  - 접근성 검사 헬퍼 `e2e/helpers/a11y.ts`(`expectNoSeriousA11yViolations`)는 WCAG 2.0~2.2 A·AA 태그로 axe를 돌려 serious·critical 위반 0건을 확인한다.
  - `npm run test:py`는 `python3 -m pytest scripts --cov=scripts --cov-fail-under=90`. 의존성은 `scripts/preprocess/requirements.txt`(pytest, pytest-cov).
- `dist/` 키 패턴 검사(작업 3): `tests/distSecrets.test.ts`가 `beforeAll`에서 **임시 폴더에** `build` 스크립트와 같은 두 단계(Vite 빌드 + esbuild 서버 번들)를 실행한 뒤 `scripts/check-dist-secrets.ts`의 `findSecrets()`로 검사한다. 저장소의 `dist/`가 오래됐거나 없어도 결과가 같도록(결정적) 매번 새로 빌드한다(골격 기준 1초 안팎). 배포 직전에는 `npm run build && npm run check:dist`로 실제 `dist/`를 검사할 수 있다. 패턴: `AIza`+35자, 단어 경계의 `sk_`+20자 이상, `xi-api-key`, `GEMINI_API_KEY=`, `ELEVENLABS_API_KEY=`. 일치한 값은 출력하지 않는다.

---

## 11. 보안

- **비밀 없음**: 저장소·클라이언트 번들에 키 없음(`BR-23`, `BR-34`, `NFR-07`). MVP 앱은 어떤 키도 필요 없다. `GEMINI_API_KEY`·`ELEVENLABS_API_KEY`는 로컬 스크립트 전용(`.env.local`). `VITE_` 접두사 변수 금지. 빌드 산출물 `dist/`에 키 패턴이 없는지 테스트(작업 3).
- **보안 헤더**(프로덕션, `server/securityHeaders.ts`):
  - `Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; media-src 'self' blob:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests`
  - `frame-ancestors`는 지정하지 않는다 [결정 2026-12-16]. 근거: 작업 1 Import에서 CSP·`frame-ancestors`가 없는 골격이 AI Studio 미리보기(iframe)에 정상 표시됐다(12.3절). 지정하면 미리보기를 막을 수 있고, 미리보기가 어느 모드(개발·프로덕션)로 도는지는 아직 확인하지 못했다.
  - `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`.
  - 개발 서버(Vite HMR)에는 CSP를 적용하지 않는다. 스타일 인라인 차단으로 문제가 생기면 `style-src`에만 `'unsafe-inline'`을 허용하고 이 문서에 기록한다.
- 외부 링크(OPIS 원문, 오류 신고): `target="_blank" rel="noopener noreferrer"`. 서드파티 스크립트·폰트 CDN·분석 도구 없음(`NFR-06`).
- 진행도 가져오기 파일은 신뢰하지 않는 입력: 1MB 상한, JSON 파싱 실패 처리, 스키마 검증, `__proto__` 등 키 거부.
- 공개 저장소 점검: push 전 `aistudio-sync-check` 스킬, `git diff --cached` 검토, 의존성 `npm audit --omit=dev`(high 이상 0).

---

## 12. AI Studio Import·동기화 절차

### 12.1 일상 절차 (`CLAUDE.md` 6장 요약)
1. 작업 전 `git pull`. 2. 로컬에서 `/develop-feature <작업 번호>`. 3. 테스트 통과 후 사용자가 요청하면 커밋·push. 4. AI Studio에서는 작업 전 **Pull Changes**. 5. 충돌은 파일별 diff로 해결. 6. 동기화 점검은 `aistudio-sync-check` 스킬.

### 12.2 첫 "골격 Import" 검증 (`docs/5-plan.md` 작업 1)
목적: AI Studio가 가져오기·첫 Force push 때 저장소를 어떻게 바꾸는지, 그리고 `.claude/`·`docs/`·`content/`·`data-src/`(약 358MiB PDF 포함)·`scripts/`가 살아남는지 확인한다.
0. **Import 전 관문(12.4절)**: (a) 사용자가 `data-src/` 위치를 확인한다(현재 커밋 유지 / 별도 공개 저장소). (b) `git ls-files | wc -l`이 1,000 미만(권장 800 미만)인지 기록한다. (c) 바이너리 기준 목록 `git ls-files -s -- '*.pdf' '*.hwp' '*.mp3' '*.woff2' '*.png'`(blob 해시)를 저장해 둔다.
1. Claude Code가 최소 골격을 만든다: `package.json`(dev/build/start/lint/test 스크립트), `server.ts`(포트 3000, 0.0.0.0, Vite 미들웨어·정적 서빙), `vite.config.ts`(React+Tailwind, `DISABLE_HMR`), `index.html`, `src/main.tsx`·`src/App.tsx`(문구 "opis-edu-game 골격"), `metadata.json`, 테스트 1개.
2. 로컬에서 `npm run dev`·`npm run build`·`npm test` 통과 확인. Import 전 기준 커밋 해시를 기록한다.
3. (사용자) 커밋·push → AI Studio 첫 화면 `+` → **Import from GitHub** → 저장소 선택 → 미리보기에서 화면 확인 → **AI Studio 코드 탭 파일 수·`src/`·`server.ts`·`data-src/` 존재 확인(다르면 Force push 하지 않고 멈춤)** → **Sync to GitHub** → **Force push**.
4. Claude Code가 `git pull` 후 `git diff --stat <기준>..HEAD`와 파일별 diff로 확인: 지워지거나 바뀐 경로, `package.json` 스크립트·의존성 변화, `metadata.json`·`vite.config.ts`·`server.ts` 변화, `.gitignore`·`.env.example` 변화, 대용량 `data-src/` 처리 여부, 0단계 바이너리 blob 해시와 비교(하나라도 바뀌면 손상으로 보고 되돌림), `.gitignore`에 있는 파일이 커밋됐는지.
5. 결과를 이 절(12.3)과 `CLAUDE.md` 2장·6장에 기록한다.
6. 실패 시 대응: Import가 실패하거나 지나치게 느리면 원인 파일을 기록해 보고한다(원천 PDF는 이미 별도 저장소, Git LFS는 쓰지 않음). AI Studio가 `.claude/`·`docs/`를 지우면 Force push 전에 멈추고 보고한다.

### 12.3 확인 결과 기록
| 날짜 | 기준 커밋 | 결과 | 문서 반영 |
|---|---|---|---|
| 2026-12-16 | 골격 병합 커밋(main, 이 표를 넣은 커밋) | Import 전: 추적 파일 40개, 바이너리 0개. 로컬 dev·build·start·test·lint 통과. Node 22, Express 5, Vite 8, React 19, Tailwind 4 | Import 후 결과는 다음 행에 기록 |
| 2026-12-16 | `4de9096`(main, 골격 병합 커밋) | 사용자가 AI Studio Build 첫 화면 `+` → Import from GitHub로 가져왔다(추적 파일 40개, 바이너리 0개). 미리보기(iframe)에 골격 화면("브레이크포인트")이 떴다. 골격 서버는 어떤 모드에서도 CSP·`frame-ancestors`를 보내지 않았다(미리보기가 개발·프로덕션 중 어느 모드로 도는지는 미확인). 사용자는 **Sync to GitHub·Force push를 하지 않았다** — GitHub에 AI Studio 커밋이 없으므로 AI Studio는 아직 저장소를 바꾸지 않았다. 서버는 `Number(process.env.PORT) \|\| 3000`, 0.0.0.0 바인딩, `build`·`start`에 Python·`data-src/` 의존 없음, `postinstall`·`prepare` 스크립트 없음 | Force push 후 비교(바이너리 해시, `git diff --stat 4de9096..HEAD`, 경로 보존)는 AI Studio가 처음 Sync할 때 확인한다. `frame-ancestors`는 계속 지정하지 않는다(11절) |

### 12.4 AI Studio 플랫폼 제약 (2026-12-16 조사)
| 항목 | 내용 | 상태·출처 |
|---|---|---|
| 파일 수 | GitHub 가져오기·Pull은 1,000개까지. 넘는 파일은 알파벳 순서 뒤쪽부터 빠지거나 "삭제됨" 표시. 유료 요금제도 같음. Pull 반복으로 나머지를 받으라는 안내 | [검증: Google 포럼 답변, 공식 문서 없음] discuss.ai.google.dev/t/197040, /t/190554 |
| 파일 크기 | 개별·총 용량 제한은 문서 없음. 358MiB `data-src/`가 가져오기·미리보기·Cloud Run 소스 업로드에 미치는 영향 불명 | [미검증] |
| 바이너리 | AI Studio → GitHub push 때 PNG·JPEG·PDF·WebM·ZIP 손상 보고(2026-01~08). 5월에 한 스레드는 해결 답변, 다른 스레드는 공식 답 없음 | [검증: 사용자 보고] discuss.ai.google.dev/t/143388, /t/117942 |
| `.gitignore` | AI Studio 내보내기가 `.gitignore`를 무시했다는 사용자 보고 1건 | [미검증] /t/117942 |
| 의존성 | Build 모드는 `package.json`으로 의존성을 풀고 lockfile 전용 설치를 강제하지 않는다. 가져오면 미리보기 빌드가 자동 시작된다 | [포럼 답변, 비공식] /t/191696 |
| Node 버전 | 문서 없음 | [미검증] — `package.json` `engines.node`로 명시 권장 |
| Cloud Run | "standard apps running in a Cloud Run container", Starter 등급은 결제 계정 없이 풀스택 앱 2개까지. 빌드·시작 명령·포트 계약은 문서 없음 | [검증] ai.google.dev/gemini-api/docs/aistudio-deploying |
| 비밀 | `GEMINI_API_KEY`는 서버 런타임에 주입, 클라이언트 코드에 포함 안 됨, Settings > Secrets에서 관리. ZIP으로 내려받아 다른 곳에 배포하면 직접 설정 | [검증] aistudio-build-mode 문서 |

- **대응(결정됨 2026-12-16, PRD `PQ-11`)**: 원천 PDF·HWP(396개)를 별도 저장소 `jasoncoder111-a11y/opis-edu-data`로 옮겼다. 앱 저장소에는 `data-src/README.md`·정본 CSV만 둔다. 로컬에서는 그 저장소를 앱 저장소 옆에 내려받고 `data-src/opis/reports/`에 심볼릭 링크로 연결하므로 전처리 경로는 바뀌지 않는다. 개발 완료 후 앱 저장소로 원복한다(도메인 `BR-41`).

---

## 13. 결정·기본값 요약

| 항목 | 결정 | 상태 |
|---|---|---|
| 전처리 언어 | Python(`scripts/preprocess/`), npm 스크립트로 호출 | [결정] 도메인 `OQ-12` |
| PDF 추출 도구 | pdftotext 우선, pypdf 보조, PyMuPDF 미사용 | [기본값 적용, 변경 가능] |
| 쪽별 텍스트 캐시 | 커밋 안 함(재생성) | [기본값 적용, 변경 가능] `PQ-01` |
| 스캔본 PDF | MVP 제외, OCR은 Next | [기본값 적용, 변경 가능] `PQ-04` |
| Gemini 초안 | 로컬 선택 사용 | [기본값 적용, 변경 가능] `PQ-05` |
| 시나리오·코스 수 | 30개·2개 | [기본값 적용, 변경 가능] `PQ-06` |
| 플레이어 역할 | 운전원·정비원 | [기본값 적용, 변경 가능] `PQ-07` |
| 옛 명칭 표시 | 원문 제목 + 현재 호기명 | [기본값 적용, 변경 가능] `PQ-08` |
| 속성 등급·C 제외 | 적용 | [기본값 적용, 변경 가능] `PQ-09`, `OQ-15` |
| 출처 링크 | 목록 URL + 일자·호기·제목 검색 안내 | [기본값 적용, 변경 가능] `OQ-04` |
| 보고서 도면·사진 | MVP 화면에 미사용 | [기본값 적용, 변경 가능] `OQ-05` |
| 기기 내 저장 | localStorage 단일 키, 외부 상태 라이브러리 없음 | [기본값 적용, 변경 가능] |
| PWA | MVP 매니페스트만(`FR-44` 홈 화면 설치), 서비스 워커 없음, 오프라인 `FR-24` Next | [기본값 적용, 변경 가능] |
| 소리 생성 | Python `scripts/audio/`, ElevenLabs 로컬 전용 | [기본값 적용, 변경 가능] |
| 소리 재생 | Web Audio 자체 래퍼 | [기본값 적용, 변경 가능] |
| 소리 기본값 | 전체 켬, 효과음 60%, 배경음악 30%, 첫 동작 전 무음 | [기본값 적용, 변경 가능] |
| `data-src/` 위치 | 정본 CSV만 앱 저장소. PDF·HWP는 별도 저장소 `opis-edu-data`, 로컬 링크, 개발 완료 후 원복(12.4절) | [결정 2026-12-16] PRD `PQ-11` |
| 2016-07-25 한울5 | 부상만 있는 사건으로 유지(제외 안 함). 원문 없음 → 시나리오 불가, 카드·아카이브만(`BR-37`) | [결정] 사용자 확인(2026-12-16), 보고서 PDF 없음, `OQ-14` |

---

## 14. 요구사항 → 모듈 추적표

| 요구사항 | 주 모듈 |
|---|---|
| `FR-01` 홈·오늘의 OE | `src/features/home`, `src/game/dailyPick.ts` |
| `FR-02`~`FR-07`, `FR-09` 플레이 루프·이어하기 | `src/features/play/*`, `src/game/scenarioMachine.ts`, `scoring.ts`, `breakpointJudge.ts`, `mastery.ts` |
| `FR-17`·`FR-18` 도감·레이더 | `src/features/collection`, `src/components/RadarChart` |
| `FR-19` 아카이브 | `src/features/archive` |
| `FR-20` 코스 | `src/features/courses`, `src/game/courseUnlock.ts` |
| `FR-21` 용어 | `src/components/GlossaryTerm` |
| `FR-22` 원칙·속성 소개 | `src/features/principles` |
| `FR-30`·`FR-31` 저장·내보내기 | `src/lib/storage` |
| `FR-32` 오류 신고 | `src/components/ReportIssueLink` |
| `FR-33`~`FR-35` 정보·접근성·안내 | `src/features/settings`, `about`, `onboarding` |
| `FR-40`~`FR-43` 소리 | `src/lib/audio`, `scripts/audio`, `content/audio` |
| `CP-01`~`CP-09` | `scripts/preprocess/*` |
| `CP-10` | `scripts/audio/*` |
| `NFR-05`·`NFR-17` | `docs/4-style-guide.md`, `e2e/a11y.spec.ts` |
| `NFR-07` | `server/securityHeaders.ts`, 11절 |

---

## 15. 변경 이력

| 버전 | 날짜 | 변경 |
|---|---|---|
| v0.1 | 2026-12-16 | 최초 작성: 단일 패키지 구조, 정적 JSON 스키마, Python 전처리·근거 검증, 기기 내 저장, 라우팅·PWA 결정, 서버·보안, 소리 생성(ElevenLabs, 로컬 전용)·재생, 테스트 전략, AI Studio 골격 Import 검증 |
| v0.2 | 2026-12-16 | 제외 목록 4건(2016-07-25 유지), 9.1·9.2절 ElevenLabs Pay as you go 이용 조건·후보 수·매니페스트 예시 갱신 |
| v0.6 | 2026-12-16 | 7.2절 홈 화면 설치(`FR-44`): 매니페스트 도입, 서비스 워커 보류 결정(근거 미검증 표시), 8절 매니페스트 캐시 | 사용자 요청 — 폰 홈 화면 설치 |
| v0.4 | 2026-12-16 | 작업 1 Import 결과(12.3절, Force push 전), `frame-ancestors` 지정 안 함 결정(11절). 작업 2 테스트 도구 구성(10절), 작업 3 서버 모듈 구성·`index.html` no-cache·`dist/` 키 검사 방식(8·10절), 3절 `server/`·`scripts/check-dist-secrets.ts`·`tests/fixtures/` 반영 |
| v0.3 | 2026-12-16 | AI Studio 플랫폼 조사 반영: 2절 출처 URL 수정·Force push [가정] 표시, 3절 파일 수 예산, 8절 `PORT`·빌드 스크립트 Python 금지·`metadata.json`, 12.2절 Import 전 관문·바이너리 비교, 12.4절 신설, 13절 `data-src/` 위치 재검토. 교차검토 반영: 선행 문서 버전(도메인 v0.7, PRD v0.6), 14장에 `FR-09`, 글꼴 3종, 소리 이용 조건 근거에 PRD `AI-13` 추가: `data-src/` 위치 결정(PRD `PQ-11`) — 3절·12.2절·12.4절·13절. |
| v0.5 | 2026-12-16 | 작업 5~9 구현 반영. **스키마**: `shared/schemas/*.schema.json`은 JSON Schema draft-07(ajv 기본·Python `jsonschema` 공통), 공유 정의는 파일마다 `definitions`에 복제(교차 파일 `$ref` 없음). ajv는 `strict` 모드에서 `strictRequired`만 끔(plants 근거 kind별 if/then 필수 필드 때문). 표본은 `tests/fixtures/schema-samples.json` 하나를 pytest·Vitest가 함께 씀. TS 타입 일치는 `shared/types/fieldSpecs.ts`의 `FieldSpec<T>`(tsc가 타입 키를 강제) + `tests/contract/types.test.ts`(스키마 properties·required와 비교). `tests/contract/publicData.test.ts`는 아직 만들 작업이 남은 파일을 작업 번호와 함께 "없음"으로 보고한다. **4.2절 차이**(필드 추가·이름 확정): principles의 원칙은 `nameKo` 대신 `labelEn`(도메인 `ENT-07` 표기, 원문에 한국어 원칙명 없음)과 `attributeCodes[]`; incidents에 `sourceDocumentFormat`, status 값 `CONFIRMED`/`UNDER_INVESTIGATION`, 출력 수치 null 허용; plants에 `source`, 호기 `aliases[]`(옛 호기명), 선택 필드를 null로 표기; scenario의 `difficulty`는 정수 1~3, `briefing`은 호기·일시·당시 상태·원자로 출력·계통만(원인·정지 유형·등급 없음, `FR-02`) [기본값 적용, 변경 가능]. **사건 목록 위치**: 사망사고 제외(작업 11)·릴리스(작업 13) 전에는 `public/data/incidents.json`을 만들지 않고 `.cache/incidents.draft.json`에만 쓴다(`BR-12`). **인벤토리**: 파일 396개 모두 매칭, 이름 줄인 2개는 `data-src/README.md` 표로, 1개는 CSV 제목의 `'C'` 기호가 파일 이름에서 빠져 `QUOTE_STRIPPED` 규칙으로 맞춤(검토 권장), 같은 파일을 두 사건이 쓰는 경우 3건. `SHA256SUMS`에는 CSV도 포함. **별칭 근거**: 정본 CSV 행(시설=현재 호기, 제목=옛 명칭)을 `OPIS_LIST_ROW` 근거로 쓰고 빌드가 CSV로 다시 확인(`BR-08`, 명칭 변경 공식 공고 URL은 미첨부 — `OQ-07`). **크기**: `plants.json` 22.5KB(gzip 2.7KB)로 4.2절 예산 10KB를 넘음(비압축 기준이면 초과) — 작업 47에서 예산 기준(gzip 여부) 확인 필요. 3절 트리에 `paths.py`·`schemas.py`·`opiscsv.py`·`inventory.py`, `SHA256SUMS`·`INVENTORY.md` 추가 |
| v0.7 | 2026-12-16 | 작업 10~13 구현 반영(5.1절 하위 명령). **CP-05**: 품질 OK/LOW_TEXT/GARBLED/SCANNED/FAILED, 쪽 캐시는 사건별 `.cache/pages/<incidentId>.json`({incidentId, documents[{path, quality, pages[{page, text}]}]}), 요약 `data-src/opis/EXTRACTION.md`. **CP-04**: `content/exclusions.yaml`은 `exclusions`(제외)와 `kept`(유지 결정) 두 목록, 근거는 보고서 쪽 또는 정본 CSV 제목, 요약 `data-src/opis/FATALITY_SCAN.md`. **4.3절 시나리오 소스**: 범용 사실 목록 `facts[{factId, textKo, evidence, glossaryIds?}]`와 전조 블록 `precursorBlocks[{blockId, factId, requiredCode(원칙 또는 속성), hp}]` 추가(타일 매칭 퍼즐 설계 변경 대비), 공개 `scenario.json`에는 선택 필드 `precursorBlocks[{blockId, textKo, evidence, requiredCode, hp}]`로 풀어 싣는다. 콘텐츠 소스 스키마는 `scripts/preprocess/content_schemas/`. **CP-08·CP-09**: 같은 contentHash 기록만 유효, 용어·코스 contentHash는 항목 정렬 JSON의 sha256, G3_RELEASE 대상은 `DATASET_RELEASE/<contentVersion>`이고 contentHash는 builtAt을 뺀 manifest의 sha256, builtAt은 G3_RELEASE 기록의 reviewedAt(결정적 출력), sourceSnapshotDate는 저장소 고정일 2026-12-16 [기본값 적용, 변경 가능]. `manifest.schema.json` files.path 패턴이 대문자(`scenarios/SCN-…`)를 막던 문제 수정. 가상 픽스처 릴리스 결과 `tests/fixtures/release/data/` |
