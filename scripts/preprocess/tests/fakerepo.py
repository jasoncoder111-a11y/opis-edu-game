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


# ---- 시나리오 입력(작업 12·13) ----

FIXTURES = __import__("pathlib").Path(__file__).resolve().parent / "fixtures"
SCN_ID = "SCN-20990101-0900-fixture-1"
SCN_SOURCE = "data-src/opis/reports/" + report_rel(SCN_TITLE)
SCN_YAML = FIXTURES / f"{SCN_ID}.yaml"

# 가짜 쪽 텍스트(pdftotext -layout 처럼 공백·줄바꿈이 섞여 있다)
PAGES = [
    "1. 사건 개요\n  2099년 1월 1일 09시 00분경 가상1호기가 원자로출력 83.2 % 로 운전 중\n"
    "  가상 급수펌프 A가 정지하여 원자로가 자동 정지하였다.\n",
    "2. 사건 경위\n  운전원은 가상 급수펌프 A의   진동 경보를 확인하였으나\n"
    "  점검 절차서의 확인 단계를 생략하고 운전을 계속하였다.\n  이후 급수 유량이 감소하여 원자로가 자동 정지하였다.\n",
    "3. 재발 방지 대책\n  가상 급수펌프 진동 경보 발생 시 절차서에 따라 점검하도\n  록 교육을 실시하고 경보 대응 절차를 개선하였다.\n",
]

GLOSSARY = {
    "terms": [
        {"id": "TERM-FIXTURE-1", "termKo": "급수 유량", "definitionKo": "가상 용어 풀이 문장.",
         "sourceKind": "REPORT_QUOTE", "source": {"scenarioId": SCN_ID, "page": 2, "quote": "급수 유량이 감소하여"}},
        {"id": "TERM-FIXTURE-2", "termKo": "가상 일반 용어", "definitionKo": "가상 일반 용어 풀이.",
         "sourceKind": "GENERAL", "source": {"url": "https://example.org/fixture-term"}},
    ]
}

COURSES = {
    "courses": [
        {"id": "CRS-01", "titleKo": "[테스트용 가상 사건] 가상 코스", "descriptionKo": "가상 코스 설명.",
         "scenarioIds": [SCN_ID], "unlockRule": "SEQUENTIAL"},
    ]
}


def write_pages(paths: Paths, incident_id: str, source: str, pages: list[str], quality: str = "OK") -> None:
    import json

    paths.pages_dir.mkdir(parents=True, exist_ok=True)
    doc = {"incidentId": incident_id, "documents": [
        {"path": source, "format": "pdf", "tool": "pypdf", "quality": quality, "pageCount": len(pages),
         "pages": [{"page": n, "text": t} for n, t in enumerate(pages, 1)]}]}
    (paths.pages_dir / f"{incident_id}.json").write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")


def write_extract_report(paths: Paths, docs: list[tuple[str, str, str]]) -> None:
    """docs = [(incidentId, path, quality)]."""
    import json

    paths.cache_reports.mkdir(parents=True, exist_ok=True)
    report = {
        "files": [{"path": p, "quality": q, "incidentIds": [i]} for i, p, q in docs],
        "hwpSkipped": [],
        "incidents": [{"incidentId": i, "textUsable": q == "OK"} for i, _, q in docs],
    }
    paths.extract_report.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")


