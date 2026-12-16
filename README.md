# opis-edu-game — 브레이크포인트

국내 원전 사고·고장 기록(KINS OPIS)을 바탕으로 한 **원자력안전문화 교육용 웹 게임**입니다.
실제 사건의 타임라인 카드를 넘기며 판단 지점에서 행동을 고르고, 마지막에 실제 기록과 OPIS 원문을 확인합니다. 한 판은 3~5분입니다.

- 기준: 한수원 원자력안전문화 10원칙·40속성(INPO 12-012 기반)
- 모바일 우선, 데스크톱 웹 지원, 로그인 없음(진행도는 기기에만 저장)
- 개발 환경: Google AI Studio Build ↔ GitHub 동기화, Cloud Run 배포

> 교육 보조 자료이며 공식 문서가 아닙니다. 사건 정보는 OPIS 공개 자료에서 가져오고, 모든 사실 문장에 원문 쪽 번호를 남깁니다.

## 상태

기획 문서 단계입니다. 앱 코드는 아직 없습니다. 첫 작업은 `docs/5-plan.md` 작업 1(AI Studio 골격 Import 검증)입니다.

## 문서

| 문서 | 내용 |
|---|---|
| [docs/1-domain-definition.md](docs/1-domain-definition.md) | 도메인 정의서: 무엇을, 왜 (용어, 엔터티, 규칙, 역할, 상태 전이) |
| [docs/2-prd.md](docs/2-prd.md) | PRD: 어떻게, 언제 (기능·비기능 요구, 추적 매트릭스, 마일스톤) |
| [docs/3-architecture.md](docs/3-architecture.md) | 아키텍처: 저장소 구조, JSON 스키마, 파이프라인, AI Studio 제약 |
| [docs/4-style-guide.md](docs/4-style-guide.md) | 스타일 가이드 「기록철」: 색·글꼴·컴포넌트·사운드 |
| [docs/5-plan.md](docs/5-plan.md) | 작업 계획: 작업 번호와 완료 조건 |
| [CLAUDE.md](CLAUDE.md) | Claude Code 개발 규칙 |
| [data-src/README.md](data-src/README.md) | 원천 자료 출처. 보고서 PDF는 별도 저장소 [opis-edu-data](https://github.com/jasoncoder111-a11y/opis-edu-data) (개발 완료 후 원복) |

## 실행 (앱 골격이 생긴 뒤)

```bash
npm install
npm run dev   # http://localhost:3000
```

## 출처

- KINS 원자력안전정보공개센터(OPIS): https://opis.kins.re.kr
