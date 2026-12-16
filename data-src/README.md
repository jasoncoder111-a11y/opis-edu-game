# data-src — 원천 자료 (OPIS 공개 문서)

이 폴더는 게임 데이터의 **원천 자료**다. 앱은 이 파일을 런타임에 읽지 않는다. 로컬 전처리(`scripts/preprocess/`)가 이 자료를 읽어 `public/data/*.json`을 만든다(도메인 `BR-30`, `BR-32`).

## 출처

| 항목 | 값 |
|---|---|
| 사건 목록·보고서 출처 | KINS 원자력안전정보공개센터(OPIS) 원전 사고·고장 현황 — https://opis.kins.re.kr/accident/SearchAccidentFailPresent.do |
| 원전 기본정보 출처 | OPIS 원전운전현황 — https://opis.kins.re.kr/operation/SearchNationNuclearOperationPresent.do (값은 `docs/1-domain-definition.md` 부록 A에 정리, 2026-12-16 확인) |
| 성격 | 공개 문서(도메인 `BR-41`). 정본 CSV는 이 저장소에 커밋. **보고서 PDF·HWP 396개는 개발 기간 동안 별도 저장소 [opis-edu-data](https://github.com/jasoncoder111-a11y/opis-edu-data)에 보관**하고 개발 완료 후 이 폴더로 원복한다(사용자 결정 2026-12-16, PRD `PQ-11`) |
| 내려받은 날짜 | 확인된 기록 없음. 사용자 PC의 파일 수정일이 모두 2026-10-24이므로 그 무렵 내려받은 것으로 **추정**한다 |
| 저장소로 복사한 날짜 | 2026-12-16 (사용자 PC `opis-assets/data`에서 그대로 복사, 바이트 합계 일치 확인) |

## 보고서 원문 연결 (로컬)

AI Studio Build 가져오기의 파일 수 제한과 바이너리 손상 보고 때문에 보고서는 별도 저장소에 있다(`docs/3-architecture.md` 12.4절). 전처리를 돌릴 PC에서 한 번만 연결한다. 경로는 아래 구성과 같아지고 `.gitignore`에 들어 있어 다시 커밋되지 않는다.

```bash
# 앱 저장소 루트에서
git clone https://github.com/jasoncoder111-a11y/opis-edu-data ../opis-edu-data
ln -s ../../../opis-edu-data/opis/reports data-src/opis/reports
ls data-src/opis/reports   # 원인 폴더 6개가 보이면 성공
```

연결한 뒤 인벤토리와 체크섬을 만든다(작업 6, 로컬 전용).

```bash
python3 -m scripts.preprocess.cli inventory          # → opis/INVENTORY.md, opis/SHA256SUMS, scripts/preprocess/.cache/reports/inventory.json
cd data-src/opis && sha256sum -c SHA256SUMS            # 또는 python3 -m scripts.preprocess.cli checksums --verify
```

`SHA256SUMS`는 CSV와 보고서 396개의 체크섬이다(보고서는 커밋하지 않지만 체크섬은 커밋해 원복·복사 때 손상 여부를 확인한다).

Windows는 `mklink /D data-src\opis\reports ..\..\..\opis-edu-data\opis\reports`(관리자 권한)나 같은 위치로 복사해도 된다.

**원복(개발 완료 후)**: 링크를 지우고 `opis-edu-data/opis/reports`를 이 경로로 복사해 커밋한 뒤 `.gitignore`의 `data-src/opis/reports` 줄을 지운다. 그 전에 추적 파일 합계가 1,000개 미만인지 확인한다.

## 구성

~~~text
data-src/
├── README.md
└── opis/
    ├── opis_30yrs_list.csv        # 정본 사건 목록(도메인 DS-03, BR-35): 472행, 1996-01-23 ~ 2025-09-19
    ├── plants_opis_2026-12-16.csv # 국내 32개 호기 기본정보(도메인 부록 A 표를 글자 그대로 옮김, 작업 8). 값을 고치지 않는다
    ├── SHA256SUMS                 # CSV + 보고서 396개 체크섬(작업 6, 생성물)
    ├── INVENTORY.md               # CSV ↔ 보고서 파일 대조 요약(작업 6, 생성물)
    └── reports/                   # 사건 보고서 원문(도메인 DS-04). 별도 저장소 링크(커밋 안 함). OPIS 원인 분류별 6개 폴더
        ├── 계측 결함/   (PDF 87)
        ├── 기계 결함/   (PDF 90)
        ├── 기타/        (PDF 4, HWP 2)
        ├── 외부 영향/   (PDF 56)
        ├── 인적 오류/   (PDF 71)
        └── 전기 결함/   (PDF 85, HWP 1)
~~~

- 폴더 이름은 OPIS 원인 분류(도메인 `VO-05`)와 같다: 계측 결함=`I_AND_C`, 기계 결함=`MECHANICAL`, 기타=`OTHER`, 외부 영향=`EXTERNAL`, 인적 오류=`HUMAN`, 전기 결함=`ELECTRICAL`. 다만 정본 원인 값은 CSV/OPIS 표기이고, 폴더는 정리용이다(`BR-04`).
- 파일 이름은 `YYYY-MM-DD_사건제목.pdf` 형식이며 OPIS 원래 표기(HTML 엔터티 `&#039;`, `&#034;` 포함)를 그대로 유지한다. 전처리는 엔터티를 디코딩해 CSV 제목과 맞춘다.
- 파일 이름은 유니코드 NFC로 저장했다(macOS에서 NFD였던 2건 정규화).

## 건수

| 구분 | 건수 |
|---|---|
| CSV 행(사건) | 472 |
| CSV "다운로드 완료 여부" = 완료 | 384 |
| 〃 = 완료(HWP) | 3 |
| 〃 = 미등록(OPIS에 원문 없음) | 85 |
| 보고서 파일 | **396** (PDF 393 + HWP 3), 합계 약 358 MiB(375,120,947 바이트), 가장 큰 파일 약 10.8 MiB |

파일 수(396)가 원문이 있는 사건 수(387)보다 많은 것은 한 사건에 보고서가 여러 개인 경우가 있기 때문이다(예: 2016-09-12 경주 지진 관련 점검은 4개 파일). 사건과 파일의 대응은 전처리(CP-01·CP-05)가 일자·제목으로 맞추고, 맞지 않는 파일은 보고서로 남긴다.

GitHub 제한 점검(2026-12-16): 100MB를 넘는 파일 없음, 전체 1GB 미만. Git LFS는 쓰지 않는다.

## 이름을 줄인 파일 (리눅스 파일 이름 길이 255바이트 제한)

| 저장소 파일 이름 | 원래 파일 이름 |
|---|---|
| `reports/외부 영향/2016-09-12_경주지역 지진에 의한 고리본부 지진경보 발생에 따른 점검_3_고리1,3,4,신고리1호기 사건조사보고서.pdf` | `2016-09-12_경주지역 지진에 의한 고리본부 지진경보 발생에 따른 점검(해당호기 _ 고리 1,2,3,4호기 및 신고리 1,2,3호기)_3_고리1,3,4,신고리 1호기 경주지역 지진에 의한 지진경보 발생에 따른 점검(2016.09.12) 사건조사보고서_O.pdf` |
| `reports/외부 영향/2016-09-12_경주지역 지진에 의한 고리본부 지진경보 발생에 따른 점검_4_고리2호기 사건조사보고서.pdf` | `2016-09-12_경주지역 지진에 의한 고리본부 지진경보 발생에 따른 점검(해당호기 _ 고리 1,2,3,4호기 및 신고리 1,2,3호기)_4_고리2호기 경주지역 지진에 의한 지진경보 발생에 따른 점검(2016.09.12) 사건조사보고서_F_OPIS.pdf` |

이 밖에도 파일 5개의 이름이 200바이트를 넘는다(255바이트 이하라 그대로 둠). Windows에서 저장소 경로가 길면 체크아웃이 실패할 수 있으니 짧은 경로에 클론하거나 `git config core.longpaths true`를 쓴다.

## 사망사고 사건에 대해

사망사고 사건은 **게임의 어떤 화면·데이터에도 넣지 않는다**(도메인 `BR-12`, `OQ-14`). 하지만 이 폴더의 **원본 파일은 그대로 둔다**. 원천 자료를 온전히 보존해야 제외 판단을 다시 확인할 수 있기 때문이다. 제외는 `content/exclusions.yaml`과 전처리(CP-04)가 맡고, 릴리스 JSON에 제외 사건이 없는지 테스트로 확인한다.

확정 제외(2026-12-16): 2014-01-06 한빛5, 2014-09-27 월성3, 2017-08-31 신고리1, 2007-03-31 영광3(모두 사망 확인).

부상만 있어 유지: 2007-05-07 영광2, 2019-03-08 한울6, 2016-07-25 한울5(부상만 — 사용자 확인(2026-12-16), 보고서 PDF 없음).

## 넣지 않은 것

사용자 PC `opis-assets/data`의 SQLite DB(`opis_knowledge.db` 등), JSONL 증류 데이터, 이미지 미러, 캐시, 1996년 이전 자료(`opis_pre1996_list.csv`, `pre_1996_reports/`), `cause_mapping.json`은 넣지 않았다. 정본은 CSV 472행뿐이다(`BR-35`). 비밀값·키 파일은 절대 넣지 않는다(`BR-34`).
