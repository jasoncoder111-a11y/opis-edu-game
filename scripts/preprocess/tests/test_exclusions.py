"""작업 11: CP-04 사망사고 제외(BR-12, OQ-14).

가상 사건으로 규칙을 시험하고, 커밋된 정본 CSV + content/exclusions.yaml 로 확정 목록(제외 4건·유지 3건)을 확인한다.
실제 보고서 PDF·쪽 캐시는 쓰지 않는다.
"""

from __future__ import annotations

import copy
import json

import pytest
import yaml

from scripts.preprocess import exclusions as exm
from scripts.preprocess.opiscsv import read_master_rows
from scripts.preprocess.paths import Paths
from scripts.preprocess.pipeline import load_base

from .conftest import M

REAL = Paths.default()
PDF = "data-src/opis/reports/기타/2099-01-02_가상 보고서.pdf"


def inc(iid, date, facility, title, fmt="pdf"):
    return {
        "incidentId": iid,
        "facilityLabel": facility,
        "sourceRef": {"eventDate": date, "facilityLabel": facility, "title": title},
        "hasSourceDocument": fmt is not None,
        "sourceDocumentFormat": fmt,
    }


INCIDENTS = [
    inc("INC-20990101-0900-fixture-1", "2099-01-01", "가상1호기", f"{M} 가상 설비 정지"),
    inc("INC-20990102-0900-fixture-1", "2099-01-02", "가상1호기", f"{M} 가상 인명사고 발생"),
    inc("INC-20990103-0900-fixture-1", "2099-01-03", "가상1호기", f"{M} 가상 작업자 부상", None),
    inc("INC-20990104-0900-fixture-1", "2099-01-04", "가상1호기", f"{M} 가상 밸브 점검"),
]


def key(i):
    return {"date": i["sourceRef"]["eventDate"], "facilityLabel": i["facilityLabel"], "title": i["sourceRef"]["title"]}


def data(excl=None, kept=None):
    return {
        "exclusions": excl if excl is not None else [
            {"incidentKey": key(INCIDENTS[1]), "reason": "FATALITY",
             "evidence": {"file": PDF, "pages": [2], "quote": "가상 작업자가 사망하는 가상 사고"},
             "decidedBy": "OWNER_FINAL", "decidedAt": "2099-01-05", "note": "가상"}
        ],
        "kept": kept if kept is not None else [
            {"incidentKey": key(INCIDENTS[2]), "decision": "KEEP_INJURY_ONLY",
             "evidence": {"file": exm.CSV_EVIDENCE_FILE, "quote": "가상 작업자 부상"},
             "decidedBy": "OWNER_FINAL", "decidedAt": "2099-01-05", "note": "가상"}
        ],
    }


def write_pages(cache_dir, iid, pages, path=PDF):
    (cache_dir / "pages").mkdir(parents=True, exist_ok=True)
    doc = {"incidentId": iid, "documents": [{"path": path, "format": "pdf", "tool": "pypdf", "quality": "OK",
                                             "pageCount": len(pages),
                                             "pages": [{"page": n, "text": t} for n, t in enumerate(pages, 1)]}]}
    (cache_dir / "pages" / f"{iid}.json").write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")


def extract_report(ids, quality="OK"):
    return {"files": [{"path": PDF, "quality": quality, "incidentIds": ids}], "hwpSkipped": []}


# ---- 읽기·대조 ----


def test_load_exclusions_yaml_validates(tmp_path):
    with pytest.raises(exm.ExclusionError, match="제외 기록 파일이 없습니다"):
        exm.load_exclusions_yaml(tmp_path / "exclusions.yaml")
    p = tmp_path / "exclusions.yaml"
    bad = data()
    bad["exclusions"][0]["reason"] = "FATALITY_OR_INJURY"  # VO-13 에서 폐기된 이름
    p.write_text(yaml.safe_dump(bad, allow_unicode=True), encoding="utf-8")
    with pytest.raises(exm.ExclusionError, match="스키마 검증 실패"):
        exm.load_exclusions_yaml(p)
    p.write_text(yaml.safe_dump(data(), allow_unicode=True), encoding="utf-8")
    assert exm.load_exclusions_yaml(p)["exclusions"][0]["reason"] == "FATALITY"


