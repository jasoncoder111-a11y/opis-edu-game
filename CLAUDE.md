# opis-edu-game — Claude Code 프로젝트 지침

KINS OPIS의 국내 원전 사건·고장 자료와 국내 원전 기본정보를 바탕으로 **원자력안전문화 증진을 위한 교육용 게임**(타일 퍼즐 「고리 끊기」 + 발전소 지도)을 만든다.
**모바일 우선**, 데스크톱 웹에서도 동작해야 하며, **Google AI Studio Build(앱빌더)** 환경에서 가져와 다듬고 Cloud Run에 배포할 수 있어야 한다.

- 저장소: https://github.com/jasoncoder111-a11y/opis-edu-game (**공개 저장소**)
- 개발 방식: 로컬에서 Claude Code로 개발 → GitHub push → AI Studio Build에서 **Import from GitHub** → AI Studio에서 다듬기 → GitHub 양방향 동기화
- 사용자와의 대화, 문서, 게임 UI 문구는 한국어로 작성한다.

## 1. 문서 순서와 기준 문서

| 순서 | 문서 | 역할 |
|---|---|---|
| 1 | `docs/1-domain-definition.md` | 도메인 정의서(용어, 엔티티, 규칙 ID) |
| 2 | `docs/2-prd.md` | 제품 요구사항 |
| 3 | `docs/3-architecture.md` | 아키텍처(저장소 구조 정본, 정적 JSON 스키마, 전처리·소리 파이프라인, 저장·테스트·보안) |
| 4 | `docs/4-style-guide.md` | 모바일 우선 UI·사운드 스타일 가이드(UI 작업 필수 적용) |
| 5 | `docs/5-plan.md` | 실행 계획(작업 번호, 완료 조건 체크박스) |
| 참고 | `docs/ref-khnp-safety-culture-model.md` | 사용자 제공 한수원 10원칙·40속성 원문(`principles.json`의 정본) |

- 구현 작업은 `docs/5-plan.md`의 작업 번호를 기준으로 한다.
- 요구사항이 충돌하면 번호가 앞선 문서를 우선하되, 사용자 결정이 있으면 그것이 최우선이다. 충돌은 임의로 해석하지 말고 보고한다.
- 도메인 용어와 ID(예: 엔티티·규칙 ID)는 문서에 정의된 표기를 그대로 코드와 테스트 이름에 쓴다.

## 2. AI Studio Build 호환 구조 (필수)

AI Studio Build가 생성하는 웹앱은 **루트 `package.json` 하나를 쓰는 단일 패키지**다. 실제 AI Studio 앱 저장소에서 확인한 표준 형태를 따른다.
**`frontend/`와 `backend/`로 나눈 분리 구조는 쓰지 않는다.**

