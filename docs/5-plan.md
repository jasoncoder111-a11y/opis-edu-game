# 5. 실행 계획 — opis-edu-game

| 항목 | 값 |
|---|---|
| 문서 ID | DOC-5 (`docs/5-plan.md`) |
| 버전 / 상태 | v0.5 · 작업 52(홈 화면 설치) 추가 · v0.4: 작업 1에 AI Studio 가져오기 제약 관문 추가(2026-12-16) |
| 선행 문서 | 도메인 v0.7, PRD v0.6, `docs/3-architecture.md` v0.4, `docs/4-style-guide.md` v0.3, `CLAUDE.md` |
| 실행 방법 | Claude Code에서 `/develop-feature <작업 번호>` (예: `/develop-feature 7`) |

## 이 문서 읽는 법 (`/develop-feature` 계약)

- 작업은 **번호 순서대로** 진행하되 "의존"이 끝난 작업은 병렬 가능하다. 한 작업은 Claude Code 한 세션 분량을 목표로 했다.
- 각 작업 형식: `### 작업 N. 제목` → **레이어**, **근거**(PRD·도메인 ID), **의존**, **설명**, **완료 조건**(체크박스).
- **완료 조건 체크박스는 테스트와 조건을 모두 확인한 뒤에만** 체크한다(`CLAUDE.md` 7장). 실패 시 재시도 3회, 테스트·커버리지 기준을 낮추지 않는다.
- 공통 완료 조건(모든 코드 작업에 암묵 적용, 따로 적지 않음): `npm run lint`·`npm test`·`npm run build` 통과, 해당 레이어 커버리지(로직·데이터·`src/lib`·`shared`·Python 스크립트 90%, 서버 80%, UI 70%), UI 작업은 `docs/4-style-guide.md` 적용·360px와 1280px 확인, 비밀값 없음.
- **[사용자]** 표시 체크박스는 사용자가 직접 해야 하는 단계(AI Studio 조작, 청취 검수 등)다. Claude Code는 안내만 하고 체크하지 않는다. **[교차검증]** 표시는 기획 어시스턴트의 승인 기록이 있어야 체크한다(도메인 `BR-40`).
- 콘텐츠 승인 흐름(`BR-40`): Claude Code 작성 → 근거 검증기(CP-07) + 자체점검 → `AUTHOR_SELF_CHECK` 기록 → 기획 어시스턴트 교차검증 → `CROSS_CHECK_APPROVER` 기록 → (이견 시) 사용자 `OWNER_FINAL`. 소리 자산은 여기에 **사용자 청취 검수**가 필수(`BR-44`).

## 마일스톤 개요

| 마일스톤 | 작업 | 끝났을 때 |
|---|---|---|
| MS-0 골격·동기화 | 1~4 | AI Studio Import·Force push·pull 검증, 테스트 도구, 서버 보안 헤더, 디자인 토큰·앱 셸 |
| MS-1 데이터 파이프라인 | 5~15 | Python 전처리 CP-01~CP-09, 근거 검증기, 릴리스 빌드, 시나리오 후보 30+예비 |
| MS-2 콘텐츠 첫 묶음 | 16~18 | 시나리오 10개 승인·릴리스 |
| MS-3 코어 루프 | 19~31 | 시나리오 1개를 모바일·데스크톱 E2E로 완주 |
| MS-4 MVP 완성 | 32~49, 52 | 도감·아카이브·코스·설정, 소리(생성·청취 검수·재생), 시나리오 30개, 접근성·성능·보안 점검, Cloud Run 배포 |
| MS-5 파일럿 | 50~51 | 진행도 내보내기 집계, 설문·운영 안내 |

---

## MS-0 골격·동기화

### 작업 1. AI Studio 골격 Import 검증
- **레이어**: 인프라(루트 단일 패키지) + 문서
- **근거**: `NFR-13`, `MS-0`, `RSK-05`, `RSK-13`, `PQ-11`, 도메인 `OQ-01`, `OQ-09`, `BR-41`, `docs/3-architecture.md` 12.2절, `CLAUDE.md` 2장·6장
- **의존**: 없음
- **설명**: AI Studio Build 호환 최소 골격(`package.json`, `server.ts`, `vite.config.ts`(`DISABLE_HMR`), `index.html`, `src/main.tsx`, `src/App.tsx`, `src/index.css`, `metadata.json`, `tsconfig.json`, Vitest 테스트 1개)을 만들고, 사용자가 GitHub push → AI Studio Import → Force push를 한 뒤 `git pull`로 무엇이 바뀌었는지 확인한다. `.claude/`, `docs/`, `content/`, `data-src/`(PDF 약 358MiB), `scripts/`가 살아남는지가 핵심이다. AI Studio 가져오기는 파일 1,000개 제한(알파벳 순서 뒤쪽이 빠짐)과 push 때 바이너리 손상 보고가 있으므로(`docs/3-architecture.md` 12.4절) Import 전 관문을 먼저 통과한다.