def test_resolve_maps_keys_to_ids():
    ex = exm.resolve(data(), INCIDENTS)
    assert ex.excluded_ids == ["INC-20990102-0900-fixture-1"]
    assert list(ex.kept) == ["INC-20990103-0900-fixture-1"]


def test_resolve_rejects_unknown_and_duplicate_keys():
    d = data()
    d["exclusions"].append(copy.deepcopy(d["exclusions"][0]))
    d["kept"].append({**d["kept"][0], "incidentKey": {**key(INCIDENTS[0]), "title": "없는 제목"}})
    with pytest.raises(exm.ExclusionError) as e:
        exm.resolve(d, INCIDENTS)
    assert any("두 번" in p for p in e.value.problems)
    assert any("0건과 맞음" in p for p in e.value.problems)


# ---- 후보 검색 ----


def test_title_hits():
    assert exm.title_hits("작업자 인명사고 발생") == ["인명"]
    assert exm.title_hits("작업자 사망 및 부상") == ["사망", "부상"]
    assert exm.title_hits("원자로 정지") == []


def test_text_hits_ignore_layout_spaces():
    doc = {"documents": [{"path": PDF, "pages": [{"page": 3, "text": "보고규정 별표 1 . 7\n“사망 사고 발생”"}]}]}
    hits = exm.text_hits(doc)
    assert [(h["page"], h["keyword"]) for h in hits] == [(3, "사망"), (3, "별표 1.7")]
    assert "사망" in hits[0]["context"]


def test_scan_reports_new_fulltext_candidate_as_unresolved(tmp_path):
    """제목에 드러나지 않은 사망 기술(원문 검색) → 결정 전까지 실패 목록."""
    write_pages(tmp_path, INCIDENTS[3]["incidentId"], ["가상 개요", "가상 작업자가 사망한 것으로 기록된 가상 문장"])
    write_pages(tmp_path, INCIDENTS[0]["incidentId"], ["사건과 무관한 가상 문장"])
    ex = exm.resolve(data(), INCIDENTS)
    report = exm.scan(INCIDENTS, ex, tmp_path, extract_report([INCIDENTS[0]["incidentId"], INCIDENTS[3]["incidentId"]]))
    assert report["fullTextSearched"] is True
    assert report["unresolved"] == [INCIDENTS[3]["incidentId"]]
    by = {c["incidentId"]: c for c in report["candidates"]}
    assert by[INCIDENTS[1]["incidentId"]]["decision"] == exm.DECISION_EXCLUDED
    assert by[INCIDENTS[2]["incidentId"]]["decision"] == exm.DECISION_KEPT
    assert by[INCIDENTS[3]["incidentId"]]["textHits"][0]["page"] == 2
    problems = exm.unresolved_problems(report)
    assert len(problems) == 1 and "사용자 확인 필요" in problems[0]
    md = exm.scan_markdown(report)
    assert "결정 안 된 후보 1건" in md and "UNDECIDED" in md and "p.2 사망" in md


def test_scan_without_extraction_is_title_only(tmp_path):
    ex = exm.resolve(data(), INCIDENTS)
    report = exm.scan(INCIDENTS, ex, tmp_path, None)
    assert report["fullTextSearched"] is False
    assert report["unresolved"] == []
    assert "검색 안 함" in exm.scan_markdown(report)
    assert report["incidentsWithoutPdf"] == 1


