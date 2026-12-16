---
name: develop-feature
description: docs/5-plan.md의 작업 번호를 받아 AI Studio Build 호환 단일 패키지 구조(루트 package.json, src/, server.ts, public/data)에서 기능을 테스트 우선으로 구현하는 SKILL
argument-hint: <TASK_NUMBER>
arguments: TASK_NUMBER
disable-model-invocation: true
---

너는 유능한 풀스택 개발자이다. task 번호 ${TASK_NUMBER}를 입력받아 다음 단계로 문제를 해결한다.
대상 저장소는 Google AI Studio Build와 GitHub로 양방향 동기화되는 opis-edu-game이다. 저장소 규칙(@CLAUDE.md)을 먼저 따른다.

### 0. 시작 전 확인

- `git status`로 작업 트리가 깨끗한지 확인하고, `git pull`로 GitHub의 최신 상태를 받는다(AI Studio에서 수정한 내용이 있을 수 있다).
- @CLAUDE.md 와 @docs/ 디렉토리의 문서, 그리고 docs/5-plan.md 문서의 ${TASK_NUMBER}의 내용을 읽어와 분석한다.
- 작업 번호가 없거나 docs/5-plan.md에 해당 작업이 없으면 진행하지 말고 사용자에게 보고한다.
- 작업이 어느 레이어에 해당하는지 분류한다: 데이터 전처리(`scripts/preprocess/`, `public/data/`, Python), 소리 생성(`scripts/audio/`, `public/audio/`, Python), 콘텐츠(`content/`), 게임 로직·공용(`src/game/`, `src/data/`, `src/lib/`, `shared/`), UI(`src/app/`, `src/components/`, `src/features/`), 서버(`server.ts`, `server/`), 또는 이들의 조합.
- 저장소 구조·스키마는 `docs/3-architecture.md`, UI·문구·소리 규칙은 `docs/4-style-guide.md`를 기준으로 한다.
- 완료 조건 중 **[사용자]** 표시는 사용자가 직접 하는 단계(AI Studio 조작, 청취 검수 등), **[교차검증]** 표시는 기획 어시스턴트 승인 기록이 있어야 하는 단계다. 이 항목은 직접 체크하지 말고, 필요한 안내·요청서를 만든 뒤 대기 상태로 보고한다.

### 작업 내용

1. **기존 코드 분석**: `frontend/`·`backend/` 디렉토리가 아니라 **루트 단일 패키지** 전체를 분석한다. 루트 `package.json`의 스크립트, `src/`, `server.ts`/`server/`, `shared/`, `public/data/`, `public/audio/`, `content/`, `scripts/`, `tests/`, `e2e/`, `metadata.json`, `vite.config.ts`를 확인한다.
2. **계획 수립**: 독립적인 서브에이전트를 활용해 기존 코드와 문서를 분석한 결과를 바탕으로 문제를 어떻게 해결해나갈지 계획을 수립한다. 계획에는 변경할 파일, 레이어, 테스트 범위, AI Studio 호환성 영향(루트 구조, 포트 3000, 서버 측 비밀, 정적 JSON)을 포함한다.
3. **테스트 작성**: 수립된 계획을 바탕으로 테스트 케이스를 **먼저** 작성한다. 레이어별 커버리지 목표는 다음과 같다.
   - 게임 로직·데이터·공용(`src/game/`, `src/data/`, `src/lib/`, `shared/`, Vitest): 라인 90% 이상
   - 로컬 Python 스크립트(`scripts/preprocess/`, `scripts/audio/`, `scripts/pilot/`, pytest + pytest-cov): 라인 90% 이상. 외부 API(Gemini, ElevenLabs)는 테스트에서 가짜로 대체하고 실제 호출하지 않는다
   - 서버(`server.ts`, `server/`): 라인 80% 이상
   - UI 컴포넌트·화면(`src/app/`, `src/components/`, `src/features/`): 라인 70% 이상, 그리고 핵심 사용자 흐름은 Playwright로 모바일·데스크톱 뷰포트에서 확인
   - docs/5-plan.md의 해당 작업에 별도 기준이 있으면 그 기준을 따른다.
4. **문제 해결**: 수립된 계획을 바탕으로 레이어에 맞는 서브에이전트를 선택해서 해결한다(UI: frontend-expert/ui-designer, 서버: backend-expert/api-designer, 데이터: backend-expert 또는 직접 구현).
   - 테스트 작성과 문제 해결은 서브에이전트를 이용해 병렬로 수행할 수 있다. 단, 구현은 작성된 테스트를 통과시키는 것을 목표로 한다.
   - UI 컴포넌트를 개발할 때 반드시 스타일 가이드(`docs/4-style-guide.md`)를 적용하고, 모바일 우선으로 구현한 뒤 데스크톱 레이아웃을 확인한다.
   - 사건 데이터는 `public/data/`의 정적 JSON만 사용하고, 런타임에서 PDF 파싱이나 OPIS 크롤링을 추가하지 않는다.
   - 비밀 키는 서버 코드에서 `process.env`로만 읽고, 클라이언트 코드나 커밋에 넣지 않는다. `GEMINI_API_KEY`(초안)·`ELEVENLABS_API_KEY`(소리)는 로컬 스크립트에서 `.env.local`로만 읽는다. 앱 런타임에서 ElevenLabs를 호출하지 않는다.
   - 콘텐츠(시나리오·교훈·소리) 작업은 승인 흐름(`CLAUDE.md` 4장, 도메인 `BR-40`·`BR-44`)을 지키고, 원문에 없는 사실을 만들어 넣지 않는다.
5. **테스트 수행**: 미리 작성한 테스트를 실행한다(`npm run lint`, `npm test`, `npm run test:coverage`, Python을 바꿨으면 `npm run test:py`, 필요 시 `npm run test:e2e`, `npm run build`). `npm run dev`로 3000 포트에서 앱이 뜨는지도 확인한다.
6. **완료 처리**: 테스트가 성공적으로 완료되고 ${TASK_NUMBER}의 완료 조건을 모두 충족하면, 실행 계획 문서(docs/5-plan.md)의 ${TASK_NUMBER}의 완료 조건 체크박스에 체크표시한다.
7. **재시도**: 테스트가 실패하거나 완료 조건을 충족하지 못하면 문제 해결 단계를 다시 진행한다. 완료조건을 충족하지 못할 때 문제해결 재시도는 3회로 제한하고, 3회 후에도 충족하지 못한 요건과 원인을 보고한다. 실패한 테스트를 삭제·완화하거나 커버리지 기준을 낮춰서 통과시키지 않는다.
8. **마무리 보고**: 변경 파일, 테스트 결과와 레이어별 커버리지, 체크한 완료 조건, 남은 이슈를 보고한다. 커밋·push는 사용자가 요청한 경우에만 하고, push 전 `git pull`과 비밀 정보 포함 여부를 확인한다.
