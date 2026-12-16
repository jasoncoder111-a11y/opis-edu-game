# 글꼴 (자체 호스팅, docs/4-style-guide.md 3절)

| 파일 | 출처 | 라이선스 |
|---|---|---|
| `PretendardVariable-subset.woff2` | Pretendard 1.3.9 공식 릴리스(github.com/orioncactus/pretendard) `PretendardVariable.woff2`. 한글 KS X 1001 2,350자 + ASCII + 일반 문장부호, wght 400~700 | SIL OFL 1.1 (`OFL-Pretendard.txt`) |
| `NotoSerifKR-SemiBold-subset.woff2` | Noto Serif KR(github.com/google/fonts `ofl/notoserifkr`), wght 600 고정, 같은 글자 집합. **마루 부리 SemiBold의 대체**(가이드 3절 대안) — 개발 환경에서 NAVER 배포 사이트에 접근할 수 없어 대체함. 마루 부리를 받으면 같은 방식으로 하위 집합을 만들어 교체 | SIL OFL 1.1 (`OFL-NotoSerifKR.txt`) |
| `IBMPlexMono-Regular-latin.woff2`, `IBMPlexMono-Medium-latin.woff2` | IBM Plex Mono(github.com/google/fonts `ofl/ibmplexmono`), 라틴·숫자·기호만 | SIL OFL 1.1 (`OFL-IBMPlexMono.txt`) |

하위 집합은 fonttools `pyftsubset`(Python API)로 만들었다. woff2는 바이너리이므로 AI Studio 가져오기·push 전후 git blob 해시를 비교한다.