```
opis-edu-game/
├── CLAUDE.md, README.md
├── package.json          # 루트 단일 패키지. scripts: dev / build / start / lint / test / test:coverage / test:e2e / test:py / data:build / data:verify / audio:build
├── metadata.json         # AI Studio 앱 메타데이터
├── index.html
├── vite.config.ts        # React + Tailwind 플러그인, DISABLE_HMR 처리 유지
├── vitest.config.ts, playwright.config.ts, tsconfig.json
├── server.ts             # Express 서버 진입점. 포트 3000, 0.0.0.0 바인딩
├── .env.example          # 변수 이름과 설명만 (값은 플레이스홀더)
├── .gitignore
├── src/                  # React 클라이언트
│   ├── main.tsx, App.tsx, index.css   # index.css = Tailwind @theme 토큰
│   ├── app/              # 라우터, 앱 셸, 전역 Provider
│   ├── features/         # 화면 단위 (home, play, collection, archive, settings …)
│   ├── components/       # 공용 UI
│   ├── game/             # 순수 게임 로직(퍼즐 엔진, 스테이지 상태기계, 숙련도) — UI와 분리
│   ├── data/             # 정적 JSON 로더
│   └── lib/              # storage(기기 내 저장), audio(소리 재생)
├── server/               # 서버 보조 모듈(보안 헤더, 캐시). Later: Gemini 설명 API
├── shared/               # types/(ENT 대응 타입), schemas/(JSON Schema — Python·TS 공용 계약)
├── public/
│   ├── data/             # 전처리로 만든 정적 JSON (커밋)
│   ├── audio/            # 승인된 소리 sfx/, bgm/ + manifest.json + NOTICE.md (커밋)
│   └── fonts/            # Pretendard (자체 호스팅)
├── content/              # 사람이 검수하는 콘텐츠 소스 (커밋)
│   ├── scenarios/        # 시나리오 YAML
│   ├── reviews/          # 검수 기록(ReviewRecord)
│   ├── audio/            # cues.yaml(오디오 큐·프롬프트), reviews.yaml(소리 검수)
│   └── exclusions.yaml, aliases.yaml, game-tiers.yaml, glossary.yaml, courses.yaml
├── data-src/             # 원천 자료: opis/opis_30yrs_list.csv(커밋). opis/reports/는 별도 저장소 opis-edu-data를 로컬에 연결(커밋 안 함)
├── scripts/
│   ├── preprocess/       # Python 전처리 CP-01~CP-09 (로컬 전용) + tests/
│   ├── audio/            # Python 소리 생성 CP-10, ElevenLabs (로컬 전용) + tests/
│   └── pilot/            # 파일럿 집계 (Python)
├── tests/                # Vitest: 단위·컴포넌트·서버·계약 테스트
├── e2e/                  # Playwright (모바일/데스크톱 뷰포트)
├── docs/                 # 1-domain-definition, 2-prd, 3-architecture, 4-style-guide, 5-plan, ref-khnp-safety-culture-model
└── .claude/              # agents, skills, CHANGES.md
```

세부 구조와 이유는 `docs/3-architecture.md` 3절이 정본이다. Python 의존성 파일은 루트가 아니라 `scripts/preprocess/requirements.txt`, `scripts/audio/requirements.txt`에 둔다.

### 스택

- 클라이언트: **React + TypeScript + Vite**, 스타일은 **Tailwind CSS**(`@tailwindcss/vite`). 필요하면 shadcn/ui, `motion`, `lucide-react`를 쓴다.
- 서버: **Node.js + Express**를 `server.ts`에서 실행한다.
  - 개발: `tsx server.ts` — Vite를 미들웨어 모드로 붙여 SPA를 서빙
  - 프로덕션: `vite build` 후 `dist/`를 정적 서빙하고 SPA fallback 제공
  - 포트는 **3000**, 호스트는 **0.0.0.0**. `process.env.PORT`가 있으면 그 값을 쓰고 없으면 3000을 쓴다(Cloud Run은 `PORT`를 주입한다). AI Studio가 가져온 뒤 다른 형태로 바꾸면 그 형태를 따른다(작업 1에서 확인)
  - `build`·`start`·`postinstall`·`prepare` 스크립트는 **Python을 호출하지 않고 `data-src/`를 읽지 않는다**. AI Studio 미리보기·Cloud Run 빌드 환경에는 Python이 있다는 보장이 없다 [미검증]. `data:*`·`audio:*`·`test:py`는 로컬에서만 실행한다
- Gemini가 필요하면 `@google/genai`를 **서버 코드에서만** 호출하고, 클라이언트는 `/api/...`를 통해서만 사용한다.
- 패키지 매니저는 npm을 기본으로 한다(lockfile 하나 유지).

### 명령

```bash
npm install
npm run dev            # tsx server.ts, http://localhost:3000
npm run build          # vite build (+ 필요 시 서버 번들)
npm run start          # 프로덕션 실행
npm run lint           # tsc --noEmit
npm test               # 단위/컴포넌트/서버 테스트
npm run test:coverage  # 커버리지
npm run test:e2e       # Playwright (모바일·데스크톱)
npm run test:py        # Python 테스트(scripts/**, 커버리지 90%)
npm run data:build     # python3 -m scripts.preprocess.cli build → public/data/*.json
npm run data:verify    # 시나리오 근거 검증(CP-07)
npm run audio:build    # python3 -m scripts.audio.cli build → public/audio/ (로컬 전용, ElevenLabs)
npm run check:dist     # 빌드된 dist/에 키 패턴이 없는지 검사(push 전)
```

