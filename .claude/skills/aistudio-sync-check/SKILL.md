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
   - **AI Studio 커밋의 대량 삭제 확인**: `git diff --stat --diff-filter=D HEAD..@{u}`로 원격 커밋이 지운 파일을 본다. `data-src/`·`src/`·`docs/`·`.claude/` 파일이 지워졌다면 AI Studio 파일 1,000개 제한 때문일 수 있으니 **실패**로 보고하고 pull하지 않는다.
   - **바이너리 손상 확인**: `git diff --stat HEAD..@{u} -- '*.pdf' '*.hwp' '*.mp3' '*.woff2' '*.png' '*.jpg' '*.webp'`. AI Studio가 만든 커밋이 바이너리를 바꿨다면 손상 보고가 있으므로(`docs/3-architecture.md` 12.4절) **실패**로 보고한다. 의도된 변경인지 사용자에게 확인한다.
2. **AI Studio 호환 구조 확인**
   - 루트에 `package.json`이 있고 `frontend/`·`backend/`로 분리된 앱 구조가 없는지
   - `package.json`에 `dev`(예: `tsx server.ts`), `build`, `start` 스크립트가 있는지
   - `server.ts`가 포트 3000, `0.0.0.0`으로 뜨고, 개발 시 Vite 미들웨어, 프로덕션 시 `dist/` 정적 서빙 + SPA fallback을 하는지
   - `metadata.json`이 있고 JSON으로 유효한지
   - `vite.config.ts`의 `DISABLE_HMR` 처리가 유지되는지
   - `server.ts`가 `process.env.PORT`(없으면 3000)를 따르는지, 또는 AI Studio가 정한 형태를 유지하는지
   - `package.json`의 `build`·`start`·`postinstall`·`prepare`가 Python(`python3`, `pytest`)을 호출하거나 `data-src/`를 읽지 않는지
   - `metadata.json`의 `requestFramePermissions`에 불필요한 권한(camera, microphone, geolocation 등)이 없는지
   - `npm run lint`, `npm run build`가 성공하는지(의존성이 설치되어 있을 때)
   - **파일 수**: `git ls-files | wc -l`이 1,000 미만인지(800 이상이면 주의, 1,000 이상이면 실패). AI Studio 가져오기·Pull은 1,000개까지만 받고 알파벳 순서 뒤쪽(`src/`, `server.ts`, `vite.config.ts`)이 먼저 빠진다는 보고가 있다
3. **비밀 정보 확인**
   - 추적 중인 파일에 `.env`(단 `.env.example` 제외), 키 파일, API 키로 보이는 문자열(`AIza...` 등)이 있는지 `git ls-files`와 검색으로 확인한다. 값이 발견되면 값은 출력하지 말고 파일 경로와 줄 번호만 보고한다.
   - 클라이언트 코드(`src/`)에서 `GEMINI_API_KEY`, `ELEVENLABS_API_KEY`, `process.env`, `import.meta.env`로 비밀을 읽는지 확인한다. 앱 코드(`src/`, `server.ts`, `server/`)가 ElevenLabs API(`api.elevenlabs.io`)를 호출하지 않는지 확인한다(로컬 `scripts/audio/`만 허용).
   - `.gitignore`에 `.env*`, `!.env.example`이 있는지 확인한다.
   - 원격(AI Studio) 커밋에 `.env`, `.claude/settings.local.json`처럼 `.gitignore` 대상 파일이 들어왔는지 확인한다(AI Studio 내보내기가 `.gitignore`를 무시했다는 보고가 있다).
4. **데이터 원칙 확인**
   - 앱 런타임 코드가 PDF 파싱이나 OPIS 사이트 요청을 하지 않고 `public/data/` 정적 JSON과 `public/audio/` 파일을 쓰는지
   - `data-src/opis/opis_30yrs_list.csv`가 커밋돼 있고 `data-src/opis/reports/`(별도 저장소 링크, 도메인 `BR-41`·PRD `PQ-11`)는 커밋되지 않았는지, 반대로 DB·캐시(`scripts/preprocess/.cache/`, `scripts/audio/.raw/`)·키 파일이 추적되지 않는지
   - 100MB를 넘는 파일이 없는지(`git ls-files -z | xargs -0 du -m` 등으로 확인)
   - `public/audio/manifest.json`의 모든 항목이 승인 기록(`content/audio/reviews.yaml`)과 맞는지

### 보고 형식

- 항목별 결과: 통과 / 주의 / 실패
- 실패·주의 항목: 근거(파일 경로, 줄)와 권장 조치
- 원격 변경 여부: pull 필요 / 불필요
- 자동으로 수정하거나 push하지 않는다.