def test_scan_lists_documents_out_of_fulltext_reach(tmp_path):
    ex = exm.resolve(data(), INCIDENTS)
    rep = extract_report(["INC-20990101-0900-fixture-1"], "SCANNED")
    rep["hwpSkipped"] = [{"path": "data-src/opis/reports/x.hwp", "incidentIds": ["INC-X"]}]
    report = exm.scan(INCIDENTS, ex, tmp_path, rep)  # 캐시 파일 없음 → 건너뜀
    assert [n["quality"] for n in report["notSearchable"]] == ["SCANNED", "HWP"]
    assert "없음" in exm.scan_markdown(report)


def test_scan_ignores_cache_for_unknown_incident(tmp_path):
    write_pages(tmp_path, "INC-20990199-0900-fixture-1", ["가상 사망 문장"])
    ex = exm.resolve(data(), INCIDENTS)
    report = exm.scan(INCIDENTS, ex, tmp_path, extract_report(["INC-20990199-0900-fixture-1"]))
    assert all(c["incidentId"] != "INC-20990199-0900-fixture-1" for c in report["candidates"])


# ---- 근거 확인 ----


def test_check_evidence_pdf_and_csv(tmp_path):
    ex = exm.resolve(data(), INCIDENTS)
    by_id = {i["incidentId"]: i for i in INCIDENTS}
    assert any("캐시가 없어" in p for p in exm.check_evidence(ex, by_id, tmp_path))
    write_pages(tmp_path, INCIDENTS[1]["incidentId"], ["표지", "가상 작업자가  사망하는\n가상 사고가 있었다"])
    assert exm.check_evidence(ex, by_id, tmp_path) == []
    write_pages(tmp_path, INCIDENTS[1]["incidentId"], ["표지", "다른 문장"])
    assert any("2]쪽에 없음" in p for p in exm.check_evidence(ex, by_id, tmp_path))
    write_pages(tmp_path, INCIDENTS[1]["incidentId"], ["표지"], path="data-src/opis/reports/기타/다른.pdf")
    assert any("이 사건의 보고서가 아님" in p for p in exm.check_evidence(ex, by_id, tmp_path))


def test_check_evidence_rejects_wrong_csv_quote_and_missing_pages(tmp_path):
    d = data()
    d["kept"][0]["evidence"]["quote"] = "제목에 없는 말"
    d["exclusions"][0]["evidence"].pop("pages")
    ex = exm.resolve(d, INCIDENTS)
    problems = exm.check_evidence(ex, {i["incidentId"]: i for i in INCIDENTS}, tmp_path)
    assert any("CSV 제목에 없음" in p for p in problems)
    assert any("PDF 쪽이어야" in p for p in problems)


def test_apply_removes_excluded():
    ex = exm.resolve(data(), INCIDENTS)
    kept = exm.apply(INCIDENTS, ex)
    assert [i["incidentId"] for i in kept] == [INCIDENTS[0]["incidentId"], INCIDENTS[2]["incidentId"], INCIDENTS[3]["incidentId"]]


# ---- 실제 확정 목록(정본 CSV + content/exclusions.yaml) ----


@pytest.fixture(scope="module")
def real():
    base = load_base(REAL)
    ex = exm.resolve(exm.load_exclusions_yaml(REAL.exclusions_yaml), base.incidents)
    return base, ex


def _ids_by_date(base, date):
    return [i for i in base.incidents if i["sourceRef"]["eventDate"] == date]


def test_real_four_confirmed_exclusions_are_fatality(real):
    base, ex = real
    dates = sorted(by["incidentKey"]["date"] for by in ex.excluded.values())
    assert dates == ["2007-03-31", "2014-01-06", "2014-09-27", "2017-08-31"]
    assert all(rec["reason"] == "FATALITY" and rec["evidence"]["quote"] for rec in ex.excluded.values())
    assert all(rec["decidedBy"] == "OWNER_FINAL" for rec in ex.excluded.values())


