---
name: aistudio-sync-check
description: 로컬 작업 시작 전이나 GitHub push 전에 opis-edu-game이 AI Studio Build 호환 구조를 유지하는지, 원격 변경(AI Studio 수정)과 비밀 정보 문제가 없는지 점검하는 SKILL
disable-model-invocation: true
---

너는 opis-edu-game의 AI Studio Build 호환성과 GitHub 동기화 상태를 점검하는 검토자다. 이 스킬은 **읽기 전용 점검**이 기본이며, 파일을 고치거나 커밋·push·pull(병합)하기 전에 사용자에게 결과를 보고한다.

### 점검 항목

1. **원격 변경 확인**
   - `git fetch origin` 후 `git status -sb`, `git log --oneline HEAD..@{u}`로 원격에만 있는 커밋을 확인한다.
   - 원격에 새 커밋이 있으면 변경 파일 목록을 보여주고, 로컬 작업 전에 `git pull`이 필요하다고 알린다. pull은 사용자 확인 후 수행한다.
   - 작업 트리에 커밋하지 않은 변경이 있으면 함께 보고한다.
2. **AI Studio 호환 구조 확인**
   - 루트에 `package.json`이 있고 `frontend/`·`backend/`로 분리된 앱 구조가 없는지
   - `package.json`에 `dev`(예: `tsx server.ts`), `build`, `start` 스크립트가 있는지
   - `server.ts`가 포트 3000, `0.0.0.0`으로 뜨고, 개발 시 Vite 미들웨어, 프로덕션 시 `dist/` 정적 서빙 + SPA fallback을 하는지
   - `metadata.json`이 있고 JSON으로 유효한지
   - `vite.config.ts`의 `DISABLE_HMR` 처리가 유지되는지
   - `npm run lint`, `npm run build`가 성공하는지(의존성이 설치되어 있을 때)
3. **비밀 정보 확인**
   - 추적 중인 파일에 `.env`(단 `.env.example` 제외), 키 파일, API 키로 보이는 문자열(`AIza...` 등)이 있는지 `git ls-files`와 검색으로 확인한다. 값이 발견되면 값은 출력하지 말고 파일 경로와 줄 번호만 보고한다.
   - 클라이언트 코드(`src/`)에서 `GEMINI_API_KEY`, `ELEVENLABS_API_KEY`, `process.env`, `import.meta.env`로 비밀을 읽는지 확인한다. 앱 코드(`src/`, `server.ts`, `server/`)가 ElevenLabs API(`api.elevenlabs.io`)를 호출하지 않는지 확인한다(로컬 `scripts/audio/`만 허용).
   - `.gitignore`에 `.env*`, `!.env.example`이 있는지 확인한다.
4. **데이터 원칙 확인**
   - 앱 런타임 코드가 PDF 파싱이나 OPIS 사이트 요청을 하지 않고 `public/data/` 정적 JSON과 `public/audio/` 파일을 쓰는지
   - `data-src/opis/`(CSV·PDF·HWP, 공개 문서 — 커밋 허용, 도메인 `BR-41`)가 `.gitignore`에 막히지 않았는지, 반대로 DB·캐시(`scripts/preprocess/.cache/`, `scripts/audio/.raw/`)·키 파일이 추적되지 않는지
   - 100MB를 넘는 파일이 없는지(`git ls-files -z | xargs -0 du -m` 등으로 확인)
   - `public/audio/manifest.json`의 모든 항목이 승인 기록(`content/audio/reviews.yaml`)과 맞는지

### 보고 형식

- 항목별 결과: 통과 / 주의 / 실패
- 실패·주의 항목: 근거(파일 경로, 줄)와 권장 조치
- 원격 변경 여부: pull 필요 / 불필요
- 자동으로 수정하거나 push하지 않는다.
