"""작업 10: CP-05 텍스트 추출. 작은 표본 PDF(pdfmaker)로만 테스트하고 실제 보고서는 쓰지 않는다."""

from __future__ import annotations

import json
import subprocess

import pytest

from scripts.preprocess import extract as ex
from scripts.preprocess.inventory import FileMatch, parse_report_path
from scripts.preprocess.paths import Paths

from .pdfmaker import make_pdf

KO = "가상 보고서 문장입니다. 원자로 출력 100 % 상태에서\n가상 설비가 정지하였다. 이 문장은 테스트용입니다.\n가상 보고서 둘째 문단입니다. 가상 설비 점검을 마쳤다.\n"
GARBLED = "/HFT22/HFT1/HFT2 !#$% ' ( ) * + , - . /HFT3/HFT4/HFT5/HFT6/HFT7 abcdefghijklmnop"


def write_pdf(path, pages):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(make_pdf(pages))
    return path


needs_pdftotext = pytest.mark.skipif(ex.find_pdftotext() is None, reason="pdftotext 없음")


# ---- 품질 판정 ----


def test_page_stats_counts_non_whitespace_and_hangul():
    s = ex.page_stats("가나 다\nab")
    assert s == {"chars": 5, "hangul": 3, "hasText": False, "readable": False}
    assert ex.page_stats(KO)["readable"] is True
    assert ex.page_stats(GARBLED)["hasText"] is True
    assert ex.page_stats(GARBLED)["readable"] is False


@pytest.mark.parametrize(
    "pages,error,expected",
    [
        ([KO, KO, ""], None, ex.Q_OK),
        ([KO, "", "", ""], None, ex.Q_LOW_TEXT),
        (["", " ", "12"], None, ex.Q_SCANNED),
        ([GARBLED, GARBLED], None, ex.Q_GARBLED),
        ([], None, ex.Q_FAILED),
        ([KO], "pdftotext: CalledProcessError", ex.Q_FAILED),
    ],
)
def test_classify(pages, error, expected):
    quality, stats = ex.classify(pages, error)
    assert quality == expected
    assert len(stats) == len(pages)


# ---- 도구 선택 ----


def test_resolve_tool_prefers_pdftotext(monkeypatch):
    monkeypatch.setattr(ex, "find_pdftotext", lambda: "/usr/bin/pdftotext")
    assert ex.resolve_tool("auto") == (ex.TOOL_PDFTOTEXT, "/usr/bin/pdftotext")
    assert ex.resolve_tool("pypdf") == (ex.TOOL_PYPDF, None)


def test_resolve_tool_falls_back_to_pypdf_without_pdftotext(monkeypatch):
    monkeypatch.setattr(ex, "find_pdftotext", lambda: None)
    assert ex.resolve_tool("auto") == (ex.TOOL_PYPDF, None)
    with pytest.raises(ex.ExtractToolError, match="pdftotext 가 없습니다"):
        ex.resolve_tool("pdftotext")


def test_resolve_tool_without_any_tool(monkeypatch):
    monkeypatch.setattr(ex, "find_pdftotext", lambda: None)
    monkeypatch.setattr(ex, "pypdf_available", lambda: False)
    with pytest.raises(ex.ExtractToolError, match="추출 도구가 없습니다"):
        ex.resolve_tool("auto")
    with pytest.raises(ex.ExtractToolError, match="알 수 없는 도구"):
        ex.resolve_tool("ocr")


