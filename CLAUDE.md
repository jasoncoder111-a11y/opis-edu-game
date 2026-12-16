# opis-edu-game — Claude Code 프로젝트 지침

KINS OPIS의 국내 원전 사건·고장 자료와 국내 원전 기본정보를 바탕으로 **원자력안전문화 증진을 위한 교육용 게임**을 만든다.
**모바일 우선**, 데스크톱 웹에서도 동작해야 하며, **Google AI Studio Build(앱빌더)** 환경에서 가져와 다듬고 Cloud Run에 배포할 수 있어야 한다.

- 저장소: https://github.com/jasoncoder111-a11y/opis-edu-game (**공개 저장소**)
- 개발 방식: 로컬에서 Claude Code로 개발 → GitHub push → AI Studio Build에서 **Import from GitHub** → AI Studio에서 다듬기 → GitHub 양방향 동기화
- 사용자와의 대화, 문서, 게임 UI 문구는 한국어로 작성한다.

## 1. 문서 순서와 기준 문서

| 순서 | 문서 | 역할 |
|---|---|---|
| 1 | `docs/1-domain-definition.md` | 도메인 정의서(용어, 엔티티, 규칙 ID) |
| 2 | `docs/2-prd.md` | 제품 요구사항 |
| 3·4 | `docs/3-*.md`, `docs/4-*.md` | 아키텍처, 스타일 가이드 등 |
| 5 | `docs/5-plan.md` | 실행 계획(작업 번호, 완료 조건 체크박스) |

- 구현 작업은 `docs/5-plan.md`의 작업 번호를 기준으로 한다.
- 요구사항이 충돌하면 번호가 앞선 문서를 우선하되, 사용자 결정이 있으면 그것이 최우선이다. 충돌은 임의로 해석하지 말고 보고한다.
- 도메인 용어와 ID(예: 엔티티·규칙 ID)는 문서에 정의된 표기를 그대로 코드와 테스트 이름에 쓴다.

## 2. AI Studio Build 호환 구조 (필수)

AI Studio Build가 생성하는 웹앱은 **루트 `package.json` 하나를 쓰는 단일 패키지**다. 실제 AI Studio 앱 저장소에서 확인한 표준 형태를 따른다.
**`frontend/`와 `backend/`로 나눈 분리 구조는 쓰지 않는다.**

```
opis-edu-game/
├── CLAUDE.md
├── README.md
├── package.json          # 루트 단일 패키지. scripts: dev / build / start / lint / test ...
├── metadata.json         # AI Studio 앱 메타데이터 (name, description, requestFramePermissions, majorCapabilities)
├── index.html
├── vite.config.ts        # React + Tailwind 플러그인, DISABLE_HMR 처리 유지
├── tsconfig.json
├── server.ts             # Express 서버 진입점. 포트 3000, 0.0.0.0 바인딩
├── .env.example          # 필요한 환경 변수 이름과 설명만 (값은 플레이스홀더)
├── .gitignore
├── src/                  # React 클라이언트
│   ├── main.tsx
│   ├── App.tsx
│   ├── index.css
│   ├── components/
│   ├── features/         # 게임 기능 단위 (화면, 상태)
│   ├── game/             # 순수 게임 로직(규칙, 점수, 판정) — UI와 분리
│   ├── data/             # 정적 JSON 로더와 타입
│   └── lib/
├── server/               # 서버 전용 모듈 (API 라우트, Gemini 호출 등). 필요할 때만
├── shared/               # 클라이언트·서버가 함께 쓰는 타입/순수 함수. 필요할 때만
├── public/
│   └── data/             # 전처리로 만든 정적 JSON (incidents.json 등)
├── scripts/
│   └── preprocess/       # OPIS PDF → 정적 JSON 변환 스크립트 (로컬 전용, 런타임에서 실행하지 않음)
├── data-src/             # 원본 PDF 등 원천 자료 (커밋 여부는 사용자 결정 — 공개 저장소 주의)
├── tests/                # 단위·컴포넌트·서버 테스트
├── e2e/                  # Playwright 시나리오 (모바일/데스크톱 뷰포트)
├── docs/                 # 1-domain-definition … 5-plan
└── .claude/              # agents, skills
```

### 스택