**완료 조건**
- [x] [사용자] Import 전에 `data-src/` 위치를 확인했다(사용자 결정(2026-12-16): PDF·HWP는 별도 저장소 `opis-edu-data`, 개발 완료 후 원복. PRD `PQ-11`)
- [x] Import 전 추적 파일 수(`git ls-files | wc -l`, 1,000 미만)와 바이너리 blob 해시 목록(`*.pdf`·`*.hwp`·`*.mp3`·`*.woff2`·`*.png`)을 12.3절에 기록했다(2026-12-16: 40개, 바이너리 0개)
- [x] 골격에서 `npm install`, `npm run dev`(http://localhost:3000, 0.0.0.0), `npm run build`, `npm run start`, `npm test`, `npm run lint`가 모두 성공한다
- [x] 화면에 "opis-edu-game 골격" 문구가 보이고, 이를 확인하는 Vitest 테스트가 통과한다
- [x] Import 전 기준 커밋 해시를 `docs/3-architecture.md` 12.3절 표에 기록했다(`4de9096`)
- [ ] [사용자] GitHub push → AI Studio 첫 화면 + → Import from GitHub → 미리보기에서 골격 화면 확인 → AI Studio 파일 수가 GitHub와 같고 `src/`·`server.ts`·`data-src/`가 있는지 확인(다르면 Force push 하지 않고 멈춤) → Sync to GitHub → Force push를 마쳤다 — 2026-12-16 Import·미리보기 골격 화면 확인까지 완료. 나머지는 Force push 안 함(2026-12-16), AI Studio가 처음 Sync할 때 확인
- [ ] Force push 후 바이너리 blob 해시가 Import 전과 같은지 확인했다(달라지면 손상으로 보고하고 되돌림) (Force push 안 함(2026-12-16), AI Studio가 처음 Sync할 때 확인)
- [x] `package.json`의 `build`·`start`·`postinstall`·`prepare`가 Python·`data-src/`에 의존하지 않고, 서버가 `PORT` 환경 변수(없으면 3000)를 따르는지(또는 AI Studio가 바꾼 형태)를 기록했다(12.3절, 2026-12-16. AI Studio가 바꾼 형태는 첫 Sync 후 다시 확인)
- [ ] `git pull` 후 `git diff --stat <기준>..HEAD` 결과와 파일별 변경(삭제·수정된 경로, `package.json` 스크립트·의존성, `metadata.json`, `vite.config.ts`, `server.ts`, `.gitignore`, `.env.example`)을 12.3절에 기록했다 (Force push 안 함(2026-12-16), AI Studio가 처음 Sync할 때 확인)
- [ ] `.claude/`, `docs/`(1~5, ref 파일), `data-src/`(CSV·README), `content/`·`scripts/`(있다면)가 그대로 있는지 확인해 기록했다. 사라졌다면 복구 방안을 보고하고 멈췄다 (Force push 안 함(2026-12-16), AI Studio가 처음 Sync할 때 확인)
- [x] AI Studio 미리보기(iframe)에서 화면이 뜨는지, 보안 헤더 결정(`frame-ancestors`)에 필요한 사실을 기록했다(2026-12-16: CSP 없는 골격이 iframe 미리보기에 표시됨 → `frame-ancestors` 지정 안 함, 12.3절·11절)
- [ ] 실제 구조가 문서와 다르면 `CLAUDE.md` 2장·6장과 `docs/3-architecture.md` 2·3·12절을 실제 구조에 맞게 고쳤다 (Force push 안 함(2026-12-16), AI Studio가 처음 Sync할 때 확인)

### 작업 2. 테스트·품질 도구 구성
- **레이어**: 인프라(테스트)
- **근거**: `NFR-10`, `NFR-11`, `docs/3-architecture.md` 10절, `CLAUDE.md` 8장
- **의존**: 1
- **설명**: Vitest + React Testing Library + jsdom, 디렉터리별 커버리지 임계값, Playwright 3개 프로젝트(mobile-chrome, mobile-safari, desktop-chrome) + axe, pytest 기본 구성과 npm 스크립트(`test:coverage`, `test:e2e`, `test:py`)를 갖춘다.

**완료 조건**
- [x] `vitest.config.ts`에 디렉터리별 임계값이 있다: `src/game`·`src/data`·`src/lib`·`shared` 90%, `server.ts`·`server` 80%, `src/components`·`src/features`·`src/app` 70%. 일부러 미달시킨 표본으로 실패하는 것을 확인했다(2026-12-16: `src/game`·`src/components` 표본으로 종료 코드 1 확인 후 표본 삭제)
- [ ] `playwright.config.ts`에 mobile-chrome(Pixel 7), mobile-safari(iPhone 13), desktop-chrome(1280×800) 프로젝트가 있고, `npm run test:e2e`가 골격 화면 스모크 테스트를 세 프로젝트에서 통과한다 — 2026-12-16: 세 프로젝트 구성 완료, mobile-chrome·desktop-chrome 통과. **mobile-safari(WebKit)는 미실행**: 개발 컨테이너에서 Playwright 브라우저 내려받기가 막혀 WebKit이 없다. WebKit을 설치할 수 있는 환경(로컬 PC·CI)에서 `npx playwright install webkit` 후 `npm run test:e2e`로 확인하면 체크한다
- [x] `@axe-core/playwright` 접근성 검사 헬퍼가 있고 골격 화면에서 serious·critical 위반 0건이다(`e2e/helpers/a11y.ts`. mobile-chrome·desktop-chrome에서 확인, WebKit은 위 항목과 같이 미실행)
- [x] `npm run test:py`가 `python3 -m pytest scripts --cov=scripts --cov-fail-under=90`을 실행하고, 표본 테스트 1개로 통과한다(`scripts/preprocess/jsonio.py` 결정적 JSON 출력 도우미 + 테스트, 커버리지 100%)
- [x] `package.json` 스크립트에 lint, test, test:coverage, test:e2e, test:py, data:build, data:verify, audio:build가 정의돼 있다(아직 구현 전인 명령은 "작업 N에서 구현"을 출력하는 자리 표시)
- [x] `tests/fixtures/`에 "[테스트용 가상 사건]" 시나리오 픽스처 자리와 README가 있다(`BR-01`)(`tests/fixtures/scenarios/SCN-FIXTURE.json`, 표시 검사 `tests/fixtures.test.ts`)

### 작업 3. 서버 보안 헤더·캐시·헬스 체크
- **레이어**: 서버
- **근거**: `NFR-07`, `NFR-13`, 도메인 `BR-23`, `BR-34`, `docs/3-architecture.md` 8절·11절
- **의존**: 2
- **설명**: `server/securityHeaders.ts`, `server/staticCache.ts`를 만들고 `server.ts`에 연결한다. 프로덕션에서만 CSP 적용.

**완료 조건**
- [x] 프로덕션 모드 응답에 11절 CSP와 `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`가 있고, 개발 모드에는 CSP가 없다(supertest)
- [x] `/assets/*` immutable, `/data/*`·`/audio/manifest.json` no-cache, `/audio/**/*.mp3` 7일 캐시 헤더를 테스트로 확인했다
- [x] `GET /api/health`가 `{ok: true, contentVersion}`를 돌려주고, 알 수 없는 `/api/*`는 404 JSON, 그 밖의 경로는 SPA `index.html`을 돌려준다
- [x] 빌드 산출물 `dist/`에 키 패턴(`AIza`, `sk_`, `xi-api-key`, `GEMINI_API_KEY=`, `ELEVENLABS_API_KEY=`)이 없는지 검사하는 테스트가 있다(`tests/distSecrets.test.ts`가 임시 폴더에 새로 빌드해 검사, 실제 `dist/`는 `npm run check:dist`. 방식은 `docs/3-architecture.md` 10절)
- [x] 서버 커버리지 80% 이상(2026-12-16: `{server.ts,server/**}` 라인 86.9%, 53/61)

### 작업 4. 디자인 토큰·글꼴·앱 셸
- **레이어**: UI
- **근거**: `NFR-01`, `NFR-05`, `SCR-01`~`SCR-11`(셸), `docs/4-style-guide.md` 2~6절·13절
- **의존**: 2
- **설명**: `src/index.css`에 Tailwind v4 `@theme` 토큰(13절)을 넣고, Pretendard를 자체 호스팅하며, 라우터 뼈대(`docs/3-architecture.md` 7.1절 경로, 빈 화면)와 하단 탭(모바일)·왼쪽 레일(lg)을 만든다.

**완료 조건**
- [x] 13절 토큰이 그대로 정의돼 있고, 임의 색(`bg-[#`)을 쓰지 않는지 검사하는 테스트 또는 lint 규칙이 있다
- [ ] Pretendard(본문)·마루 부리 SemiBold(제목)·IBM Plex Mono(메타) woff2가 `public/fonts/`에서 로드되고(외부 CDN 없음), 각 글꼴의 OFL 라이선스 파일이 함께 있다(`docs/4-style-guide.md` 3절)
- [x] `docs/4-style-guide.md` 14절 "AI 느낌 점검표"를 앱 셸 화면에 적용해 해당 항목이 없음을 확인했다
- [x] 7.1절의 모든 경로가 빈 화면(제목 `h1` 포함)으로 연결되고, 하단 탭 4개(홈·도감·아카이브·설정)가 360px에서, 왼쪽 레일이 1024px 이상에서 보인다(RTL + Playwright)
- [x] 포커스 링(3px, 2px 간격), `lang="ko"`, 랜드마크(header·nav·main), 안전 영역 패딩이 적용됐다
- [x] `prefers-reduced-motion`에서 전환이 꺼지는 것을 테스트했다
- [x] axe serious·critical 0건(모바일·데스크톱)

---

## MS-1 데이터 파이프라인

### 작업 5. Python 전처리 기반과 JSON 스키마
- **레이어**: 데이터 전처리 + 공용(`shared/schemas`)
- **근거**: `NFR-11`, `CP-09`, 도메인 `OQ-12`, `ENT-17`, `docs/3-architecture.md` 4절·5.1절
- **의존**: 2
- **설명**: `scripts/__init__.py`, `scripts/preprocess/` 패키지(`cli.py` 하위 명령 `build`·`verify`), `requirements.txt`, 그리고 4.2절 9개 파일 + 오디오 매니페스트의 JSON Schema(`shared/schemas/*.schema.json`)를 만든다. TS 쪽 타입(`shared/types`)과 ajv 계약 테스트 틀도 만든다.

**완료 조건**
- [x] `shared/schemas/`에 manifest, incidents, plants, principles, scenarios-index, scenario, lessons, glossary, courses, audio-manifest 스키마가 있고 각각 유효·무효 표본으로 pytest와 Vitest 양쪽에서 검증된다
- [x] `shared/types/`의 TS 타입이 스키마와 일치하는지 확인하는 테스트가 있다(필드 누락 시 실패)
- [x] `npm run data:build`가 `python3 -m scripts.preprocess.cli build`를 실행하고, 입력이 없으면 원인을 알리는 메시지로 끝난다
- [x] `tests/contract/`가 `public/data/`의 모든 JSON을 스키마로 검증한다(파일이 없으면 건너뛰지 않고 "없음"을 보고)
- [x] 루트에 Python 설정 파일(`requirements.txt`, `pyproject.toml`)이 없다
- [x] Python 커버리지 90% 이상

### 작업 6. 원천 자료 인벤토리
- **레이어**: 데이터 전처리
- **근거**: 도메인 `DS-03`, `DS-04`, `BR-35`, `BR-37`, `BR-41`, `data-src/README.md`
- **의존**: 5
- **설명**: `data-src/opis/`의 CSV 472행과 보고서 파일 396개(별도 저장소 `opis-edu-data`를 `data-src/opis/reports/`에 링크, `data-src/README.md`)를 대조해 인벤토리를 만든다(사건별 파일 목록, 원문 없는 사건, 사건에 안 맞는 파일). 체크섬 파일도 만든다.

**완료 조건**
- [x] `data-src/opis/SHA256SUMS`가 생성되고, 검증 명령이 모두 OK다
- [x] 인벤토리 리포트(`scripts/preprocess/.cache/reports/inventory.json`과 요약 `data-src/opis/INVENTORY.md`)에 CSV 상태별 건수(완료 384, 완료(HWP) 3, 미등록 85)와 파일 매칭 결과가 있다
- [x] 파일 이름의 HTML 엔터티(`&#039;`, `&#034;`)를 디코딩해 CSV 제목과 맞추고, `data-src/README.md`의 이름 줄인 2개 파일도 매칭된다
- [x] 원문 있음으로 표시된 사건 중 파일을 못 찾은 사건이 0건이거나, 있으면 목록으로 보고했다
- [x] 매칭 로직 pytest 90% 이상

### 작업 7. 사건 정규화 (CP-01) → `incidents.json` 초안
- **레이어**: 데이터 전처리
- **근거**: `CP-01`, `FR-19`, 도메인 `ENT-03`, `FM-01`~`FM-14`, `VO-03`~`VO-07`, `BR-04`, `BR-05`, `BR-06`
- **의존**: 6
- **설명**: CSV를 사건 레코드로 바꾸고 안정 ID를 만든다. 호기 매칭은 작업 8에서 채운다.

**완료 조건**
- [x] 472행 모두 파싱(실패 0건), 허용값 밖 값이 있으면 빌드가 실패한다(표본 테스트)
- [x] `incidentId`가 `INC-YYYYMMDD-HHMM-<unitId>` 규칙으로 결정적으로 생성되고, 두 번 실행해도 같다. 충돌 시 접미사 규칙(4.1절) 테스트
- [x] 제목의 HTML 엔터티가 디코딩되고 원문 의미는 바뀌지 않는다
- [x] 조사중·평가예정 사건에 `status`가 표시된다(`BR-06`)
- [x] `sourceRef`에 목록 URL·일자·시설·제목이 들어간다(`FM-12`, `OQ-04` 기본값)
- [x] pytest 90% 이상

### 작업 8. 호기 레지스트리 (CP-02) → `plants.json`
- **레이어**: 데이터 전처리 + 콘텐츠
- **근거**: `CP-02`, 도메인 `ENT-01`, `ENT-02`, `FM-20`~`FM-27`, `BR-07`, `BR-08`, `BR-09`, `OQ-07`, 부록 A
- **의존**: 7
- **설명**: 도메인 부록 A 표를 `data-src/opis/plants_opis_2026-12-16.csv`로 그대로 옮기고, `content/aliases.yaml`(옛 명칭 → 현재 호기, 근거 필수)을 만든 뒤 사건의 "시설" 값을 호기에 매칭한다.

**완료 조건**
- [x] 부록 A 32개 호기 값이 CSV와 한 글자도 다르지 않다(문서 표와 비교하는 테스트)
- [x] 모든 사건의 "시설" 값이 호기에 매칭된다. "외 N개 호기"는 대표 호기 + `isMultiUnit: true`(`BR-07`)
- [x] `content/aliases.yaml`의 모든 별칭에 근거(보고서 쪽 또는 공개 URL)가 있고, 근거가 없으면 빌드가 실패한다(`BR-08`)
- [x] 사건 당시 상태와 현재 운영 상태가 다른 필드로 분리된다(`BR-09`)
- [x] pytest 90% 이상

### 작업 9. 원칙·속성 (CP-03) → `principles.json`
- **레이어**: 데이터 전처리 + 콘텐츠
- **근거**: `CP-03`, `FR-22`, 도메인 `ENT-07`, `ENT-18`, `VO-10`, `VO-11`, `VO-14`, `BR-38`, `BR-39`, 3.4절·3.5절
- **의존**: 5
- **설명**: `docs/ref-khnp-safety-culture-model.md`를 파싱해 10원칙·40속성을 만들고 `content/game-tiers.yaml`(도메인 3.5절 등급)을 합친다.

**완료 조건**
- [x] 원칙 10개·속성 40개, 코드가 `PA1` 형식이다
- [x] 원칙명·원칙 문장·속성명·속성 문장이 ref 파일과 글자 단위로 같다(전수 비교 테스트)
- [x] 40개 속성 모두 등급(`CORE`/`SUPPORTING`/`ORGANIZATIONAL`)이 있고 도메인 3.5절과 같다
- [x] 출처 문구 "사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반"이 들어간다
- [x] pytest 90% 이상

### 작업 10. 텍스트 추출 (CP-05)
- **레이어**: 데이터 전처리
- **근거**: `CP-05`, `PQ-04`, `RSK-03`, 도메인 `BR-37`, `docs/3-architecture.md` 5.1절
- **의존**: 6
- **설명**: PDF를 쪽별 텍스트로 추출해 캐시(커밋 안 함)에 저장하고 추출 품질 리포트를 만든다. pdftotext 우선, pypdf 대체.

**완료 조건**
- [x] 393개 PDF의 쪽별 텍스트가 `scripts/preprocess/.cache/pages/`에 쪽 번호와 함께 저장된다(캐시는 git에 안 올라감)
- [x] 품질 리포트에 파일별 쪽 수·쪽당 글자 수·추출 도구·스캔본 의심 여부가 있고, 스캔본은 시나리오 후보에서 빠진다(`PQ-04` 기본값)
- [x] HWP 3건은 "추출 안 함"으로 목록화된다
- [x] pdftotext가 없는 환경에서도 pypdf로 동작한다(테스트에서 도구 없음 상황 흉내)
- [x] pytest 90% 이상(추출 함수는 작은 표본 PDF 픽스처로 테스트)

### 작업 11. 사망사고 제외 (CP-04)
- **레이어**: 데이터 전처리 + 콘텐츠
- **근거**: `CP-04`, `RSK-10`, 도메인 `BR-12`, `ENT-19`, `VO-13`, `OQ-14`
- **의존**: 7, 10
- **설명**: 도메인 `OQ-14`의 확정 제외 4건을 `content/exclusions.yaml`에 근거(파일·쪽·인용)와 함께 옮기고, 원문 전체에서 "사망", "별표 1.7" 등을 검색해 제목에 드러나지 않은 사망사고가 없는지 다시 확인한다.

**완료 조건**
- [x] `content/exclusions.yaml`에 4건(2014-01-06, 2014-09-27, 2017-08-31, 2007-03-31)이 사유 `FATALITY`와 근거로 기록돼 있다
- [x] 2007-05-07, 2019-03-08, 2016-07-25(부상만 — 사용자 확인(2026-12-16), 보고서 PDF 없음)는 제외되지 않는다(테스트). 2016-07-25는 원문이 없어 시나리오 대상이 아님을 함께 확인한다(`BR-37`)
- [x] 원문 전체 키워드 검색 리포트가 있고, 새 후보가 나오면 **결정 전까지 빌드가 실패**하며 사용자 확인 목록으로 보고한다
- [x] 제외 사건이 `manifest.json`의 `excludedIncidentIds` 외 어떤 출력에도 없다(전체 출력 검색 테스트)
- [ ] [교차검증] 키워드 검색 결과와 제외 목록을 기획 어시스턴트가 확인했다
- [x] pytest 90% 이상

### 작업 12. 시나리오 소스 형식과 근거 검증기 (CP-07)
- **레이어**: 데이터 전처리
- **근거**: `CP-06`, `CP-07`, `NFR-08`, `AI-02`, 도메인 `BR-01`~`BR-03`, `BR-06`, `BR-10`~`BR-14`, `BR-37`~`BR-39`, `docs/3-architecture.md` 4.3절·5.3절, `docs/4-style-guide.md` 10.4절
- **의존**: 8, 9, 10, 11
- **설명**: `content/scenarios/<scenarioId>.yaml` 스키마와 `verify.py`(5.3절 규칙 1~7)를 만든다. 테스트는 가상 픽스처(가짜 쪽 텍스트 + 가상 시나리오)로 한다.

**완료 조건**
- [x] 시나리오 YAML 스키마가 있고, 사실 문장에 `evidence{page, quote}`가 없으면 실패한다
- [x] 5.3절 규칙 1~7 각각에 통과·실패 표본 테스트가 있다(인용 불일치, 숫자 불일치, 다른 호기명, 잘못된 코드, `ORGANIZATIONAL` 속성 점수 사용, 제외·원문 없음·조사중 사건, 금지 표현, `isFictional` 누락)
- [x] 검증 리포트(`.cache/reports/<scenarioId>.verify.json`)에 규칙별 결과와 실패 문장 위치가 있다
- [x] `npm run data:verify -- <scenarioId>`로 한 개만 검증할 수 있다
- [x] pytest 90% 이상

### 작업 13. 검수 게이트 (CP-08)와 릴리스 빌드 (CP-09)
- **레이어**: 데이터 전처리
- **근거**: `CP-08`, `CP-09`, `FR-33`, 도메인 `ENT-09`, `ENT-10`, `ENT-13`, `ENT-17`, `VO-08`, `VO-09`, `VO-15`, `BR-31`, `BR-33`, `BR-40`, `ST-01`~`ST-09`, `ROL-01`~`ROL-05`
- **의존**: 12
- **설명**: `content/reviews/*.review.yaml`을 읽어 승인 여부를 판정하고, 승인 항목만으로 `public/data/` 9개 파일을 만든다. `content/glossary.yaml`·`content/courses.yaml` 형식도 정한다.

**완료 조건**
- [x] `AUTHOR_SELF_CHECK` 통과 + `CROSS_CHECK_APPROVER` `APPROVED` + contentHash 일치일 때만 릴리스에 포함된다. 승인 뒤 YAML이 바뀌면 제외된다(테스트)
- [x] 이견 기록(`CHANGES_REQUESTED`/`REJECTED`)이 있으면 `OWNER_FINAL` 결정 전까지 제외된다
- [x] 릴리스에 `G3_RELEASE` 기록이 필요하며, 기본값으로 기획 어시스턴트(`CROSS_CHECK_APPROVER`)가 릴리스 리포트를 확인해 남긴다 [기본값 적용, 변경 가능]
- [x] `manifest.json`에 contentVersion, builtAt, sourceSnapshotDate, masterSetId, 건수, 파일별 sha256·크기, 제외 ID, 출처가 들어간다
- [x] 4.2절 크기 예산을 넘으면 빌드가 실패한다
- [x] 가상 픽스처 1개로 전체 빌드가 끝까지 돌고 계약 테스트(`tests/contract`)가 통과한다. 픽스처는 `public/data`에 들어가지 않는다
- [x] pytest 90% 이상

### 작업 14. Gemini 초안 도구 (선택)
- **레이어**: 데이터 전처리
- **근거**: `CP-06`, `AI-01`~`AI-04`, `AI-09`, `PQ-05`, 도메인 `BR-20`, `BR-21`
- **의존**: 12
- **설명**: `scripts/preprocess/draft_gemini.py`: 한 사건의 쪽별 텍스트 + CSV 행만 넣어 시나리오 YAML 초안(`status: DRAFT`)을 만든다. 키가 없으면 건너뛴다. 실제 API 호출은 테스트에서 가짜로 대체한다.

**완료 조건**
- [ ] `GEMINI_API_KEY`를 로컬 `.env.local`에서만 읽고 로그에 남기지 않는다
- [ ] 출력은 JSON 스키마로 강제되고, 바로 CP-07 검증을 돌려 실패 문장을 표시한다(`AI-02`)
- [ ] 모델 이름·생성 시각·프롬프트 버전이 `authoring`에 기록된다(`AI-04`)
- [ ] 키가 없으면 "건너뜀"으로 끝나고 다른 파이프라인에 영향이 없다
- [ ] pytest 90% 이상(API는 가짜 객체)

### 작업 15. 시나리오 후보 선정
- **레이어**: 콘텐츠
- **근거**: `PQ-06`, `PQ-07`, `FR-20`, 도메인 `BR-06`, `BR-12`, `BR-35`, `BR-37`, `ASM-06`
- **의존**: 10, 11
- **설명**: 원문 있음·텍스트 추출 가능·제외 아님·확정 사건 중에서 MVP 시나리오 30개 + 예비 10개를 고르고 코스 2개(신입 기본, 현장 실천)에 배정한다. 원인·계통·연대·역할(운전원/정비원)이 고르게 섞이도록 한다.

**완료 조건**
- [ ] `content/candidates.md`에 후보 40개(사건 ID, 일자, 호기, 제목 원문, 원인, 쪽 수, 추출 품질, 예상 역할, 예상 핵심 원칙, 선정 이유)가 있다
- [ ] 선정 기준과 분포(원인별·연대별·역할별 건수) 표가 있다
- [ ] 모든 후보가 제외·원문 없음·스캔본·조사중이 아님을 스크립트로 확인했다
- [ ] `content/courses.yaml` 초안(코스 2개, 각 시나리오 순서)이 있다
- [ ] [교차검증] 기획 어시스턴트가 후보 목록을 확인하고 의견을 남겼다

---

## MS-2 콘텐츠 첫 묶음

### 작업 16. 시나리오 배치 1 (1~5번) 작성·자체점검
- **레이어**: 콘텐츠
- **근거**: `CP-06`~`CP-08`, `FR-02`~`FR-07`, `FR-21`, 도메인 `BR-01`~`BR-03`, `BR-10`~`BR-16`, `BR-38`~`BR-40`, `docs/4-style-guide.md` 10절
- **의존**: 13, 15
- **설명**: 후보 1~5번의 시나리오 YAML(브리핑, 타임라인 4~8장, 판단 지점 1~3개, 브레이크포인트, 실제 기록 공개, 원칙·속성 연결, 교훈 카드), 관련 용어(`content/glossary.yaml`)를 쓴다. 원문 PDF를 직접 읽고 인용한다.

**완료 조건**
- [ ] 5개 YAML이 CP-07 검증을 모두 통과한다(리포트 첨부)
- [ ] 각 시나리오의 가상 선택지에 `isFictional: true`가 있고, 피드백 문구가 10절 규칙(정답/오답 표현 없음)을 지킨다
- [ ] 원칙·속성 연결마다 근거 인용·쪽·근거 설명이 있다(`BR-14`). `ORGANIZATIONAL` 속성은 해설에만 쓴다
- [ ] 용어 정의마다 출처 종류(보고서 인용/일반 설명)가 있다
- [ ] 시나리오마다 `AUTHOR_SELF_CHECK` 기록(자체점검 체크리스트: 출처·의미, 교육 메시지·표현, 코드·문구 일치)과 contentHash가 있다
- [ ] 교차검증 요청서(`content/reviews/BATCH-1-request.md`: 시나리오별 요약, 확인할 쪽, 판단이 애매했던 점)가 있다

### 작업 17. 시나리오 배치 2 (6~10번) 작성·자체점검
- **레이어**: 콘텐츠
- **근거**: 작업 16과 같음
- **의존**: 16
- **설명**: 후보 6~10번. 작업 16과 같은 방식.

**완료 조건**
- [ ] 5개 YAML이 CP-07 검증을 모두 통과한다
- [ ] 가상 선택지 표시·피드백 문구·연결 근거·용어 출처가 작업 16 기준을 만족한다
- [ ] 시나리오마다 `AUTHOR_SELF_CHECK` 기록과 contentHash가 있다
- [ ] 교차검증 요청서(`BATCH-2-request.md`)가 있다

### 작업 18. 배치 1·2 교차검증 반영과 첫 릴리스 (10개)
- **레이어**: 콘텐츠 + 데이터
- **근거**: `MS-2`, `CP-08`, `CP-09`, 도메인 `BR-33`, `BR-40`
- **의존**: 16, 17, 그리고 기획 어시스턴트의 교차검증 의견
- **설명**: 교차검증 의견을 반영해 고치고, 승인 기록을 받은 뒤 `npm run data:build`로 10개 시나리오를 릴리스한다.

**완료 조건**
- [ ] 교차검증 의견 항목마다 반영 내용 또는 반영하지 않은 이유가 `content/reviews/BATCH-1-2-response.md`에 있다
- [ ] [교차검증] 10개 모두 `CROSS_CHECK_APPROVER` `APPROVED` 기록이 있고 contentHash가 최신 YAML과 같다
- [ ] 이견이 남은 항목은 사용자 결정(`OWNER_FINAL`)을 받았거나 릴리스에서 뺐다
- [ ] `npm run data:build`가 성공하고 `public/data/scenarios/`에 10개 파일, `manifest.json` 건수 10, 계약 테스트 통과

---

## MS-3 코어 루프

> MS-3 UI 작업은 가상 픽스처(`SCN-FIXTURE`)로 개발·테스트하고, 작업 18이 끝나면 실제 시나리오로도 확인한다.

### 작업 19. 정적 데이터 로더 (`src/data`)
- **레이어**: 데이터(클라이언트)
- **근거**: `NFR-04`, `NFR-09`, `FR-33`, 도메인 `BR-31`, `docs/3-architecture.md` 4.2절·6.1절
- **의존**: 5, 4
- **설명**: manifest·plants·principles·scenarios/index·glossary·courses를 앱 시작 때, 시나리오·lessons·incidents를 필요할 때 받는 로더와 메모리 캐시, 로딩·오류 상태 훅을 만든다.

**완료 조건**
- [ ] 같은 파일은 한 번만 요청한다(캐시 테스트). 시나리오 파일은 플레이 시작 때 받아 끝까지 메모리에 둔다
- [ ] 개발 모드에서 받은 JSON을 스키마로 검증하고, 실패하면 오류 상태를 돌려준다
- [ ] 네트워크 실패 시 재시도 버튼용 상태를 제공한다
- [ ] contentVersion을 노출한다
- [ ] 커버리지 90% 이상

### 작업 20. 시나리오 상태기계 (`src/game/scenarioMachine`)
- **레이어**: 게임 로직
- **근거**: `FR-02`~`FR-07`, `FR-09`, 도메인 `ENT-10`~`ENT-12`, `ENT-15`, `ST-10`~`ST-16`, `docs/3-architecture.md` 6.1절
- **의존**: 5
- **설명**: 순수 함수 `reduce(state, event)`: BRIEFING → TIMELINE → DECISION(n) → BREAKPOINT → REVEAL → RESULT. 이벤트: START, NEXT_CARD, PREV_CARD, CHOOSE, CONFIRM, SELECT_BREAKPOINT, REVEAL, FINISH, EXIT. 세션 기록(`ENT-15`)을 만든다.

**완료 조건**
- [ ] 모든 전이와 잘못된 이벤트 무시를 테스트했다(전이표 기반 테스트)
- [ ] 결과 화면 전에는 원인·정지유형·등급을 상태에서 꺼낼 수 없다(`FR-02`)
- [ ] 세션 기록에 scenarioId, contentVersion, choicesMade, 브레이크포인트 선택, 시각이 들어간다(`BR-31`)
- [ ] 중간 저장한 상태에서 이어하기가 된다(직렬화·역직렬화)
- [ ] 상태기계 전이 → 오디오 큐 이벤트 목록을 함께 내보낸다(`FR-40`; 재생은 작업 40)
- [ ] React·브라우저 API 의존 없음, 커버리지 90% 이상

### 작업 21. 점수·숙련도·판정·오늘의 OE·코스 잠금
- **레이어**: 게임 로직
- **근거**: `FR-01`, `FR-05`, `FR-07`, `FR-18`, `FR-20`, 도메인 `ENT-16`, `VO-14`, `BR-39`, `docs/3-architecture.md` 6.2절
- **의존**: 20
- **설명**: `scoring.ts`·`mastery.ts`(속성 점수 → 원칙 점수, C 등급 제외), `breakpointJudge.ts`(복수 정답), `dailyPick.ts`(KST 날짜 기반 결정적 선택), `courseUnlock.ts`.

**완료 조건**
- [ ] `ORGANIZATIONAL` 속성은 점수에 들어가지 않고 "알아봄"으로만 표시된다
- [ ] 같은 교훈 카드 재획득 시 count만 증가한다
- [ ] 브레이크포인트 판정이 복수 정답(카드·원칙·속성 조합)을 지원한다
- [ ] 오늘의 OE가 같은 KST 날짜에 항상 같은 시나리오이고, 자정(KST) 경계 테스트가 있다
- [ ] 코스 잠금: 앞 시나리오 완료 시 다음이 열린다
- [ ] 커버리지 90% 이상

### 작업 22. 기기 내 저장 (`src/lib/storage`)
- **레이어**: 공용 로직
- **근거**: `FR-09`, `FR-30`, `FR-31`, `RSK-06`, 도메인 `BR-36`, `ENT-14`~`ENT-16`, `docs/3-architecture.md` 6.2절, 11절
- **의존**: 21
- **설명**: localStorage 단일 키 저장, 스키마 버전·마이그레이션, 손상 복구, 내보내기·가져오기 함수(UI는 작업 36).

**완료 조건**
- [ ] 6.2절 구조가 스키마로 검증된다(소리 설정 포함)
- [ ] 마이그레이션 함수 배열과 v0→v1 표본 테스트가 있다
- [ ] 손상된 값은 `opis-edu-game:corrupt-<시각>`으로 보관 후 초기화되고 알림 상태를 돌려준다
- [ ] 가져오기: 1MB 초과·JSON 오류·스키마 오류·`__proto__` 키를 거부한다
- [ ] localStorage 사용 불가(사파리 개인 정보 보호 등) 시 메모리 저장으로 동작하고 안내 상태를 돌려준다
- [ ] 서버로 아무것도 보내지 않는다(네트워크 호출 없음 테스트)
- [ ] 커버리지 90% 이상

### 작업 23. 진행도 Provider와 라우팅 연결
- **레이어**: UI(앱 셸)
- **근거**: `FR-30`, `SCR-01`, `SCR-02`, `docs/3-architecture.md` 6.1절·7.1절
- **의존**: 4, 19, 22
- **설명**: `ProgressProvider`(Context + reducer, 저장 디바운스 300ms), 첫 실행 시 `/welcome` 이동, 플레이 중 탭 숨김·"나가기(저장됨)".

**완료 조건**
- [ ] 첫 실행이면 `/welcome`, 안내 완료 후에는 `/`로 간다
- [ ] 진행도 변경이 300ms 디바운스로 저장되고 새로고침 후 복원된다(RTL + Playwright)
- [ ] 플레이 화면에서 하단 탭이 숨고, 나가기 시 진행이 저장된다
- [ ] 저장 실패·손상 복구 알림이 화면에 텍스트로 뜬다
- [ ] 커버리지 70% 이상

### 작업 24. 첫 실행 안내 (SCR-01)
- **레이어**: UI
- **근거**: `SCR-01`, `FR-35`, `FR-42`, `OOS-02`
- **의존**: 23
- **설명**: 3장 안내(게임 방법, 데이터 출처·교육 보조 자료 안내, 기기 내 저장) + 마지막에 역할 선택(운전원/정비원)과 소리 설정(작업 40에서 실제 연결).

**완료 조건**
- [ ] 3장 문구가 스타일 가이드 10절 규칙을 따르고 "공식 문서가 아님", OPIS 출처, 기기 내 저장을 안내한다
- [ ] 역할 선택이 저장된다(`PQ-07` 기본값)
- [ ] 소리 켜기/끄기 토글 자리가 있고 기본값(켬)이 설정에 저장된다
- [ ] 키보드만으로 끝까지 진행할 수 있다, axe 0건
- [ ] 커버리지 70% 이상

### 작업 25. 홈 (SCR-02)
- **레이어**: UI
- **근거**: `SCR-02`, `FR-01`, `FR-18`
- **의존**: 21, 23
- **설명**: 오늘의 OE 카드, 이어하기, 코스 목록, 원칙 레이더 미니(작업 30 컴포넌트가 나오기 전에는 자리 표시).

**완료 조건**
- [ ] 360px 한 화면에 오늘의 OE·이어하기·코스가 보인다
- [ ] 진행 중 세션이 있을 때만 "이어하기"가 보인다
- [ ] 오늘의 OE 카드에 일자·호기(원문 + 현재 명칭)·역할이 보인다(`PQ-08`)
- [ ] 커버리지 70% 이상, axe 0건

### 작업 26. 브리핑·타임라인 (SCR-03, SCR-04) + 용어 풀이
- **레이어**: UI
- **근거**: `SCR-03`, `SCR-04`, `FR-02`, `FR-03`, `FR-21`, `docs/4-style-guide.md` 7.1·7.2·7.9절
- **의존**: 20, 23
- **설명**: `IncidentBriefCard`, `TimelineCard`, 진행 점, `EvidenceChip`(인용 시트), `GlossaryTerm` 팝오버.

**완료 조건**
- [ ] 브리핑에 원인·정지유형·등급이 나오지 않는다
- [ ] 카드 넘기기가 스와이프·버튼·키보드(←/→) 모두로 된다
- [ ] 근거 칩을 누르면 인용문과 쪽이 시트로 보이고 `Esc`로 닫힌다
- [ ] 용어 탭 시 정의와 출처가 보인다
- [ ] 움직임 줄이기에서 이동 애니메이션이 없다
- [ ] 커버리지 70% 이상, axe 0건

### 작업 27. 판단 지점·피드백 (SCR-05)
- **레이어**: UI
- **근거**: `SCR-05`, `FR-04`, 도메인 `BR-13`, `BR-15`, `BR-38`, `docs/4-style-guide.md` 7.3절·10절
- **의존**: 26
- **설명**: `DecisionChoice` 목록, `FictionalBadge`, 피드백 시트(속성 배지 + 설명).

**완료 조건**
- [ ] 선택지 2~4개, 각 56px 이상, 선택 상태가 색 + 체크 + "선택함" 텍스트로 표시된다
- [ ] 가상 선택지에 "가상 상황" 배지가 보이고 처음 한 번 설명이 나온다
- [ ] 피드백에 속성 코드(`PA1` 형식)와 속성명 원문이 `principles.json` 값 그대로 나온다(테스트로 비교)
- [ ] "정답/오답" 같은 표현이 화면 문구에 없다
- [ ] 커버리지 70% 이상, axe 0건

### 작업 28. 브레이크포인트 (SCR-06)
- **레이어**: UI
- **근거**: `SCR-06`, `FR-05`, `docs/4-style-guide.md` 7.4절
- **의존**: 21, 27
- **설명**: `BreakpointSelector`(지점 라디오 + 원칙 칩 + 선택적 속성 칩)와 비교 결과.

**완료 조건**
- [ ] 지점·원칙을 고르지 않으면 확정 버튼이 비활성이고 이유가 텍스트로 보인다
- [ ] 결과가 검수 해설과 일치/불일치 모두 존중하는 문구로 표시되고 두 지점을 나란히 보여 준다
- [ ] 원칙 칩이 2~5열 그리드로 360px에서 가로 스크롤 없이 보인다
- [ ] 커버리지 70% 이상, axe 0건

### 작업 29. 실제 기록 공개 (SCR-07) + 오류 신고
- **레이어**: UI
- **근거**: `SCR-07`, `FR-06`, `FR-32`, 도메인 `BR-02`, `BR-16`, `OQ-04`, `docs/4-style-guide.md` 7.5절·10.2절
- **의존**: 28
- **설명**: `RevealPanel`: 실제 경과(근거 칩), 분류값, "OPIS 원문 보기", 출처 문구, "내용 오류 신고"(미리 채운 GitHub 이슈 링크: incidentId, contentVersion).

**완료 조건**
- [ ] "여기부터는 실제 기록입니다" 구분선이 있고 가상 내용이 섞이지 않는다
- [ ] 분류값이 OPIS 값 그대로 표시된다
- [ ] "OPIS 원문 보기"가 새 탭(`rel="noopener noreferrer"`)으로 목록 URL을 열고, 일자·호기 검색 안내가 보인다. 열람 여부가 세션에 기록된다(KPI-04용)
- [ ] 오류 신고 링크에 incidentId와 contentVersion이 들어간다
- [ ] 커버리지 70% 이상, axe 0건

### 작업 30. 결과·보상 (SCR-08) + 원칙 레이더
- **레이어**: UI
- **근거**: `SCR-08`, `FR-07`, `FR-18`, 도메인 `BR-39`, `docs/4-style-guide.md` 7.6~7.8절
- **의존**: 21, 29
- **설명**: `LessonCard`, `PrincipleRadar`(SVG 10축 + 표 보기), `PrincipleBadge` 10종, 다음 추천.

**완료 조건**
- [ ] 획득한 교훈 카드가 저장되고 결과 화면에 보인다(중복 시 count 증가 표시)
- [ ] 레이더가 10축이고, C 등급 원칙은 점선 축 + "알아봄"으로 표시된다
- [ ] "표로 보기"에서 같은 정보를 표로 볼 수 있고 SVG에 요약 `aria-label`이 있다
- [ ] 원칙 배지 10종 색이 스타일 가이드 2.2절 토큰과 같다
- [ ] 커버리지 70% 이상, axe 0건

### 작업 31. 코어 루프 E2E
- **레이어**: E2E
- **근거**: `MS-3`, `NFR-01`, `NFR-05`, `NFR-09`, `NFR-10`
- **의존**: 24~30
- **설명**: 픽스처 시나리오(그리고 작업 18 이후 실제 시나리오 1개)로 첫 실행부터 결과까지 완주하는 Playwright 테스트.

**완료 조건**
- [ ] mobile-chrome, mobile-safari, desktop-chrome에서 첫 실행 → 홈 → 플레이 완주 → 결과 → 홈 복귀가 통과한다
- [ ] 플레이 도중 새로고침 후 이어하기가 된다
- [ ] 시나리오를 받은 뒤 네트워크를 끊어도 결과 화면까지 진행된다(`NFR-09`)
- [ ] 키보드만으로 완주하는 데스크톱 테스트가 통과한다
- [ ] 각 단계 화면에서 axe serious·critical 0건

---

## MS-4 MVP 완성

### 작업 32. 교훈 카드 도감 (SCR-09)
- **레이어**: UI
- **근거**: `SCR-09`, `FR-17`, 도메인 `VO-10`, `VO-11`, `VO-14`
- **의존**: 30
- **설명**: 원칙 탭 × 속성 그리드, 미획득 실루엣, 속성 상세(원문 문장).

**완료 조건**
- [ ] 10개 원칙 탭과 40개 속성 진행도가 보이고, C 등급 속성은 "배경" 라벨이 있다
- [ ] 미획득 카드는 실루엣 + 원칙 코드만 보인다
- [ ] 속성 상세의 문장이 `principles.json` 원문과 같다
- [ ] `lessons.json`은 도감 진입 때만 받는다
- [ ] 커버리지 70% 이상, axe 0건

### 작업 33. 원칙·속성 소개 (FR-22)
- **레이어**: UI
- **근거**: `FR-22`, 도메인 `BR-38`, 3.4절
- **의존**: 19, 4
- **설명**: 10원칙·40속성 설명 화면(`/principles`, `/principles/:code`), 출처 표기.

**완료 조건**
- [ ] 원칙 문장·속성명·속성 문장이 원문 그대로이고 출처 "한수원 원자력안전문화 10원칙 및 40속성 (INPO 12-012 기반)"이 보인다
- [ ] 각 속성에서 관련 교훈 카드(획득한 것)로 이동할 수 있다
- [ ] 커버리지 70% 이상, axe 0건

### 작업 34. 사건 아카이브 (SCR-10)
- **레이어**: UI
- **근거**: `SCR-10`, `FR-19`, 도메인 `BR-12`, `BR-35`, `BR-37`, `BR-06`, `PQ-08`
- **의존**: 19, 23
- **설명**: 필터(발전소·호기, 원인, 계통, 정지유형, 연도), 제목 검색, 가상 스크롤 목록, 사건 상세(OPIS 목록 값 + 출처 + 시나리오가 있으면 "플레이").

**완료 조건**
- [ ] 제외 사건이 목록·검색·건수 어디에도 없다(실제 `incidents.json`로 테스트)
- [ ] 필터·검색 조합이 맞게 동작한다(단위 테스트)
- [ ] 원문 없는 사건은 OPIS 목록 값만 보이고 시나리오 버튼이 없다(`BR-37`), 조사중 사건은 "조사중" 배지(`BR-06`)
- [ ] 제목은 원문 그대로, 현재 호기명이 함께 보인다
- [ ] 400건 이상 목록이 360px에서 부드럽게 스크롤된다(가상 스크롤)
- [ ] 커버리지 70% 이상, axe 0건

### 작업 35. 코스 (FR-20)
- **레이어**: UI
- **근거**: `FR-20`, `PQ-06`
- **의존**: 21, 25
- **설명**: 코스 화면(순서·잠금·진행률).

**완료 조건**
- [ ] 코스 2개가 홈과 `/courses/:courseId`에 보이고, 잠긴 시나리오는 이유("앞 시나리오를 먼저 마쳐 주세요")가 텍스트로 보인다
- [ ] 완료 시 다음 시나리오가 열린다(RTL + E2E 1개)
- [ ] 커버리지 70% 이상, axe 0건

### 작업 36. 설정·정보 (SCR-11) + 내보내기·가져오기·초기화
- **레이어**: UI
- **근거**: `SCR-11`, `FR-31`, `FR-33`, `FR-34`, `FR-35`, 도메인 `BR-36`
- **의존**: 22, 23
- **설명**: 접근성 설정(글자 크기·움직임 줄이기·고대비), 진행도 내보내기·가져오기·초기화(확인 대화상자), 데이터 버전·출처(소리 출처 포함), 안내·면책. 소리 설정 UI는 작업 40.

**완료 조건**
- [ ] 글자 크기 3단계, 움직임 줄이기(시스템/켬/끔), 고대비가 즉시 반영·저장된다
- [ ] 내보내기 파일 이름이 `opis-edu-game-progress-YYYYMMDD.json`이고, 가져오기 → 확인 → 복원이 된다(E2E)
- [ ] 잘못된 파일 가져오기 시 원인과 해결 방법이 텍스트로 보인다
- [ ] 초기화는 확인 대화상자 후에만 실행된다
- [ ] contentVersion, sourceSnapshotDate, 출처 목록(OPIS, 한수원 모델, 소리 생성 출처)이 보인다
- [ ] 커버리지 70% 이상, axe 0건

### 작업 37. 소리 재생 모듈 (`src/lib/audio`)
- **레이어**: 공용 로직
- **근거**: `FR-40`, `FR-41`, `NFR-15`, `NFR-16`, `NFR-17`, 도메인 `ENT-20`, `ENT-21`, `BR-43`, `BR-45`, `docs/3-architecture.md` 9.3절
- **의존**: 5, 22
- **설명**: Web Audio 자체 래퍼 `AudioEngine`: 매니페스트 로드, 첫 사용자 동작에서 unlock, 효과음 미리 디코딩, 배경음악 지연 로딩·끊김 없는 루프·교차 페이드, 볼륨(전체·효과음·배경음악), `visibilitychange` 처리, 실패 무시. 소리 파일이 아직 없으므로 테스트용 짧은 무음 픽스처를 쓴다.

**완료 조건**
- [ ] unlock 전에는 어떤 소스도 시작되지 않는다(가짜 AudioContext 테스트)
- [ ] 볼륨·음소거·효과음/배경음악 개별 볼륨이 GainNode에 반영된다
- [ ] 배경음악 전환 시 1초 이내 교차 페이드, 한 번에 한 곡만 디코딩된 상태를 유지한다
- [ ] 페이지가 숨겨지면 배경음악이 멈추고 돌아오면 재개된다
- [ ] 매니페스트·파일 로딩 실패 시 예외 없이 무음으로 계속된다
- [ ] `navigator.audioSession`이 있으면 `type = "ambient"`을 설정한다(없으면 건너뜀)
- [ ] 같은 효과음 80ms 안 재요청은 묶고, 동시 효과음은 최대 2개
- [ ] 커버리지 90% 이상

### 작업 38. 소리 생성 스크립트 (`scripts/audio`, CP-10)
- **레이어**: 소리 생성(로컬 스크립트)
- **근거**: `CP-10`, `AI-10`~`AI-12`, `NFR-16`, `NFR-18`, `NFR-19`, 도메인 `BR-42`, `BR-44`~`BR-46`, `DS-10`, `docs/3-architecture.md` 9.1~9.2절, `docs/4-style-guide.md` 11절
- **의존**: 5
- **설명**: `cli.py`(generate → process → check → publish), `elevenlabs_client.py`(Sound Effects·Music 호출), `postprocess.py`(ffmpeg), `checks.py`, `manifest.py`, `content/audio/cues.yaml` 스키마, 금지어 검사. 실제 API는 테스트에서 가짜로 대체한다. 실제 생성은 작업 39.

**완료 조건**
- [ ] `ELEVENLABS_API_KEY`를 로컬 `.env.local`에서만 읽고, 키·요청 헤더가 로그·파일에 남지 않는다(테스트)
- [ ] 효과음 요청이 `POST /v1/sound-generation`에 `text`, `model_id`, `duration_seconds`, `prompt_influence`, `loop`, `output_format`을 보내고, 배경음악 요청이 `POST /v1/music`에 `prompt`, `music_length_ms`, `model_id`, `force_instrumental: true`를 보낸다(가짜 서버로 검증)
- [ ] 프롬프트 금지어 검사(스타일 가이드 11.5절, 부정문 포함)와 아티스트·곡명 금지 규칙에 걸리면 생성 전에 실패한다
- [ ] 후처리가 라우드니스·true peak·길이·용량 목표를 맞추고, 점검이 범위를 벗어난 파일을 실패로 표시한다(짧은 합성 표본으로 테스트)
- [ ] `publish`는 `content/audio/reviews.yaml`에서 `AUTHOR_SELF_CHECK`·`CROSS_CHECK_APPROVER`·`OWNER_FINAL`이 모두 승인인 후보만 `public/audio/`로 복사하고 매니페스트를 스키마대로 만든다
- [ ] `public/audio/NOTICE.md` 템플릿(생성 출처, 재사용·재배포 허락 없음)이 있다
- [ ] `npm run audio:build`가 동작하고, 원본은 `scripts/audio/.raw/`(git 제외)에만 저장된다
- [ ] pytest 90% 이상

### 작업 39. 오디오 큐 생성과 청취 검수
- **레이어**: 콘텐츠(소리)
- **근거**: `FR-40`, `FR-41`, `NFR-16`, `NFR-18`, `NFR-19`, 도메인 `BR-42`, `BR-44`, `BR-46`, `OQ-16`, PRD `AI-13`, `PQ-10`, `docs/4-style-guide.md` 11.3절·11.6절
- **의존**: 38
- **설명**: 효과음 7개·배경음악 3곡의 프롬프트를 `content/audio/cues.yaml`에 쓰고(11.3절 예시에서 시작), 큐마다 효과음 후보 3개, 배경음악 후보 2개(크레딧 예산, 도메인 `OQ-16`, PRD 8.4절·`AI-13`)를 생성·후처리·점검한다. 기획 어시스턴트 교차검증과 사용자 청취 검수를 거쳐 공개한다.

**완료 조건**
- [ ] 매니페스트 `plan`(Pay as you go, 기본 무료 등급)과 `licenseNote`(비상업 이용, 출처 표기 필요)가 기록됐고, `public/audio/NOTICE.md`와 정보 화면에 출처("elevenlabs.io", "Eleven Music")가 있다(`OQ-16`)
- [ ] 생성 전 크레딧 예산을 확인했다: 효과음 후보 3개·배경음악 후보 2개 기준 약 6,700 크레딧, 잔여 10,000 크레딧. 배경음악은 후보 2개까지만 만든다
- [x] [사용자] 이 게임을 개인 프로젝트로 만드는지(소속 기관 업무가 아닌지), 수익화 계획이 없는지 확인했다(사용자 확인(2026-12-16): 개인 교육용 게임, 개인 이메일로 가입, 수익화 없음). 기관 업무이거나 수익화한다면 유료 구독으로 다시 생성해야 한다(`OQ-16`)
- [ ] 생성 직전 공식 문서로 모델 ID·파라미터를 다시 확인해 기록했다(`AI-12`)
- [ ] 10개 큐 모두 후보가 자동 점검(길이·용량·라우드니스·피크·무음·클리핑·루프 이음새)을 통과했고 `AUTHOR_SELF_CHECK` 기록이 있다
- [ ] 청취용 안내 페이지 또는 목록(큐별 후보 파일, 재생 시점, 함께 보이는 화면 표시)을 만들었다
- [ ] [교차검증] 기획 어시스턴트가 프롬프트·매니페스트·라이선스 메모·`BR-42` 준수를 확인했다
- [ ] [사용자] 11.6절 체크리스트로 청취 검수해 큐마다 후보를 고르고 `OWNER_FINAL` 승인을 남겼다
- [ ] `public/audio/sfx/` 7개, `public/audio/bgm/` 3개, `manifest.json`, `NOTICE.md`가 생성되고 용량 예산(효과음 합계 ≤250KB, 배경음악 합계 ≤3.6MB)을 지킨다
- [ ] 계약 테스트가 오디오 매니페스트를 검증한다

### 작업 40. 소리 연결과 소리 설정 UI
- **레이어**: UI
- **근거**: `FR-40`~`FR-43`, `NFR-15`, `NFR-17`, `SCR-01`, `SCR-11`, 도메인 `BR-43`, `docs/4-style-guide.md` 7.9절·12절
- **의존**: 37, 36, 24, 그리고 작업 39(없으면 무음 픽스처로 진행)
- **설명**: `cueMap.ts`(상태기계 이벤트 → 큐), `useSound()` 훅, 상단 `SoundToggle`, 설정의 전체·효과음·배경음악 볼륨, 온보딩 소리 단계 연결, 화면 구간별 배경음악 전환.

**완료 조건**
- [ ] 스타일 가이드 12절 연결표의 모든 이벤트에서 화면 표시가 먼저(또는 동시에) 나오고, 소리를 꺼도 같은 정보가 보인다(RTL)
- [ ] 첫 사용자 동작 전에는 소리가 나지 않는다(E2E에서 AudioContext 상태 확인)
- [ ] 음소거 버튼(44×44px, 상태 텍스트·`aria-pressed`)과 볼륨 슬라이더(레이블·값 표시)가 동작하고 저장·복원된다
- [ ] 기본값: 전체 켬, 효과음 60%, 배경음악 30%
- [ ] 화면 구간 전환 시 배경음악이 `bgm.title` → `bgm.briefing` → `bgm.reveal`로 바뀐다
- [ ] [사용자] iPhone(무음 스위치 켬/끔)과 Android 실기기에서 소리 동작을 확인해 결과를 `docs/3-architecture.md` 9.3절에 기록했다
- [ ] 커버리지 70% 이상, axe 0건

### 작업 41. 시나리오 배치 3 (11~15번) 작성·자체점검
- **레이어**: 콘텐츠
- **근거**: 작업 16과 같음
- **의존**: 18
- **설명**: 작업 16과 같은 방식. 배치 1·2 교차검증에서 나온 공통 지적을 먼저 반영한다.

**완료 조건**
- [ ] 5개 YAML이 CP-07 검증을 모두 통과한다
- [ ] 가상 선택지 표시·피드백 문구·연결 근거·용어 출처가 작업 16 기준을 만족한다
- [ ] 시나리오마다 `AUTHOR_SELF_CHECK` 기록과 contentHash가 있다
- [ ] 교차검증 요청서(`BATCH-3-request.md`)가 있다

### 작업 42. 시나리오 배치 4 (16~20번) 작성·자체점검
- **레이어**: 콘텐츠
- **근거**: 작업 16과 같음
- **의존**: 41
- **설명**: 작업 16과 같은 방식.

**완료 조건**
- [ ] 5개 YAML이 CP-07 검증을 모두 통과한다
- [ ] 작업 16 기준(가상 표시·문구·근거·용어 출처)을 만족한다
- [ ] 시나리오마다 `AUTHOR_SELF_CHECK` 기록과 contentHash가 있다
- [ ] 교차검증 요청서(`BATCH-4-request.md`)가 있다

### 작업 43. 시나리오 배치 5 (21~25번) 작성·자체점검
- **레이어**: 콘텐츠
- **근거**: 작업 16과 같음
- **의존**: 42
- **설명**: 작업 16과 같은 방식.

**완료 조건**
- [ ] 5개 YAML이 CP-07 검증을 모두 통과한다
- [ ] 작업 16 기준을 만족한다
- [ ] 시나리오마다 `AUTHOR_SELF_CHECK` 기록과 contentHash가 있다
- [ ] 교차검증 요청서(`BATCH-5-request.md`)가 있다

### 작업 44. 시나리오 배치 6 (26~30번) 작성·자체점검
- **레이어**: 콘텐츠
- **근거**: 작업 16과 같음
- **의존**: 43
- **설명**: 작업 16과 같은 방식. 30개 전체의 원칙·원인·역할 분포를 함께 보고한다.

**완료 조건**
- [ ] 5개 YAML이 CP-07 검증을 모두 통과한다
- [ ] 작업 16 기준을 만족한다
- [ ] 시나리오마다 `AUTHOR_SELF_CHECK` 기록과 contentHash가 있다
- [ ] 30개 분포 표(원칙·원인·연대·역할)와 교차검증 요청서(`BATCH-6-request.md`)가 있다

### 작업 45. 배치 3~6 교차검증 반영과 MVP 릴리스 (30개)
- **레이어**: 콘텐츠 + 데이터
- **근거**: `MS-4`, `CP-08`, `CP-09`, `PQ-06`, 도메인 `BR-33`, `BR-40`
- **의존**: 41~44, 그리고 기획 어시스턴트의 교차검증 의견
- **설명**: 작업 18과 같은 방식으로 20개를 더 승인받아 30개를 릴리스하고, 코스 2개를 확정한다.

**완료 조건**
- [ ] 교차검증 의견마다 반영 내용 또는 이유가 응답서에 있다
- [ ] [교차검증] 30개 모두 `CROSS_CHECK_APPROVER` `APPROVED` 기록이 있고 contentHash가 최신이다
- [ ] 이견 항목은 사용자 결정을 받았거나 릴리스에서 뺐다(30개에 못 미치면 예비 후보로 채우고 보고)
- [ ] `content/courses.yaml` 확정, `npm run data:build` 성공, `manifest.json` 시나리오 건수 30, 계약 테스트 통과
- [ ] [교차검증] `G3_RELEASE` 기록이 있다

### 작업 46. 접근성 점검 (WCAG 2.2 AA)
- **레이어**: UI + E2E
- **근거**: `NFR-05`, `NFR-17`, `FR-34`, `docs/4-style-guide.md` 9절
- **의존**: 31~36, 40
- **설명**: 모든 화면 axe 검사, 키보드·포커스·스크린리더 레이블·200% 확대·고대비 점검, 결과 보고서 `docs/a11y-report.md`.

**완료 조건**
- [ ] 모든 라우트에서 axe serious·critical 0건(3개 프로젝트)
- [ ] 키보드만으로 모든 기능 사용 가능, 포커스가 가려지지 않음(2.4.11)
- [ ] 200% 확대·글자 크기 125%에서 가로 스크롤 없음
- [ ] 소리를 끈 상태에서 전체 흐름 E2E 통과
- [ ] VoiceOver(iOS) 또는 TalkBack(Android)로 플레이 1회 점검한 결과가 보고서에 있다 [사용자 또는 Claude Code가 가능한 범위]

### 작업 47. 성능·용량 예산 점검
- **레이어**: 인프라 + UI
- **근거**: `NFR-03`, `NFR-04`, `NFR-16`, 도메인 `OQ-09`
- **의존**: 45, 40
- **설명**: 번들 크기, 초기 JSON 합계, 소리 용량, Lighthouse 모바일 점검.

**완료 조건**
- [ ] 초기 로딩 JSON 합계 300KB(gzip) 이하, 시나리오 파일 각 50KB 이하를 검사하는 테스트가 있다
- [ ] 소리 용량 예산 검사 테스트가 있다
- [ ] 첫 화면 JS(gzip) 크기와 라우트별 분할 결과를 보고했다
- [ ] Lighthouse 모바일(느린 4G 흉내)에서 LCP 2.5초 이하 또는 원인·개선안을 보고했다

### 작업 48. 보안·공개 저장소 점검
- **레이어**: 서버 + 전체
- **근거**: `NFR-06`, `NFR-07`, 도메인 `BR-23`, `BR-34`, `BR-45`, `docs/3-architecture.md` 11절
- **의존**: 45, 40
- **설명**: `security-auditor` 에이전트로 비밀값·의존성·CSP·외부 링크·가져오기 입력 검증을 점검한다.

**완료 조건**
- [ ] 저장소 전체(히스토리 포함) 비밀 스캔 결과 키 0건
- [ ] `npm audit --omit=dev` high 이상 0건(있으면 조치 또는 사유 기록)
- [ ] 프로덕션 빌드에서 CSP 위반이 콘솔에 없다(E2E)
- [ ] 서드파티 스크립트·추적 없음, 외부 링크 `rel` 속성 확인
- [ ] 점검 결과 `docs/security-report.md`

### 작업 49. Cloud Run 배포 확인
- **레이어**: 인프라
- **근거**: `NFR-13`, `MS-4`
- **의존**: 46, 47, 48
- **설명**: AI Studio에서 Pull Changes 후 Cloud Run으로 배포하고 배포 URL에서 스모크 테스트를 한다.

**완료 조건**
- [ ] [사용자] AI Studio에서 최신 커밋을 Pull Changes 하고 Cloud Run 배포를 마쳤다
- [ ] 배포 URL에서 `/api/health`가 contentVersion을 돌려주고, Playwright 스모크(홈 → 시나리오 1개 완주)가 통과한다
- [ ] 배포 응답에 보안 헤더가 있다
- [ ] 배포 절차와 결과를 `docs/3-architecture.md` 12.3절과 README에 기록했다

---

### 작업 52. 홈 화면 설치 (FR-44)
- **레이어**: UI(`index.html`, `src/index.css`, `src/app/AppShell.tsx`) + 서버(`server/staticCache.ts`) + 정적 자산(`public/`) + 문서
- **근거**: `FR-44`, `NFR-01`, `NFR-13`, `docs/3-architecture.md` 7.2절, 사용자 결정(2026-12-16)
- **의존**: 4(앱 셸), 3(서버)
- **설명**: 폰 홈 화면에 설치할 수 있게 웹 앱 매니페스트, 아이콘(임시 디자인, `scripts/pwa/make_icons.py`로 재생성), iOS 메타, 앱처럼 보이는 CSS(overscroll 차단, 탭 하이라이트 제거, `100dvh`, safe area, `display-mode: standalone`)를 넣는다. 서비스 워커는 넣지 않는다(7.2절 결정). 오프라인 플레이는 `FR-24`(Next).

**완료 조건**
- [x] `public/manifest.webmanifest`가 `FR-44` ① 필드를 가지며 Vitest가 파싱·검증한다(`tests/pwaManifest.test.ts`)
- [x] 아이콘 192·512·maskable 512·apple-touch 180이 선언 크기대로 존재한다(Vitest, PNG 헤더 검사)
- [x] `index.html`에 manifest 링크, `theme-color`, `apple-touch-icon`, `apple-mobile-web-app-capable` 메타
- [x] 프로덕션 서버가 `/manifest.webmanifest`를 `application/manifest+json`, `no-cache`로 서빙한다(supertest)
- [x] 앱처럼 보이는 CSS(overscroll 차단, 탭 하이라이트 제거, `touch-action: manipulation`, 탭 `user-select: none`, `100dvh`, safe area, standalone)가 기존 디자인 토큰을 바꾸지 않고 적용됐다
- [x] E2E(chromium): 매니페스트 링크·아이콘이 풀리고 콘솔·CSP 오류가 없다
- [ ] [사용자] 배포된 Cloud Run URL에서 Android Chrome "앱 설치"와 iOS Safari "홈 화면에 추가"로 실제 설치를 확인한다(서비스 워커 없이 "앱 설치"가 뜨는지 포함. 안 뜨면 7.2절 대비책의 최소 서비스 워커 추가)

## MS-5 파일럿

### 작업 50. 파일럿 지표 내보내기·집계
- **레이어**: 공용 로직 + 스크립트
- **근거**: `KPI-01`, `KPI-03`, `KPI-04`, `PQ-03`, `FR-31`, 도메인 `BR-36`
- **의존**: 36, 45
- **설명**: 진행도 파일에 방문일(`pilot.visitDays`)·원문 열람 여부가 들어가는지 확인하고, `scripts/pilot/aggregate.py`로 여러 내보내기 파일을 집계한다. 설정 화면에 "파일럿 설문 링크"(설정값, 기본 비어 있음)를 둔다.

**완료 조건**
- [ ] 내보내기 파일에 시작·완료 세션, 방문일, 원문 열람 여부가 들어가고 개인 식별 정보는 없다
- [ ] `aggregate.py`가 파일 폴더를 읽어 KPI-01(완료율), KPI-03(7일 내 재방문), KPI-04(원문 열람 경험) 표를 CSV·Markdown으로 낸다(가상 표본 파일로 테스트)
- [ ] 잘못된·중복 파일을 건너뛰고 보고한다
- [ ] pytest 90% 이상

### 작업 51. 파일럿 준비물
- **레이어**: 문서
- **근거**: `MS-5`, `KPI-02`, `KPI-05`, `KPI-06`, `PQ-03`
- **의존**: 49, 50
- **설명**: 사전·사후 퀴즈와 설문(SUS 포함) 문항, 참가자 안내(기기 내 저장·내보내기 방법), 운영 체크리스트, 릴리스 노트를 쓴다.

**완료 조건**
- [ ] `docs/pilot/survey.md`: 사전·사후 원칙·속성 식별 퀴즈(`principles.json` 원문 사용), SUS 10문항, 자유 의견
- [ ] `docs/pilot/participant-guide.md`: 접속, 진행, 내보내기 파일 제출 방법(개인정보 없음 안내)
- [ ] `docs/pilot/operations.md`: 일정, 오류 신고 처리(KPI-05), 집계 절차(작업 50)
- [ ] 릴리스 노트(`docs/pilot/release-notes.md`): contentVersion, 시나리오 30개 목록, 알려진 문제

---

## 변경 이력

| 버전 | 날짜 | 변경 |
|---|---|---|
| v0.1 | 2026-12-16 | 최초 작성: 작업 51개(MS-0 1~4, MS-1 5~15, MS-2 16~18, MS-3 19~31, MS-4 32~49, MS-5 50~51), 소리 작업 37~40 포함 |
| v0.2 | 2026-12-16 | 작업 11 제외 목록 4건, 2016-07-25 유지 확인 추가; 작업 39 의존·완료 조건에 Pay as you go 이용 조건·크레딧 예산 반영 |
| v0.3 | 2026-12-16 | 작업 39의 사용자 확인 항목 완료(개인·비수익·개인 이메일) |
| v0.4 | 2026-12-16 | 작업 1 완료 조건 추가(번호 변경 없음): Import 전 `data-src/` 위치 확인, 파일 수·바이너리 해시 기록, Force push 전 파일 수 확인, push 후 바이너리 비교, 빌드 스크립트 Python 비의존·`PORT`. 근거: AI Studio 파일 1,000개 제한·바이너리 손상 보고(`docs/3-architecture.md` 12.4절). 교차검토 반영: 선행 문서 버전(도메인 v0.7, PRD v0.6, 스타일 v0.3), 작업 1·13·20·22 근거에 새 ID(`RSK-13`, `PQ-11`, `ST-`, `ROL-`, `FR-09`), 작업 4 글꼴 3종·AI 느낌 점검표 추가: 작업 1의 `data-src/` 위치 확인 완료(PRD `PQ-11`), 작업 6 설명에 별도 저장소 링크. |
| v0.5 | 2026-12-16 | 작업 52 추가(홈 화면 설치, `FR-44`, MS-4, 번호 변경 없음). 사유: 사용자 요청 — 폰 홈 화면 설치 |