실제 스크립트 이름은 `package.json`을 기준으로 하며, AI Studio가 가져온 뒤 스크립트를 바꿨다면 그 버전을 따른다.

### AI Studio 가져오기 제약 (2026-12-16 확인, 근거: `docs/3-architecture.md` 12.4절)

- **파일 1,000개 제한**: GitHub 가져오기·Pull은 파일 1,000개까지만 받고, 넘는 파일은 **알파벳 순서 뒤쪽부터 빠지거나 "삭제됨"으로 표시**된다는 보고가 있다(Google 포럼, 2026-10~11). `data-src/`(파일 398개)는 `src/`·`server.ts`·`vite.config.ts`보다 앞 순서라 **앱 코드가 먼저 잘린다**. 추적 파일 수를 항상 확인한다(`git ls-files | wc -l`, 800개 넘으면 경고).
- **잘린 상태에서 Force push 금지**: AI Studio의 파일 수가 GitHub와 다르면 Sync/Force push를 하지 않는다. 빠진 파일이 GitHub에서 지워질 수 있다.
- **바이너리 손상 보고**: AI Studio → GitHub push 때 PNG·PDF·WebM·ZIP 같은 바이너리가 깨졌다는 보고가 2026년 내내 있다(일부는 수정됐다는 답변, 공식 확인 없음). AI Studio가 만든 커밋이 `*.pdf`·`*.hwp`·`*.mp3`·`*.woff2`·이미지를 바꾸면 손상으로 보고 되돌린다.
- **원천 PDF·HWP는 별도 저장소(결정됨 2026-12-16)**: 위 두 제약 때문에 보고서 396개를 [`opis-edu-data`](https://github.com/jasoncoder111-a11y/opis-edu-data)로 옮겼다. 앱 저장소에는 CSV와 `data-src/README.md`만 남는다. **개발이 끝나면 앱 저장소 `data-src/opis/reports/`로 원복한다**(사용자 결정). 원복 전에는 파일 수 제한과 바이너리 손상 위험을 다시 확인한다.

## 3. 환경 변수와 비밀 정보

- AI Studio는 `GEMINI_API_KEY`를 서버 측 비밀로 자동 주입한다. 서버 코드에서 `process.env.GEMINI_API_KEY`로 읽는다.
- 앱 서버가 쓰는 키는 AI Studio Settings의 **Secrets**에 저장하고 서버 코드에서 `process.env.<NAME>`으로 읽는다. MVP 앱은 키가 필요 없다.
- **로컬 스크립트 전용 키**: `GEMINI_API_KEY`(전처리 초안, 선택)와 `ELEVENLABS_API_KEY`(소리 생성)는 로컬 `.env.local`에만 둔다. `ELEVENLABS_API_KEY`는 AI Studio Secrets에도 넣지 않는다. 앱(클라이언트·서버)은 런타임에 ElevenLabs를 호출하지 않는다(도메인 `BR-45`).
- **클라이언트 번들에 비밀을 넣지 않는다.** `VITE_` 접두사 변수나 `define`으로 키를 노출하지 않고, 클라이언트에서 Gemini API를 직접 호출하지 않는다.
- **키를 코드·문서·테스트·커밋에 넣지 않는다.** 저장소가 공개이므로 특히 주의한다.
- `.env.example`에는 변수 이름과 설명만 둔다. `.env*`는 `.gitignore`에 넣고 `!.env.example`만 예외로 둔다.
- 로컬에서는 `.env.local`(또는 `.env`)을 쓰고 커밋하지 않는다.
- push 전에는 비밀 정보 포함 여부를 확인한다(`git diff --cached` 검토, 필요하면 비밀 스캔).

## 4. 데이터 원칙

- 사건·고장 자료와 원전 기본정보는 **로컬 전처리 스크립트**(`scripts/preprocess/`)로 OPIS PDF/자료를 변환해 **정적 JSON**(`public/data/*.json`)으로 만든다.
- 런타임에 PDF를 파싱하거나 OPIS 사이트를 크롤링하지 않는다. 앱은 정적 JSON을 읽는다.
- JSON 스키마는 도메인 정의서의 엔티티·용어와 맞추고, 생성 스크립트와 함께 스키마 검증 테스트를 둔다.
- 교육 콘텐츠는 원자료에 근거해야 한다. 원자료에 없는 사실, 수치, 원인 판단을 만들어 넣지 않고, 각 항목에 출처(원문 파일/사건 식별자)를 남긴다.
- **원천 자료 위치(결정됨 2026-12-16)**: 정본 CSV는 `data-src/opis/`에 커밋한다. 보고서 PDF·HWP는 개발 기간 동안 별도 저장소 [`opis-edu-data`](https://github.com/jasoncoder111-a11y/opis-edu-data)에 두고, 로컬에서 `data-src/opis/reports/`에 심볼릭 링크로 연결한다(`data-src/README.md`, 이 경로는 `.gitignore`). 개발 완료 후 원복한다(도메인 `BR-41`). 쪽별 텍스트 캐시(`scripts/preprocess/.cache/`)와 소리 원본(`scripts/audio/.raw/`)은 커밋하지 않는다. DB·키 파일은 넣지 않는다.
- **전처리는 Python**(`scripts/preprocess/`, 도메인 `OQ-12`). 앱 런타임은 Node 그대로이며 AI Studio·Cloud Run에서는 Python을 실행하지 않는다.
- **시나리오 소스는 `content/scenarios/`**, 검수 기록은 `content/reviews/`에 둔다.
- **`principles.json`의 정본은 `docs/ref-khnp-safety-culture-model.md`**(사용자 제공 한수원 10원칙·40속성). 문구를 바꾸지 않고 글자 단위 일치 테스트를 둔다(`BR-38`).
- **사망사고 사건은 게임 데이터에서 완전히 제외**한다(`BR-12`, 확정 목록은 도메인 `OQ-14`). 원본 파일은 원천 자료 저장소에 그대로 둔다.
- **콘텐츠 승인 흐름(결정됨, `BR-40`)**: Claude Code가 작성하고 근거 검증(CP-07)·자체점검 후 `AUTHOR_SELF_CHECK` 기록 → 기획 어시스턴트가 독립 교차검증해 `CROSS_CHECK_APPROVER` 기록 → 이견은 사용자(`OWNER_FINAL`)가 결정. 자체점검만 통과한 콘텐츠는 릴리스하지 않는다. 소리 자산은 여기에 **사용자 청취 검수**가 필수다(`BR-44`).
- **소리**: ElevenLabs로 로컬에서 미리 생성해 `public/audio/`에 커밋한다. 차분한 톤, 경보음·사이렌 모방 금지, 소리만으로 정보 전달 금지(`BR-42`, `BR-43`, `docs/4-style-guide.md` 11절).

## 5. UI 원칙

- **모바일 우선**: 좁은 화면(약 360px)부터 설계하고 데스크톱으로 확장한다. 터치 대상 크기, 세로 스크롤, 안전 영역(safe area)을 고려한다.
- 데스크톱 웹에서도 레이아웃이 깨지지 않고 키보드로 조작할 수 있어야 한다.
- UI 컴포넌트와 소리는 `docs/4-style-guide.md`를 따른다(색 토큰, 타이포그래피, 컴포넌트, 접근성 WCAG 2.2 AA, 문구 규칙, 사운드 디자인).
- 접근성: WCAG 2.2 AA — 명암비, 포커스 표시, 대체 텍스트, `prefers-reduced-motion` 대응, 첫 사용자 동작 전 무음.

## 6. GitHub ↔ AI Studio 동기화 절차

1. 로컬에서 작업하고 GitHub에 push한다.
2. AI Studio Build **첫 화면**의 프롬프트 입력창 **+** 메뉴 → **Import from GitHub** → 저장소 선택. (개발 중 앱 안의 + 메뉴는 파일 첨부용이다.)
3. 가져오기가 끝나면 배너의 **Sync to GitHub** → 처음 한 번은 **Force push**를 선택한다. AI Studio가 런타임에 맞게 코드를 바꿀 수 있기 때문이다. (Force push 단계는 공식 문서에 없고 실사용 관찰에 근거한다 [미검증].) **Force push 전에 AI Studio 코드 탭의 파일 수가 GitHub 저장소와 같은지, `src/`·`server.ts`·`data-src/`가 모두 있는지 확인**하고, 다르면 멈추고 보고한다(2장 "AI Studio 가져오기 제약").
4. **첫 Force push 이후 로컬에서 `git pull`로 AI Studio가 바꾼 구조를 받아 확인하고**, 이 문서의 구조 설명과 다르면 실제 구조에 맞춰 이 문서를 갱신한 뒤 작업을 이어간다.
5. 이후 로컬 작업을 시작하기 전에는 **항상 `git pull`부터** 한다. AI Studio에서 수정한 내용이 GitHub에 push되어 있을 수 있다.
6. AI Studio에서 작업하기 전에도 GitHub의 최신 커밋을 **Pull Changes**로 가져온다.
   - AI Studio Pull도 1,000개 제한을 받는다. 일부만 받아졌다는 표시가 나오면 Pull을 반복하라는 Google 안내가 있다(2026-11).
7. 충돌이 나면 AI Studio의 충돌 해결 화면에서 파일별 diff를 보고 선택하거나, 로컬에서 해결한 뒤 push한다.
8. AI Studio가 관리하는 파일(`metadata.json`, `vite.config.ts`의 `DISABLE_HMR` 처리, `server.ts`의 포트/정적 서빙 구조 등)은 이유 없이 지우거나 바꾸지 않는다.
9. Force push, 히스토리 재작성, 원격 삭제는 사용자가 명시적으로 요청할 때만 한다.

동기화 상태 점검은 `.claude/skills/aistudio-sync-check`를 쓴다.

## 7. 개발 작업 규칙

- 작업 구현은 `/develop-feature <TASK_NUMBER>` 스킬로 진행한다. 작업 번호와 `docs/5-plan.md`, 테스트 우선, 재시도 3회 제한 계약을 지킨다.
- 테스트 도구는 Vitest(+ React Testing Library), 서버는 supertest, E2E는 Playwright, Python 스크립트는 pytest + pytest-cov를 기본으로 한다.
- Playwright 브라우저를 내려받을 수 없는 환경에서는 `PLAYWRIGHT_CHROMIUM_EXECUTABLE`로 설치된 Chromium 경로를 지정할 수 있다. WebKit(mobile-safari)이 없으면 그 사실을 보고하고 통과로 표시하지 않는다.
- 커버리지 목표(레이어별): 아래 8장.
- 기존 테스트를 지우거나 약하게 바꿔서 통과시키지 않는다.
- 완료 조건 체크는 테스트와 완료 조건을 모두 확인한 뒤에만 한다.

## 8. 커버리지 목표 (레이어별)

| 레이어 | 대상 | 목표 |
|---|---|---|
| 게임 로직·데이터·공용 | `src/game/**`, `src/data/**`, `src/lib/**`, `shared/**` (Vitest) | 라인 90% 이상 |
| 로컬 스크립트 | `scripts/preprocess/**`, `scripts/audio/**`, `scripts/pilot/**` (pytest) | 라인 90% 이상 |
| 서버 | `server.ts`, `server/**` | 라인 80% 이상 |
| UI 컴포넌트·화면 | `src/components/**`, `src/features/**`, `src/app/**` | 라인 70% 이상 + 핵심 사용자 흐름 E2E |

전체 일괄 90%를 쓰지 않는 이유: UI는 애니메이션·레이아웃·반응형처럼 커버리지 수치로 품질을 보장하기 어려운 코드가 많고, 억지로 수치를 맞추면 의미 없는 테스트가 늘어난다. 대신 UI는 핵심 흐름을 모바일/데스크톱 E2E로 검증한다.

## 9. 서브에이전트

| 에이전트 | 용도 |
|---|---|
| `business-analyst` | 요구사항·학습 목표 정리 |
| `ui-designer` | 모바일 우선 UI/디자인 시스템 |
| `frontend-expert` | React 클라이언트 구현 |
| `backend-expert` | `server.ts`/`server/` 서버 구현 |
| `api-designer` | `/api` 엔드포인트 설계(서버가 필요할 때) |
| `document-engineer` | `docs/` 문서 체계 정리 |
| `technical-writer` | 문서 작성·README |
| `security-auditor` | 비밀 정보·공개 저장소·입력 검증 점검 |