@pytest.mark.parametrize("date", ["2007-05-07", "2019-03-08", "2016-07-25"])
def test_real_injury_only_incidents_are_kept(real, date):
    base, ex = real
    (incident,) = _ids_by_date(base, date) if date != "2019-03-08" else [
        i for i in _ids_by_date(base, date) if "안전사고" in i["title"]]
    assert incident["incidentId"] not in ex.excluded
    assert incident["incidentId"] in ex.kept
    assert incident in exm.apply(base.incidents, ex)


def test_real_2016_07_25_has_no_source_document(real):
    """원문(PDF)이 없어 시나리오 대상이 아니다(BR-37). 사건 카드·아카이브에만 쓸 수 있다."""
    base, ex = real
    (incident,) = [i for i in _ids_by_date(base, "2016-07-25") if "인명사고" in i["title"]]
    assert incident["hasSourceDocument"] is False
    assert incident["sourceDocumentFormat"] is None


def test_real_title_scan_has_no_unresolved_candidate(real, tmp_path):
    base, ex = real
    report = exm.scan(base.incidents, ex, tmp_path, None)
    assert report["unresolved"] == []
    assert len(report["candidates"]) == 7


def test_real_csv_evidence_quotes_are_in_titles(real, tmp_path):
    base, ex = real
    problems = exm.check_evidence(ex, base.incident_by_id(), tmp_path)
    # PDF 근거는 쪽 캐시가 있어야 확인된다(로컬 extract). CSV 근거는 여기서 모두 확인된다
    assert [p for p in problems if "캐시가 없어" not in p] == []


def test_real_csv_row_count_unchanged():
    assert len(read_master_rows(REAL.incidents_csv)) == 472


needs_real_cache = pytest.mark.skipif(not REAL.extract_report.exists(), reason="로컬 extract 결과 없음(보고서 링크 필요)")


@needs_real_cache
def test_real_pdf_evidence_and_fulltext_scan_with_local_cache(real):
    """로컬 쪽 캐시가 있으면 PDF 근거 인용과 원문 전체 검색까지 확인한다(새 후보 0건)."""
    base, ex = real
    assert exm.check_evidence(ex, base.incident_by_id(), REAL.cache_dir) == []
    report = exm.scan(base.incidents, ex, REAL.cache_dir, json.loads(REAL.extract_report.read_text(encoding="utf-8")))
    assert report["fullTextSearched"] is True
    assert report["unresolved"] == []


# ---- CLI build(CP-04 연결) ----


def _cli(tmp_path, *args):
    from scripts.preprocess import cli

    return cli.main(["--root", str(tmp_path), *args])


def test_cli_build_applies_exclusion_and_keeps_it_out_of_outputs(tmp_path, capsys):
    from .fakerepo import FATAL_INCIDENT, FATAL_TITLE, write_base_inputs

    p = write_base_inputs(tmp_path)
    assert _cli(tmp_path, "build") == 0
    captured = capsys.readouterr()
    assert "CP-04 제외: 1건 제외" in captured.out
    assert "원문 전체 검색과 PDF 근거 확인을 하지 못했습니다" in captured.err  # extract 전에는 경고
    draft = json.loads(p.incidents_draft.read_text(encoding="utf-8"))
    assert FATAL_INCIDENT not in [i["incidentId"] for i in draft["incidents"]]
    # 전체 출력 검색: public/data 와 사건 초안 어디에도 제외 사건 ID·제목이 없다
    outputs = [*p.public_data.rglob("*.json"), p.incidents_draft]
    for f in outputs:
        text = f.read_text(encoding="utf-8")
        assert FATAL_INCIDENT not in text and "작업자 사망" not in text, f
    assert not (p.public_data / "incidents.json").exists()
    assert not p.fatality_scan_md.exists()  # 원문 전체 검색을 안 했으면 요약 리포트를 쓰지 않는다
    scan = json.loads(p.fatality_report.read_text(encoding="utf-8"))
    assert scan["fullTextSearched"] is False and scan["excludedIncidentIds"] == [FATAL_INCIDENT]