- 클라이언트: **React + TypeScript + Vite**, 스타일은 **Tailwind CSS**(`@tailwindcss/vite`). 필요하면 shadcn/ui, `motion`, `lucide-react`를 쓴다.
- 서버: **Node.js + Express**를 `server.ts`에서 실행한다.
  - 개발: `tsx server.ts` — Vite를 미들웨어 모드로 붙여 SPA를 서빙
  - 프로덕션: `vite build` 후 `dist/`를 정적 서빙하고 SPA fallback 제공
  - 포트는 **3000**, 호스트는 **0.0.0.0**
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
npm run data:build     # scripts/preprocess 실행 → public/data/*.json
```

실제 스크립트 이름은 `package.json`을 기준으로 하며, AI Studio가 가져온 뒤 스크립트를 바꿨다면 그 버전을 따른다.

## 3. 환경 변수와 비밀 정보

- AI Studio는 `GEMINI_API_KEY`를 서버 측 비밀로 자동 주입한다. 서버 코드에서 `process.env.GEMINI_API_KEY`로 읽는다.
- 다른 키도 AI Studio Settings의 **Secrets**에 저장하고 서버 코드에서 `process.env.<NAME>`으로 읽는다.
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
- 원본 PDF와 전처리 중간 산출물을 공개 저장소에 올릴지는 사용자 결정을 따른다.

## 5. UI 원칙

- **모바일 우선**: 좁은 화면(약 360px)부터 설계하고 데스크톱으로 확장한다. 터치 대상 크기, 세로 스크롤, 안전 영역(safe area)을 고려한다.
- 데스크톱 웹에서도 레이아웃이 깨지지 않고 키보드로 조작할 수 있어야 한다.
- UI 컴포넌트는 스타일 가이드 문서(작성되면 `docs/4-*` 등)를 따른다.
- 접근성: 명암비, 포커스 표시, 대체 텍스트, `prefers-reduced-motion` 대응.

## 6. GitHub ↔ AI Studio 동기화 절차

1. 로컬에서 작업하고 GitHub에 push한다.
2. AI Studio Build **첫 화면**의 프롬프트 입력창 **+** 메뉴 → **Import from GitHub** → 저장소 선택. (개발 중 앱 안의 + 메뉴는 파일 첨부용이다.)
3. 가져오기가 끝나면 배너의 **Sync to GitHub** → 처음 한 번은 **Force push**를 선택한다. AI Studio가 런타임에 맞게 코드를 바꿀 수 있기 때문이다.
4. **첫 Force push 이후 로컬에서 `git pull`로 AI Studio가 바꾼 구조를 받아 확인하고**, 이 문서의 구조 설명과 다르면 실제 구조에 맞춰 이 문서를 갱신한 뒤 작업을 이어간다.
5. 이후 로컬 작업을 시작하기 전에는 **항상 `git pull`부터** 한다. AI Studio에서 수정한 내용이 GitHub에 push되어 있을 수 있다.
6. AI Studio에서 작업하기 전에도 GitHub의 최신 커밋을 **Pull Changes**로 가져온다.
7. 충돌이 나면 AI Studio의 충돌 해결 화면에서 파일별 diff를 보고 선택하거나, 로컬에서 해결한 뒤 push한다.
8. AI Studio가 관리하는 파일(`metadata.json`, `vite.config.ts`의 `DISABLE_HMR` 처리, `server.ts`의 포트/정적 서빙 구조 등)은 이유 없이 지우거나 바꾸지 않는다.
9. Force push, 히스토리 재작성, 원격 삭제는 사용자가 명시적으로 요청할 때만 한다.

동기화 상태 점검은 `.claude/skills/aistudio-sync-check`를 쓴다.

## 7. 개발 작업 규칙

- 작업 구현은 `/develop-feature <TASK_NUMBER>` 스킬로 진행한다. 작업 번호와 `docs/5-plan.md`, 테스트 우선, 재시도 3회 제한 계약을 지킨다.
- 테스트 도구는 Vitest(+ React Testing Library), 서버는 supertest, E2E는 Playwright를 기본으로 한다.
- 커버리지 목표(레이어별): 아래 §8.
- 기존 테스트를 지우거나 약하게 바꿔서 통과시키지 않는다.
- 완료 조건 체크는 테스트와 완료 조건을 모두 확인한 뒤에만 한다.

## 8. 커버리지 목표 (레이어별)

| 레이어 | 대상 | 목표 |
|---|---|---|
| 게임 로직·데이터 변환 | `src/game/**`, `src/data/**`, `shared/**`, `scripts/preprocess/**` | 라인 90% 이상 |
| 서버 | `server.ts`, `server/**` | 라인 80% 이상 |
| UI 컴포넌트·화면 | `src/components/**`, `src/features/**` | 라인 70% 이상 + 핵심 사용자 흐름 E2E |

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