def test_pypdf_available_reports_import_failure(monkeypatch):
    import builtins

    real_import = builtins.__import__

    def fake_import(name, *a, **k):
        if name == "pypdf":
            raise ImportError(name)
        return real_import(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    assert ex.pypdf_available() is False


# ---- 추출 ----


def test_extract_pypdf_keeps_page_numbers(tmp_path):
    pdf = write_pdf(tmp_path / "a.pdf", ["첫째 쪽 가나다", "", "셋째 쪽 라마바"])
    pages = ex.extract_pypdf(pdf)
    assert len(pages) == 3
    assert "첫째 쪽" in pages[0]
    assert pages[1].strip() == ""
    assert "셋째 쪽" in pages[2]


@needs_pdftotext
def test_extract_pdftotext_keeps_page_numbers(tmp_path):
    pdf = write_pdf(tmp_path / "a.pdf", ["첫째 쪽 가나다", "", "셋째 쪽 라마바"])
    pages = ex.extract_pdftotext(pdf, ex.find_pdftotext())
    assert len(pages) == 3
    assert "첫째" in pages[0] and pages[1].strip() == "" and "셋째" in pages[2]


def test_extract_pdf_falls_back_when_pdftotext_fails(tmp_path, monkeypatch):
    pdf = write_pdf(tmp_path / "a.pdf", ["가나다 라마바"])

    def boom(*a, **k):
        raise subprocess.CalledProcessError(1, "pdftotext")

    monkeypatch.setattr(ex, "extract_pdftotext", boom)
    out = ex.extract_pdf(pdf, ex.TOOL_PDFTOTEXT, "pdftotext")
    assert out.tool == ex.TOOL_PYPDF
    assert out.fallback_from == ex.TOOL_PDFTOTEXT
    assert out.error is None
    assert "가나다" in out.pages[0]


def test_extract_pdf_reports_failure_when_no_fallback(tmp_path, monkeypatch):
    monkeypatch.setattr(ex, "extract_pdftotext", lambda *a: (_ for _ in ()).throw(OSError("x")))
    monkeypatch.setattr(ex, "pypdf_available", lambda: False)
    out = ex.extract_pdf(tmp_path / "none.pdf", ex.TOOL_PDFTOTEXT, "pdftotext")
    assert out.pages == [] and out.error == "pdftotext: OSError"


def test_extract_pdf_reports_broken_file(tmp_path):
    bad = tmp_path / "bad.pdf"
    bad.write_bytes(b"not a pdf")
    out = ex.extract_pdf(bad, ex.TOOL_PYPDF, None)
    assert out.pages == [] and out.error.startswith("pypdf:")
    assert ex.classify(out.pages, out.error)[0] == ex.Q_FAILED


def test_extract_pdf_both_tools_fail(tmp_path, monkeypatch):
    monkeypatch.setattr(ex, "extract_pdftotext", lambda *a: (_ for _ in ()).throw(OSError("x")))
    bad = tmp_path / "bad.pdf"
    bad.write_bytes(b"not a pdf")
    out = ex.extract_pdf(bad, ex.TOOL_PDFTOTEXT, "pdftotext")
    assert out.error.startswith("pdftotext: OSError; pypdf:")
    assert out.fallback_from == ex.TOOL_PDFTOTEXT


def test_tool_versions(monkeypatch):
    versions = ex.tool_versions(None)
    assert versions.get("pypdf", "").startswith("pypdf ")
    if ex.find_pdftotext():
        assert "pdftotext" in ex.tool_versions(ex.find_pdftotext())["pdftotext"]


# ---- 전체 실행 ----


def _docs(tmp_path):
    reports = Paths(tmp_path).reports_dir
    write_pdf(reports / "기타/2099-01-01_가상 사건 A.pdf", [KO, KO, ""])
    write_pdf(reports / "기타/2099-01-02_가상 사건 B.pdf", ["", ""])
    (reports / "기타/2099-01-03_가상 사건 C.hwp").write_bytes(b"HWP")
    files = [parse_report_path(p) for p in ["기타/2099-01-01_가상 사건 A.pdf", "기타/2099-01-02_가상 사건 B.pdf", "기타/2099-01-03_가상 사건 C.hwp"]]
    matches = [FileMatch(files[0], 1, "EXACT", None), FileMatch(files[0], 2, "EXACT", None),
               FileMatch(files[1], 3, "EXACT", None), FileMatch(files[2], 4, "EXACT", None)]
    row_ids = {1: "INC-20990101-0900-fixture-1", 2: "INC-20990101-0900-fixture-2",
               3: "INC-20990102-0900-fixture-1", 4: "INC-20990103-0900-fixture-1"}
    return ex.collect_documents(matches, row_ids)


@pytest.mark.parametrize("tool", ["auto", "pypdf"])
def test_run_extract_writes_page_cache_and_report(tmp_path, tool, monkeypatch):
    paths = Paths(tmp_path)
    docs = _docs(tmp_path)
    stale = paths.cache_dir / "pages" / "INC-OLD.json"
    stale.parent.mkdir(parents=True)
    stale.write_text("{}", encoding="utf-8")
    report = ex.run_extract(paths, docs, tool, jobs=2)

    assert not stale.exists()
    cache = json.loads((paths.cache_dir / "pages/INC-20990101-0900-fixture-1.json").read_text(encoding="utf-8"))
    doc = cache["documents"][0]
    assert doc["path"] == "data-src/opis/reports/기타/2099-01-01_가상 사건 A.pdf"
    assert [p["page"] for p in doc["pages"]] == [1, 2, 3]
    assert "가상보고서" in doc["pages"][0]["text"].replace(" ", "")
    # 같은 파일을 쓰는 두 사건 모두 캐시가 있다
    assert (paths.cache_dir / "pages/INC-20990101-0900-fixture-2.json").exists()
    assert not (paths.cache_dir / "pages/INC-20990103-0900-fixture-1.json").exists()  # HWP 는 추출 안 함

    c = report["counts"]
    assert c["pdfFiles"] == 2 and c["hwpSkipped"] == 1
    assert c["byQuality"][ex.Q_OK] == 1 and c["byQuality"][ex.Q_SCANNED] == 1
    rec = {f["path"].rsplit("/", 1)[-1]: f for f in report["files"]}
    a = rec["2099-01-01_가상 사건 A.pdf"]
    assert a["pageCount"] == 3 and len(a["charsPerPage"]) == 3 and a["tool"] in ("pdftotext", "pypdf")
    assert a["scannedSuspected"] is False and a["readablePages"] == [1, 2]
    assert rec["2099-01-02_가상 사건 B.pdf"]["scannedSuspected"] is True
    assert report["hwpSkipped"] == [
        {"path": "data-src/opis/reports/기타/2099-01-03_가상 사건 C.hwp", "format": "hwp",
         "incidentIds": ["INC-20990103-0900-fixture-1"], "status": "추출 안 함"}
    ]
    assert ex.text_usable_ids(report) == {"INC-20990101-0900-fixture-1", "INC-20990101-0900-fixture-2"}
    md = ex.extraction_markdown(report)
    assert "SCANNED" in md and "추출 안 함" in md and "2099-01-03_가상 사건 C.hwp" in md
    assert str(tmp_path) not in json.dumps(report, ensure_ascii=False) + md


def test_run_extract_works_without_pdftotext(tmp_path, monkeypatch):
    """pdftotext 가 없는 환경(도구 없음 흉내)에서도 pypdf 로 끝까지 돈다."""
    monkeypatch.setattr(ex, "find_pdftotext", lambda: None)
    report = ex.run_extract(Paths(tmp_path), _docs(tmp_path), "auto", jobs=1)
    assert report["tool"]["selected"] == "pypdf"
    assert report["counts"]["byTool"] == {"pdftotext": 0, "pypdf": 2}
    assert "pdftotext" not in report["tool"]["versions"]


def test_run_extract_is_deterministic(tmp_path):
    paths = Paths(tmp_path)
    docs = _docs(tmp_path)
    first = ex.run_extract(paths, docs, "pypdf", jobs=2)
    snap = (paths.cache_dir / "pages/INC-20990101-0900-fixture-1.json").read_bytes()
    second = ex.run_extract(paths, docs, "pypdf", jobs=1)
    assert first == second
    assert (paths.cache_dir / "pages/INC-20990101-0900-fixture-1.json").read_bytes() == snap


def test_markdown_without_problems():
    report = {
        "tool": {"selected": "pypdf", "versions": {"pypdf": "pypdf 6"}},
        "thresholds": {"textPageMinChars": 50, "readableHangulRatio": 0.2, "okReadablePageRatio": 0.5},
        "counts": {"pdfFiles": 0, "pages": 0, "byQuality": {q: 0 for q in ex.QUALITIES}, "hwpSkipped": 0,
                   "incidentsWithDocuments": 0, "incidentsTextUsable": 0},
        "files": [], "hwpSkipped": [],
    }
    md = ex.extraction_markdown(report)
    assert "| - | - | - | 없음 |" in md


def test_load_pages(tmp_path):
    paths = Paths(tmp_path)
    assert ex.load_pages(paths.cache_dir, "INC-X") is None
    (paths.cache_dir / "pages").mkdir(parents=True)
    (paths.cache_dir / "pages/INC-X.json").write_text('{"incidentId": "INC-X", "documents": []}', encoding="utf-8")
    assert ex.load_pages(paths.cache_dir, "INC-X")["incidentId"] == "INC-X"


# ---- CLI ----


def test_cli_extract_writes_cache_report_and_markdown(tmp_path, capsys):
    from scripts.preprocess import cli

    from .fakerepo import SCN_INCIDENT, SCN_TITLE, report_rel, write_base_inputs

    p = write_base_inputs(tmp_path)
    write_pdf(p.reports_dir / report_rel(SCN_TITLE), [KO, KO])
    assert cli.main(["--root", str(tmp_path), "extract", "--tool", "pypdf", "--jobs", "1"]) == cli.EXIT_OK
    out = capsys.readouterr().out
    assert "CP-05 추출(pypdf): PDF 1개 2쪽 — OK 1" in out
    assert (p.pages_dir / f"{SCN_INCIDENT}.json").is_file()
    report = json.loads(p.extract_report.read_text(encoding="utf-8"))
    assert report["counts"]["incidentsTextUsable"] == 1
    md = p.extraction_md.read_text(encoding="utf-8")
    assert "| OK | 1 |" in md and str(tmp_path) not in md


def test_cli_extract_reports_missing_tool(tmp_path, capsys, monkeypatch):
    from scripts.preprocess import cli

    from .fakerepo import write_base_inputs

    p = write_base_inputs(tmp_path)
    p.reports_dir.mkdir(parents=True)
    monkeypatch.setattr(ex, "find_pdftotext", lambda: None)
    assert cli.main(["--root", str(tmp_path), "extract", "--tool", "pdftotext"]) == cli.EXIT_FAILED
    assert "pdftotext 가 없습니다" in capsys.readouterr().err


def test_cli_extract_without_reports_link(tmp_path, capsys):
    from scripts.preprocess import cli

    from .fakerepo import write_base_inputs

    write_base_inputs(tmp_path)
    assert cli.main(["--root", str(tmp_path), "extract"]) == cli.EXIT_MISSING_INPUT
    assert "opis-edu-data" in capsys.readouterr().err