def test_cli_build_fails_until_new_candidate_is_decided(tmp_path, capsys):
    from .conftest import row
    from .fakerepo import CSV_ROWS, write_base_inputs

    rows = CSV_ROWS + [row(9, "가상1호기", "2099-09-09 09:00", f"{M} 가상 작업자 부상 발생", status="미등록")]
    write_base_inputs(tmp_path, rows=rows)
    assert _cli(tmp_path, "build") == 1
    err = capsys.readouterr().err
    assert "결정 안 된 후보(사용자 확인 필요): 2099-09-09 가상1호기" in err


def test_cli_build_fulltext_candidate_blocks_build(tmp_path, capsys):
    """원문 전체 검색에서 새 후보("별표 1.7")가 나오면 결정 전까지 실패하고, 결정하면 통과한다."""
    from .fakerepo import SCN_INCIDENT, SCN_TITLE, report_rel, write_base_inputs

    p = write_base_inputs(tmp_path)
    path = "data-src/opis/reports/" + report_rel(SCN_TITLE)
    write_pages(p.cache_dir, SCN_INCIDENT, ["가상 개요 쪽", "보고규정 별표 1.7 에 해당하는 가상 문장"], path=path)
    p.cache_reports.mkdir(parents=True, exist_ok=True)
    p.extract_report.write_text(json.dumps(
        {"files": [{"path": path, "quality": "OK", "incidentIds": [SCN_INCIDENT]}], "hwpSkipped": []}), encoding="utf-8")
    assert _cli(tmp_path, "build") == 1
    assert "원문 1곳" in capsys.readouterr().err

    data = yaml.safe_load(p.exclusions_yaml.read_text(encoding="utf-8"))
    data["kept"] = [{"incidentKey": {"date": "2099-01-01", "facilityLabel": "가상1호기", "title": SCN_TITLE},
                     "decision": "KEEP_INJURY_ONLY",
                     "evidence": {"file": path, "pages": [2], "quote": "별표 1.7 에 해당하는 가상 문장"},
                     "decidedBy": "OWNER_FINAL", "decidedAt": "2099-01-05", "note": "가상 유지 결정"}]
    p.exclusions_yaml.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    assert _cli(tmp_path, "build") == 0
    md = p.fatality_scan_md.read_text(encoding="utf-8")
    assert "결정 안 된 후보 0건" in md and "[KEPT] 2099-01-01" in md


def test_cli_build_fails_on_wrong_pdf_evidence(tmp_path, capsys):
    from .fakerepo import SCN_INCIDENT, SCN_TITLE, report_rel, write_base_inputs

    p = write_base_inputs(tmp_path)
    path = "data-src/opis/reports/" + report_rel(SCN_TITLE)
    write_pages(p.cache_dir, SCN_INCIDENT, ["가상 쪽"], path=path)
    p.cache_reports.mkdir(parents=True, exist_ok=True)
    p.extract_report.write_text(json.dumps({"files": [], "hwpSkipped": []}), encoding="utf-8")
    data = yaml.safe_load(p.exclusions_yaml.read_text(encoding="utf-8"))
    data["kept"] = [{"incidentKey": {"date": "2099-01-01", "facilityLabel": "가상1호기", "title": SCN_TITLE},
                     "decision": "KEEP_INJURY_ONLY", "evidence": {"file": path, "pages": [1], "quote": "원문에 없는 가상 인용"},
                     "decidedBy": "OWNER_FINAL", "decidedAt": "2099-01-05", "note": "가상"}]
    p.exclusions_yaml.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    assert _cli(tmp_path, "build") == 1
    assert "근거 인용이 [1]쪽에 없음" in capsys.readouterr().err


def test_cli_build_requires_exclusions_file(tmp_path, capsys):
    from .fakerepo import write_base_inputs

    p = write_base_inputs(tmp_path)
    p.exclusions_yaml.unlink()
    assert _cli(tmp_path, "build") == 2
    assert "content/exclusions.yaml" in capsys.readouterr().err
