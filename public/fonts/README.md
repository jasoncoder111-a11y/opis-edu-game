# 글꼴 (자체 호스팅, docs/4-style-guide.md 3절)

| 파일 | 출처 | 라이선스 |
|---|---|---|
| `PretendardVariable-subset.woff2` | Pretendard 1.3.9 공식 릴리스(github.com/orioncactus/pretendard) `PretendardVariable.woff2`. 한글 KS X 1001 2,350자 + ASCII + 일반 문장부호, wght 400~700 | SIL OFL 1.1 (`OFL-Pretendard.txt`) |
| `MaruBuri-SemiBold-subset.woff2` | 마루 부리(NAVER, 사용자 제공 maruburi.zip) `TTF/MaruBuri-SemiBold.ttf`. 한글 KS X 1001 2,350자 + ASCII + 일반 문장부호(· × ‘’“” … — ※ → ★☆○●「」), 힌팅 제거, woff2. 원본 압축 파일에 라이선스 파일이 없어 `OFL-MaruBuri.txt`는 OFL 1.1 표준 전문과 NAVER Corporation 저작권 표기로 이 저장소에서 작성했다 | SIL OFL 1.1 (`OFL-MaruBuri.txt`) |
| `IBMPlexMono-Regular-latin.woff2`, `IBMPlexMono-Medium-latin.woff2` | IBM Plex Mono(github.com/google/fonts `ofl/ibmplexmono`), 라틴·숫자·기호만 | SIL OFL 1.1 (`OFL-IBMPlexMono.txt`) |

하위 집합은 fonttools `pyftsubset`(Python API)로 만들었다. woff2는 바이너리이므로 AI Studio 가져오기·push 전후 git blob 해시를 비교한다.
