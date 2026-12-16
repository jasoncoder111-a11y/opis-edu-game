# 참고 스크립트 → AI Studio Build 호환 설정 변경 내역

작성: 2026-12-16 (KST)
대상 저장소: https://github.com/jasoncoder111-a11y/opis-edu-game (공개)
원본: 사용자가 전달한 참고 설정 묶음(당시 경로 `ref/.claude/agents/*`, `ref/.claude/skills/*`, `ref/.mcp.json` — 이 저장소에는 없음)

이 설정은 2026-12-16 커밋 `9dc8ffc`로 저장소에 반영됐다. 아래는 그때의 변경 이유 기록이며, 현재 규칙은 루트 `CLAUDE.md`가 정본이다.

## 1. 핵심 구조 결정

**루트 `package.json` 하나를 쓰는 단일 패키지 구조를 택했다.** 구성은 루트 `server.ts`(Express, 포트 3000), `src/`(React + Vite + Tailwind), `metadata.json`, `public/data/`(정적 JSON)이다. 참고 설정의 `frontend/`·`backend/` 분리 구조는 쓰지 않는다.

이유:

- AI Studio Build가 만드는 웹앱은 클라이언트(React 기본)와 서버 측 Node.js 런타임으로 된 풀스택 앱이다. ([Build mode 문서](https://aistudio.google.com/docs/aistudio-build-mode), [풀스택 문서](https://ai.google.dev/gemini-api/docs/aistudio-fullstack))
- GitHub에서 실제로 동기화된 AI Studio 앱 저장소 세 곳을 확인했다. 모두 루트에 `package.json`, `server.ts`, `metadata.json`, `index.html`, `vite.config.ts`, `src/`가 있었다.
  - chndr-prksh/Lookout-Assist: `dev: tsx server.ts`, `build: vite build && esbuild server.ts ... outfile=dist/server.cjs`, `start: node dist/server.cjs`
  - darshil0/LedgerGuard: `src/`와 함께 `server/` 모듈 폴더, vitest 설정, GitHub Actions CI가 있음
  - bahp/library-rotation-pwa: `public/data/*.json` 정적 데이터와 `scripts/`, `tests/`가 있음
- 공식 동기화 가이드에 따르면 가져올 때 "AI Studio most likely made changes to the code in order to make [it] compatible"하기 때문에 첫 동기화에서 Force push가 필요하다고 한다. ([동기화 가이드](https://aistudio.google.com/learn/sync-your-ai-studio-apps-with-github)) 처음부터 표준 형태로 맞춰 두면 가져올 때 구조가 크게 바뀔 가능성이 줄어든다고 판단했다.
- `frontend/`+`backend/` 모노레포를 가져오면 어떻게 되는지는 공식 문서에 나와 있지 않다. 그래서 위험 회피 쪽으로 결정했다.

## 2. 파일별 변경

### CLAUDE.md (신규)

- 참고 설정에는 CLAUDE.md가 없어서 새로 만들었다. 내용은 다음과 같다.
  - 프로젝트 목적과 문서 순서(1-domain-definition → 2-prd → 3/4 → 5-plan)
  - AI Studio 호환 디렉토리 구조와 스택
  - npm 명령
  - 환경 변수와 비밀 정보 규칙(서버 측 `process.env`, 키 커밋 금지, 공개 저장소 주의)
  - 데이터 원칙(로컬 전처리 → `public/data/*.json`, 런타임 PDF 파싱·크롤링 금지, 원자료 근거)
  - 모바일 우선 UI 원칙
  - GitHub ↔ AI Studio 동기화 절차(첫 Force push 이후 pull, 로컬 작업 전 항상 pull)
  - 레이어별 커버리지 목표
  - 서브에이전트 목록

### .claude/skills/develop-feature/SKILL.md (신규, develop-frontend + develop-backend 통합)

- 두 스킬을 하나로 합쳤다. 분리 구조가 없어졌고, 한 작업이 UI·게임 로직·서버·데이터 전처리에 걸치는 경우가 많기 때문이다.
- 유지한 계약
  - `arguments: TASK_NUMBER`와 `disable-model-invocation: true`
  - docs/ 문서와 `docs/5-plan.md`의 해당 작업 분석
  - 서브에이전트로 계획 수립
  - 테스트 작성 후 구현(병렬 가능)
  - 테스트 수행
  - 성공하면 완료 조건 체크박스 체크
  - 실패하면 재시도, 최대 3회, 미충족 요건 보고
  - 프론트엔드 스킬에 있던 "UI 컴포넌트는 스타일 가이드 적용" 규칙
- 바뀐 점
  - 분석 대상이 "frontend 디렉토리"/"backend 디렉토리"에서 루트 단일 패키지 전체(`src/`, `server.ts`/`server/`, `shared/`, `public/data/`, `scripts/`)로 바뀌었다.
  - 시작 전에 `git pull`로 원격 변경을 확인하는 단계를 넣었다.
  - 작업 번호를 레이어별로 분류하는 단계를 넣었다.
  - 커버리지 90% 일괄 기준을 레이어별 기준으로 바꿨다(아래 3장).
  - `argument-hint`를 추가했다.
  - 검증 명령(`lint`/`test`/`coverage`/`e2e`/`build`, 3000 포트 기동)을 명시했다.
  - 커밋·push는 사용자가 요청할 때만 한다고 적었다.
- 예전 이름(`/develop-frontend`, `/develop-backend`)을 계속 쓰고 싶으면, 같은 내용을 두 이름으로 복사해 두면 된다.

### .claude/skills/aistudio-sync-check/SKILL.md (신규)

- 읽기 전용 점검 스킬이다. 확인하는 것은 네 가지다.
  - 원격에 AI Studio가 push한 변경이 있는지
  - AI Studio 호환 구조(루트 패키지, 스크립트, 포트 3000, `metadata.json`, DISABLE_HMR)를 유지하는지
  - 비밀 정보가 들어 있지 않은지(값을 출력하지 않고 경로만 보고)
  - 데이터 원칙을 지키는지
- 동기화 사고를 막기 위해 추가했다.

### .claude/agents/frontend-expert.md

- 다중 프레임워크(React/Vue/Angular) 설명을 React + TS + Vite + Tailwind로 좁혔다.
- 작업 위치를 `src/`로 정하고 `frontend/`를 만들지 않는다고 적었다.
- 게임 로직은 `src/game/`으로 분리하고, 데이터는 `public/data/` 정적 JSON을 쓰도록 했다.
- 모바일 우선, 스타일 가이드, 클라이언트 비밀 금지 규칙을 넣었다.
- 커버리지 목표는 85%에서 UI 70% / 게임 로직 90%로 바꿨다.
- 실시간(WebSocket/SSE) 관련 일반 문구는 요구사항이 없어서 뺐다.
- `model: sonnet`은 그대로 두었다.

### .claude/agents/backend-expert.md

- 마이크로서비스, Redis, 커넥션 풀, RBAC, 정규화 스키마 같은 일반 백엔드 항목을 뺐다.
- 루트 `server.ts` Express 규칙(포트 3000, 0.0.0.0, Vite 미들웨어/정적 서빙), 서버 측 비밀, `/api` 라우트 규칙을 넣었다.
- OPIS 자료 → 정적 JSON 전처리 규칙(결정적 변환, 출처 기록, 추정 금지)을 넣었다.
- DB는 기본으로 쓰지 않고, 필요해지면 사용자와 상의하도록 했다.
- 커버리지는 서버 80%, 전처리 90%로 정했다(원본은 80%).

### .claude/agents/api-designer.md

- GraphQL, OAuth2/JWT, 버전 관리, 웹훅 같은 일반 항목을 줄였다.
- "서버 API가 정말 필요한지 먼저 판단"하도록 했다. 사건 데이터는 정적 JSON이 기본이기 때문이다.
- `/api` 접두사, `shared/` 타입 공유, 서버 측 외부 호출 규칙을 넣었다.

### .claude/agents/business-analyst.md

- 원본의 "##체크리스트:" 띄어쓰기 오류를 고쳤다.
- ROI·이해관계자 승인 같은 일반 비즈니스 항목 대신 교육 목표, 학습자, 학습 성과 지표를 중심으로 바꿨다.
- 요구사항 ID를 도메인 ID와 연결하고, 사용자 결정이 필요한 항목은 '확인 필요'로 표시하도록 했다.

### .claude/agents/document-engineer.md

- 문서 사이트 기능(검색, 버전 전환 UI, OpenAPI 자동 생성)을 뺐다.
- docs/ 번호 체계와 ID 참조 추적, CLAUDE.md와 `package.json`의 일치 점검, 5-plan 완료 조건 점검을 넣었다.
- OPIS PDF를 참고할 때 markitdown을 쓸 수 있다고 적었다.

### .claude/agents/technical-writer.md

- API 레퍼런스·SDK 중심 문구를 README, 로컬 실행, 전처리, 동기화 절차 안내로 바꿨다.
- 동기화 절차를 정확히 쓰도록 명시했다.

### .claude/agents/ui-designer.md

- 모바일 우선 게임 UI, 터치 대상, safe area, 정답/오답 피드백 상태, Tailwind/shadcn 토큰을 넣었다.
- 크로스 플랫폼(iOS/Android 네이티브) 문구를 뺐다. 웹만 대상이기 때문이다.
- 사고를 다룰 때 교육적·중립적 톤을 유지하도록 했다.

### .claude/agents/security-auditor.md

- SOC 2, ISO 27001, PCI DSS, MFA, 인프라 네트워크 같은 기업 컴플라이언스 항목을 뺐다.
- 공개 저장소의 비밀 유출, 클라이언트 측 키 사용, `/api` 입력 검증, `npm audit`, `metadata.json` 권한, 정적 데이터 공개 범위 점검으로 바꿨다.
- 읽기 전용 보고 원칙은 유지했다. Bash가 있으면 `npm audit`과 `git ls-files`를 쓸 수 있어서 tools에 Bash를 추가했다.

### .mcp.json

- 유지: `context7`(라이브러리 문서), `playwright`와 `chrome-devtools`(모바일/데스크톱 E2E·반응형 점검), `markitdown`(OPIS PDF → 텍스트 변환), `shadcn`(UI 컴포넌트), `sast`(공개 저장소 push 전 보안·비밀 점검 보조)
- 조건부 유지: `figma`. UI 디자인을 Figma로 할 때만 쓴다. 쓰지 않으면 빼도 된다.
- 제거
  - `supabase`, `postgresql`: 기본 설계가 정적 JSON이라 DB가 없다. 나중에 Firestore 등 저장이 필요해지면 다시 검토한다.
  - `kubernetes`, `vercel`: 배포는 AI Studio → Cloud Run을 쓴다.
  - `tosspayments-integration-guide`, `portone-mcp-server`: 결제 기능이 없다.
  - `webpixels`: 분석 도구이고 이 프로젝트와 관련이 없다.

### .env.example (신규, 선택)

- AI Studio 앱 저장소의 `.env.example` 형식을 따랐다. 변수 이름과 설명만 있고 값은 플레이스홀더다.

### .gitignore (신규, 선택)

- AI Studio 앱 저장소의 기본값(`node_modules/`, `dist/`, `coverage/`, `.env*`, `!.env.example`)을 따랐다.
- `data-src/`(원본 OPIS 자료)는 주석으로만 두었다. 커밋할지 사용자가 정해야 하기 때문이다.

## 3. 커버리지 목표 조정

| 레이어 | 원본 | 변경 |
|---|---|---|
| 게임 로직·데이터 변환 | 90% | 90% 유지 |
| 서버 | 90%(스킬) / 80%(에이전트) | 80% |
| UI 컴포넌트·화면 | 90%(스킬) / 85%(에이전트) | 70% + 핵심 흐름 E2E(모바일·데스크톱) |

이유:

- 원본 안에서도 스킬(90%)과 에이전트(80%/85%)의 기준이 서로 달랐다.
- 게임 UI는 애니메이션, 레이아웃, 반응형 코드 비중이 커서 커버리지 수치만으로는 품질을 보장하기 어렵다. 수치를 억지로 맞추면 의미 없는 테스트가 늘어난다. 대신 핵심 흐름을 실제 뷰포트에서 E2E로 검증한다.
- 반면 점수·판정 같은 게임 규칙과 데이터 변환은 정확성이 곧 교육 내용의 정확성이므로 90%를 유지한다.
- 이 수치는 제안이다. 사용자가 원하면 바꿀 수 있고, docs/5-plan.md의 작업별 기준이 있으면 그 기준을 우선한다.

## 4. 확인된 사실과 출처

| 사실 | 상태 | 출처 |
|---|---|---|
| Build 첫 화면 프롬프트 입력창의 + 메뉴에 Import from GitHub가 있다 | 확인(공식) | [Build mode](https://aistudio.google.com/docs/aistudio-build-mode), [동기화 가이드](https://aistudio.google.com/learn/sync-your-ai-studio-apps-with-github) |
| 가져오기 후 첫 Sync에서 Force push가 필요하다(AI Studio가 런타임 호환을 위해 코드를 바꿀 수 있음) | 확인(공식) | [동기화 가이드](https://aistudio.google.com/learn/sync-your-ai-studio-apps-with-github) |
| 설정(⚙️) > GitHub 탭에서 push/pull, 충돌 시 파일별 diff 해결 | 확인(공식) | 같은 문서 |
| 웹앱 = React 기본 프런트엔드 + 서버 측 Node.js 런타임, npm 사용 가능 | 확인(공식) | [Build mode](https://aistudio.google.com/docs/aistudio-build-mode) |
| React, Angular, Next.js 지원 | 확인(공식 블로그) | [Google 블로그 2026-03-18](https://blog.google/innovation-and-ai/technology/developers-tools/full-stack-vibe-coding-google-ai-studio/) |
| `GEMINI_API_KEY`는 서버 측 비밀로 자동 설정되고, 클라이언트 코드에 포함되지 않는다 | 확인(공식) | [Build mode](https://aistudio.google.com/docs/aistudio-build-mode), [풀스택 문서](https://ai.google.dev/gemini-api/docs/aistudio-fullstack) |
| 다른 키는 Settings > Secrets에 저장하고 서버 코드에서 환경 변수로 읽는다 | 확인(공식, "typically via environment variables") | [풀스택 문서](https://ai.google.dev/gemini-api/docs/aistudio-fullstack) |
| Firestore와 Firebase Auth(Google 로그인) 자동 프로비저닝 지원 | 확인(공식) | 같은 문서 |
| 앱은 Cloud Run 컨테이너에서 도는 표준 앱이며, 네트워크로 연결 가능한 저장소를 쓸 수 있다. Cloud Run 배포 지원 | 확인(공식) | [Build mode](https://aistudio.google.com/docs/aistudio-build-mode) |
| `metadata.json`의 `requestFramePermissions`로 카메라 등 권한을 요청한다 | 확인(공식) | 같은 문서 |
| 루트 `package.json` + `server.ts`(Express, 3000, 0.0.0.0) + `src/` + `metadata.json` + `vite.config.ts`(DISABLE_HMR 처리) + Tailwind v4 | 실제 저장소 관찰(공식 명세는 아님) | GitHub: chndr-prksh/Lookout-Assist, darshil0/LedgerGuard, bahp/library-rotation-pwa |
| `.env.example`에 GEMINI_API_KEY, APP_URL 설명, `.gitignore`에 `.env*` / `!.env.example` | 실제 저장소 관찰 | 위 저장소들 |

## 5. 가정 (확인되지 않음)

- `frontend/`+`backend/` 분리 모노레포를 가져오면 AI Studio가 어떻게 바꾸는지 공식 설명이 없다. 단일 패키지로 맞추면 변경이 적을 것이라는 판단은 추론이다.
- AI Studio가 `.claude/`, `docs/`, `CLAUDE.md`, `.mcp.json` 같은 비런타임 파일을 동기화에서 유지하는지 확인하지 못했다. 첫 Force push 뒤 pull한 결과로 확인해야 한다.
- AI Studio 런타임의 Node 버전은 확인하지 않았다. 관찰한 CI는 Node 22를 썼다.
- 테스트 도구(Vitest, React Testing Library, supertest, Playwright)는 우리가 고른 것이다. 관찰한 저장소에는 vitest와 node:test가 쓰였다. AI Studio가 테스트 설정을 건드리는지는 모른다.
- `scripts/preprocess/`를 Python으로 쓸지 Node로 쓸지는 정하지 않았다. markitdown MCP는 Python 기반이라 Python도 가능하다.
- `server/`와 `shared/` 폴더 이름은 권장안이다. LedgerGuard에 `server/`가 있는 것은 확인했지만, AI Studio가 생성하는 표준 이름은 아니다.
- 정적 JSON 위치는 Vite 관례에 따라 `public/data/`로 정했다. library-rotation-pwa도 `public/data/`를 쓴다.

## 6. 사용자 확인이 필요한 사항

1. `develop-frontend`/`develop-backend`를 `develop-feature` 하나로 합쳐도 되는지, 아니면 두 이름을 유지할지
2. 레이어별 커버리지 목표(로직 90 / 서버 80 / UI 70 + E2E)를 받아들일지
3. 게임에 Gemini 기능(예: 답변 피드백, 해설 생성)을 넣을 계획이 있는지. 없다면 서버는 정적 파일 서빙만 해도 된다
4. 점수·진행 기록 저장이 필요한지. 필요하면 브라우저 저장소(localStorage)로 충분한지, Firestore가 필요한지
5. 원본 OPIS PDF와 전처리 중간 산출물을 공개 저장소에 올릴지
6. 전처리 스크립트를 Python으로 쓸지 Node/TypeScript로 쓸지
7. Figma를 UI 디자인에 쓸 계획이 있는지(`.mcp.json`의 figma 유지 여부)
8. `.env.example`과 `.gitignore`를 함께 반영할지
9. 첫 Import 후 Force push 결과를 pull해서, `.claude/`와 `docs/`가 유지되는지, 구조가 바뀌었는지 확인한 뒤 CLAUDE.md를 현행화할지

## 7. 기획 단계 확정 반영 (2026-12-16)

6장 질문의 현재 상태:

| # | 상태 |
|---|---|
| 1 | `develop-feature` 하나로 운영(문서 전체가 이 이름 기준) |
| 2 | 레이어별 커버리지 채택. Python 스크립트(`scripts/**`)는 pytest로 90% 추가, `src/lib/**`는 90% 대상에 추가 |
| 3 | MVP는 런타임 AI 없음. Gemini는 로컬 전처리 초안에서만 선택 사용(PRD `PQ-05`), 런타임 설명(`FR-26`)은 Later |
| 4 | 로그인 없이 localStorage 단일 키(도메인 `BR-36`, `docs/3-architecture.md` 6절). Firestore 미사용 |
| 5 | **원본 OPIS PDF·HWP·CSV는 `data-src/opis/`에 커밋**(사용자 결정, 도메인 `BR-41`). 쪽별 텍스트 캐시는 커밋 안 함 |
| 6 | **Python**(도메인 `OQ-12`), `scripts/preprocess/`·`scripts/audio/`·`scripts/pilot/` |
| 7 | 미정(변경 없음) |
| 8 | 반영함(`.env.example`, `.gitignore`) |
| 9 | `docs/5-plan.md` 작업 1(AI Studio 골격 Import 검증)로 진행 |

이번에 바꾼 파일:

- `CLAUDE.md`: 문서 표에 `docs/3-architecture.md`·`docs/4-style-guide.md`·ref 파일 명시, 저장소 트리를 확정 구조로 교체(`content/`, `public/audio/`, `scripts/audio/`, `scripts/pilot/`, `shared/schemas`, `src/app`·`src/lib`), npm 스크립트(`test:py`, `data:verify`, `audio:build`), 로컬 전용 키(`GEMINI_API_KEY` 초안, `ELEVENLABS_API_KEY` 소리 — AI Studio Secrets에도 넣지 않음), 데이터 원칙(원천 자료 커밋, Python 전처리, 시나리오는 `content/scenarios/`, `principles.json` 정본 = `docs/ref-khnp-safety-culture-model.md`, 사망사고 제외, 승인 흐름 `BR-40`·소리 청취 검수 `BR-44`, 소리 원칙), UI 원칙(스타일 가이드 경로, WCAG 2.2 AA), 커버리지 표(Python·`src/lib`·`src/app`), 깨진 절 기호 수정
- `.claude/skills/develop-feature/SKILL.md`: 레이어 분류에 소리 생성·콘텐츠·`src/lib`·`src/app` 추가, 3·4번 문서 경로 명시, [사용자]/[교차검증] 완료 조건은 직접 체크하지 않음, Python 커버리지(pytest)와 `npm run test:py`, 외부 API는 테스트에서 가짜로, 로컬 전용 키 규칙
- `.claude/skills/aistudio-sync-check/SKILL.md`: ElevenLabs 키·호출 점검, `data-src/` 커밋 허용 확인과 캐시·DB 미추적 확인, 100MB 파일 점검, 오디오 매니페스트-승인 기록 대조
- `.gitignore`: `data-src/` 보류 주석 제거(커밋 허용), Python 캐시, `scripts/audio/.raw/`·`.work/`, `data-src` 안 DB 파일 제외
- `.env.example`: `GEMINI_API_KEY` 설명을 로컬 초안 용도로 수정, `ELEVENLABS_API_KEY`(로컬 전용) 추가
- `data-src/`: 정본 CSV와 보고서 396개(PDF 393, HWP 3, 약 358MiB) 추가, `data-src/README.md`
- `docs/`: `1-domain-definition.md` v0.4, `2-prd.md` v0.3, 신규 `3-architecture.md`·`4-style-guide.md`·`5-plan.md`