def write_scenario_inputs(root, scenario_text: str | None = None) -> Paths:
    """기본 입력 + 쪽 캐시·추출 리포트 + 가상 시나리오 + 용어·코스 소스."""
    p = write_base_inputs(root)
    scanned_source = "data-src/opis/reports/" + report_rel(f"{M} 가상 스캔본 사건", date="2099-05-05")
    write_pages(p, SCN_INCIDENT, SCN_SOURCE, PAGES)
    write_pages(p, SCANNED_INCIDENT, scanned_source, ["", ""], quality="SCANNED")
    write_extract_report(p, [(SCN_INCIDENT, SCN_SOURCE, "OK"), (SCANNED_INCIDENT, scanned_source, "SCANNED")])
    p.scenarios_dir.mkdir(parents=True, exist_ok=True)
    text = SCN_YAML.read_text(encoding="utf-8") if scenario_text is None else scenario_text
    (p.scenarios_dir / f"{SCN_ID}.yaml").write_text(text, encoding="utf-8")
    p.glossary_yaml.write_text(yaml.safe_dump(GLOSSARY, allow_unicode=True, sort_keys=False), encoding="utf-8")
    p.courses_yaml.write_text(yaml.safe_dump(COURSES, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return p


# ---- 검수 기록(작업 13) ----

AUTHOR = "claude-code"
CROSS_REVIEWER = "planning-assistant"
OWNER_REVIEWER = "owner"


def rec(rid, target_type, target_id, content_hash, role, decision="APPROVED", reviewer=None, at="2099-01-11",
        gate=None, note="가상 검수 기록", **extra):
    reviewer = reviewer or {"AUTHOR_SELF_CHECK": AUTHOR, "CROSS_CHECK_APPROVER": CROSS_REVIEWER, "OWNER_FINAL": OWNER_REVIEWER}[role]
    gate = gate or {"SCENARIO": "G2_SCENARIO", "DATASET_RELEASE": "G3_RELEASE"}.get(target_type, "G1_SOURCE")
    r = {"reviewId": rid, "targetType": target_type, "targetId": target_id, "gate": gate, "reviewerRole": role,
         "reviewer": reviewer, "decision": decision, "note": note, "reviewedAt": at, "contentHash": content_hash}
    r.update(extra)
    return r


def approvals(paths: Paths) -> list[dict]:
    """가상 시나리오·용어·코스의 자체점검 + 교차검증 승인 기록(현재 내용 기준 contentHash)."""
    from scripts.preprocess.release import item_hash
    from scripts.preprocess.verify import content_hash

    h = content_hash(paths.scenarios_dir / f"{SCN_ID}.yaml")
    out = [
        rec("REV-SCN-1", "SCENARIO", SCN_ID, h, "AUTHOR_SELF_CHECK", at="2099-01-10",
            selfCheckReportRef=f"scripts/preprocess/.cache/reports/{SCN_ID}.verify.json"),
        rec("REV-SCN-2", "SCENARIO", SCN_ID, h, "CROSS_CHECK_APPROVER", at="2099-01-11"),
    ]
    for n, term in enumerate(GLOSSARY["terms"], 1):
        out += [rec(f"REV-TERM-{n}-1", "GLOSSARY_TERM", term["id"], item_hash(term), "AUTHOR_SELF_CHECK", at="2099-01-10"),
                rec(f"REV-TERM-{n}-2", "GLOSSARY_TERM", term["id"], item_hash(term), "CROSS_CHECK_APPROVER")]
    for n, course in enumerate(COURSES["courses"], 1):
        out += [rec(f"REV-CRS-{n}-1", "COURSE", course["id"], item_hash(course), "AUTHOR_SELF_CHECK", at="2099-01-10"),
                rec(f"REV-CRS-{n}-2", "COURSE", course["id"], item_hash(course), "CROSS_CHECK_APPROVER")]
    return out


def write_reviews(paths: Paths, records: list[dict], name: str = "fixture") -> None:
    paths.reviews_dir.mkdir(parents=True, exist_ok=True)
    (paths.reviews_dir / f"{name}.review.yaml").write_text(
        yaml.safe_dump({"records": records}, allow_unicode=True, sort_keys=False), encoding="utf-8")


def g3_record(candidate_hash: str, at: str = "2099-01-12T10:00+09:00", **kw) -> dict:
    from scripts.preprocess.paths import CONTENT_VERSION

    return rec("REV-REL-1", "DATASET_RELEASE", CONTENT_VERSION, candidate_hash, "CROSS_CHECK_APPROVER", at=at,
               note="가상 릴리스 리포트 확인", **kw)
