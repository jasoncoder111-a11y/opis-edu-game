# 테스트 픽스처 (`tests/fixtures/`)

UI·E2E·계약 테스트에 쓰는 **가상** 데이터를 둔다(도메인 `BR-01`, `docs/3-architecture.md` 10절).

## 규칙

- 실제 사건의 사실·수치·원인·호기명을 꾸며 넣지 않는다. 실제 사건 데이터는 `public/data/`만 정본이다.
- 가상 시나리오는 ID를 `SCN-FIXTURE`로, 제목은 반드시 **`[테스트용 가상 사건]`**으로 시작한다.
  `tests/fixtures.test.ts`가 이 표시를 검사한다.
- 픽스처는 게임 화면에 노출되는 릴리스 데이터(`public/data/`)에 넣지 않는다.

## 파일

| 파일 | 내용 | 상태 |
|---|---|---|
| `scenarios/SCN-FIXTURE.json` | 가상 시나리오 1개 자리 | 자리 표시. 시나리오 형식이 정해지는 작업 5(JSON 스키마)·작업 12(시나리오 소스 형식) 뒤 작업 19에서 실제 형식으로 채운다 |
| `release/data/` | 가상 저장소(`scripts/preprocess/tests/fakerepo.py`, 연도 2099·`가상N호기`)로 끝까지 돌린 릴리스 빌드 결과(작업 13). `tests/contract/fixtureRelease.test.ts`가 스키마로 검증하고 `scripts/preprocess/tests/test_release.py`가 빌드 결과와 바이트 단위로 대조한다 | 생성물. 손으로 고치지 않고 `UPDATE_RELEASE_FIXTURE=1 python3 -m pytest scripts/preprocess/tests/test_release.py`로 다시 만든다 |
