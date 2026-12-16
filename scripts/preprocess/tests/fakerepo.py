"""가상 저장소 만들기(작업 10~13 CLI·전체 빌드 테스트용).

모든 사건·호기·보고서는 가상이다(제목에 [테스트용 가상 사건] 표시, 연도 2099, 호기 '가상N호기', BR-01).
실제 data-src/ 나 별도 저장소의 보고서에 의존하지 않는다. 원칙·속성 입력(ref 원문, 등급표)만 실제 파일을 복사한다.
"""

from __future__ import annotations

import yaml

from scripts.preprocess.paths import Paths
from scripts.preprocess.plants import PLANTS_HEADER, write_plants_csv

from .conftest import M, copy_principle_inputs, row, write_csv, write_empty_exclusions

# 가상 사건(정본 CSV 행)
SCN_INCIDENT = "INC-20990101-0900-fixture-1"
SCN_TITLE = f"{M} 가상 급수펌프 정지에 따른 원자로 정지"
FATAL_INCIDENT = "INC-20990202-1000-fixture-2"
FATAL_TITLE = f"{M} 가상 작업 중 작업자 사망"
INVESTIGATING_INCIDENT = "INC-20990303-1100-fixture-1"
NO_DOC_INCIDENT = "INC-20990404-1200-fixture-2"
SCANNED_INCIDENT = "INC-20990505-1300-fixture-1"

CSV_ROWS = [
    row(1, "가상1호기", "2099-01-01 09:00", SCN_TITLE, power="83.2 %", gen="1000 MWe"),
    row(2, "가상2호기", "2099-02-02 10:00", FATAL_TITLE, status="미등록", cause="기타", side="기타", trip="없음", grade="-",
        power=" %", gen=" MWe"),
    row(3, "가상1호기", "2099-03-03 11:00", f"(조사중) {M} 가상 조사중 사건", cause="조사중", grade="평가예정"),
    row(4, "가상2호기", "2099-04-04 12:00", f"{M} 가상 원문 없는 사건", status="미등록"),
    row(5, "가상1호기", "2099-05-05 13:00", f"{M} 가상 스캔본 사건"),
]

PLANT_ROWS = [
    ["Fixture-1", "가상1호기", "PWR", "1000", "960", "WH", "1980-01-01", "1985-01-01", "-", "운영"],
    ["Fixture-2", "가상2호기", "PWR", "1000", "960", "WH", "1981-01-01", "1986-01-01", "-", "운영"],
]

EXCLUSIONS = {
    "exclusions": [
        {
            "incidentKey": {"date": "2099-02-02", "facilityLabel": "가상2호기", "title": FATAL_TITLE},
            "reason": "FATALITY",
            "evidence": {"file": "data-src/opis/opis_30yrs_list.csv", "quote": "작업 중 작업자 사망"},
            "decidedBy": "OWNER_FINAL",
            "decidedAt": "2099-02-03",
            "note": "가상 제외 기록",
        }
    ],
    "kept": [],
}


def report_rel(title: str, category: str = "기계 결함", date: str = "2099-01-01") -> str:
    return f"{category}/{date}_{title}.pdf"


def write_base_inputs(root, rows=None, exclusions=None) -> Paths:
    """CP-01~CP-04 입력(CSV, 호기 CSV, 별칭, 원칙, 제외 기록)."""
    p = Paths(root)
    write_csv(p.incidents_csv, CSV_ROWS if rows is None else rows)
    write_plants_csv(p.plants_csv, PLANTS_HEADER, PLANT_ROWS)
    p.aliases_yaml.parent.mkdir(parents=True, exist_ok=True)
    p.aliases_yaml.write_text("aliases: []\n", encoding="utf-8")
    copy_principle_inputs(root)
    if exclusions is None:
        p.exclusions_yaml.write_text(yaml.safe_dump(EXCLUSIONS, allow_unicode=True, sort_keys=False), encoding="utf-8")
    elif exclusions == {}:
        write_empty_exclusions(root)
    else:
        p.exclusions_yaml.write_text(yaml.safe_dump(exclusions, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return p
