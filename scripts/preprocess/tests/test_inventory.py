"""작업 6: 인벤토리 매칭·체크섬. 작은 가짜 저장소로만 테스트한다."""

import json
import shutil
import subprocess

import pytest

from scripts.preprocess import cli
from scripts.preprocess import inventory as inv
from scripts.preprocess.opiscsv import read_master_rows
from scripts.preprocess.paths import Paths

from .conftest import M, row, write_csv

LONG = f"{M} 지진 점검(해당호기 : 가상 1,2호기)"
README = f"""# data-src

## 이름을 줄인 파일

| 저장소 파일 이름 | 원래 파일 이름 |
|---|---|
| `reports/외부 영향/2016-09-12_{M} 지진 점검_2_줄인 보고서.pdf` | `2016-09-12_{M} 지진 점검(해당호기 _ 가상 1,2호기)_2_아주 긴 원래 보고서 이름.pdf` |
"""


@pytest.fixture
def repo(tmp_path):
    p = Paths(tmp_path)
    write_csv(
        p.incidents_csv,
        [
            row(1, "가상1호기", "2001-01-01 01:00", f"{M} 증기발생기 &#039;C&#039; 저수위", cause="인적 오류"),
            row(2, "가상1호기", "2002-02-02 02:00", f"{M} 태풍 &#034;매미&#034; 영향", cause="외부 영향"),
            row(3, "가상1호기 외 1개 호기", "2016-09-12 19:44", LONG, cause="외부 영향"),
            row(4, "가상1호기", "2003-03-03 03:00", f"{M} 터빈/발전기 정지"),
            row(5, "가상2호기", "2003-03-03 03:10", f"{M} 터빈/발전기 정지"),
            row(6, "가상2호기", "2004-04-04 04:00", f"{M} 원문 없음", status="미등록"),
            row(7, "가상2호기", "2005-05-05 05:00", f"{M} 파일 못 찾음"),
            row(8, "가상2호기", "2006-06-06 06:00", f"{M} 한글 문서", status="완료(HWP)", cause="기타"),
            row(9, "가상2호기", "2007-07-07 07:00", f"{M} 형식 다름", status="완료(HWP)"),
            row(10, "가상2호기", "2008-08-08 08:00", f"{M} 폴더 다름", cause="전기 결함"),
            row(11, "가상2호기", "2009-09-09 09:00", f"{M} 여러 보고서", cause="계측 결함"),
        ],
    )
    files = [
        f"인적 오류/2001-01-01_{M} 증기발생기 저수위.pdf",  # QUOTE_STRIPPED
        f"외부 영향/2002-02-02_{M} 태풍 &#034;매미&#034; 영향.pdf",  # EXACT(엔터티)
        f"외부 영향/2016-09-12_{M} 지진 점검(해당호기 _ 가상 1,2호기)_1_첫 보고서.pdf",  # PART(':'→'_')
        f"외부 영향/2016-09-12_{M} 지진 점검_2_줄인 보고서.pdf",  # SHORTENED_NAME
        f"기계 결함/2003-03-03_{M} 터빈_발전기 정지.pdf",  # 두 행이 공유
        f"기계 결함/2004-04-04_{M} 원문 없음.pdf",  # 미등록인데 파일 있음
        f"기타/2006-06-06_{M} 한글 문서.hwp",
        f"기계 결함/2007-07-07_{M} 형식 다름.pdf",  # 완료(HWP)인데 pdf
        f"기계 결함/2008-08-08_{M} 폴더 다름.pdf",  # 폴더≠원인
        f"계측 결함/2009-09-09_{M} 여러 보고서_1_가.pdf",
        f"계측 결함/2009-09-09_{M} 여러 보고서_2_나.pdf",
        f"기타/2010-10-10_{M} 어디에도 없음.pdf",  # 안 맞음
        "기타/이름규칙없음.pdf",  # 안 맞음(날짜 없음)
        "기타/.DS_Store",  # 숨김 파일은 무시
    ]
    for i, rel in enumerate(files):
        target = p.reports_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(f"fake-{i}".encode())
    p.data_src_readme.write_text(README, encoding="utf-8")
    return p


def run(p: Paths):
    rows = read_master_rows(p.incidents_csv)
    files = inv.list_report_files(p.reports_dir)
    return inv.build_inventory(rows, files, inv.load_shortened_names(p.data_src_readme))


def test_match_key_decodes_entities_and_unsafe_chars():
    assert inv.match_key("터빈/발전기  &#039;A&#039;") == "터빈_발전기 'A'"
    assert inv.match_key('a:b"c') == "a_b_c"


def test_parse_report_path():
    f = inv.parse_report_path("기타/2001-01-01_제목_1_문서.PDF")
    assert (f.folder, f.date, f.stem, f.ext, f.name) == ("기타", "2001-01-01", "제목_1_문서", ".pdf", "2001-01-01_제목_1_문서.PDF")
    g = inv.parse_report_path("기타/noext")
    assert (g.date, g.ext) == (None, "")


def test_hidden_files_are_ignored(repo):
    assert all(not f.name.startswith(".") for f in inv.list_report_files(repo.reports_dir))


def test_shortened_names_from_readme(repo, tmp_path):
    mapping = inv.load_shortened_names(repo.data_src_readme)
    assert list(mapping) == [f"2016-09-12_{M} 지진 점검_2_줄인 보고서.pdf"]
    assert inv.load_shortened_names(tmp_path / "missing.md") == {}


def test_matching_methods(repo):
    result = run(repo)
    by_path = {}
    for m in result.matches:
        by_path.setdefault(m.file.name, []).append((m.row_no, m.method, m.part))
    assert by_path[f"2001-01-01_{M} 증기발생기 저수위.pdf"] == [(1, inv.METHOD_QUOTE_STRIPPED, None)]
    assert by_path[f"2002-02-02_{M} 태풍 &#034;매미&#034; 영향.pdf"] == [(2, inv.METHOD_EXACT, None)]
    assert by_path[f"2016-09-12_{M} 지진 점검(해당호기 _ 가상 1,2호기)_1_첫 보고서.pdf"] == [(3, inv.METHOD_PART, 1)]
    assert by_path[f"2016-09-12_{M} 지진 점검_2_줄인 보고서.pdf"] == [(3, inv.METHOD_SHORTENED, 2)]
    assert by_path[f"2003-03-03_{M} 터빈_발전기 정지.pdf"] == [(4, inv.METHOD_EXACT, None), (5, inv.METHOD_EXACT, None)]
    assert sorted(f.name for f in result.unmatched) == [f"2010-10-10_{M} 어디에도 없음.pdf", "이름규칙없음.pdf"]


def test_problem_lists(repo):
    result = run(repo)
    assert [r.row_no for r in result.rows_missing_files()] == [7]
    assert [r.row_no for r in result.rows_unexpected_files()] == [6]
    assert [(r.row_no, m.file.ext) for r, m in result.format_mismatches()] == [(9, ".pdf")]
    assert [(r.row_no, m.file.folder) for r, m in result.cause_folder_mismatches()] == [(10, "기계 결함")]
    assert list(result.shared_files().values()) == [[4, 5]]


def test_longest_title_wins_when_titles_are_prefixes():
    rows = [
        inv.MasterRow(1, "1", "가", "2000-01-01 00:00", "가동", "펌프 정지", "", "", "1차", "기타", "없음", "0", "완료"),
        inv.MasterRow(2, "2", "가", "2000-01-01 01:00", "가동", "펌프 정지_2_후속", "", "", "1차", "기타", "없음", "0", "완료"),
    ]
    files = [inv.parse_report_path("기타/2000-01-01_펌프 정지_2_후속.pdf")]
    result = inv.build_inventory(rows, files, {})
    assert [(m.row_no, m.method) for m in result.matches] == [(2, inv.METHOD_EXACT)]


def test_report_and_markdown(repo):
    result = run(repo)
    report = inv.inventory_report(result, "data-src/opis/opis_30yrs_list.csv", "data-src/opis/reports")
    c = report["counts"]
    assert c["csvRows"] == 11
    assert c["csvByDownloadStatus"] == {"미등록": 1, "완료": 8, "완료(HWP)": 2}
    assert c["reportFiles"] == 13 and c["unmatchedFiles"] == 2 and c["matchedFiles"] == 11
    assert c["fileRowLinks"] == 12 and c["sharedFiles"] == 1 and c["rowsWithMultipleFiles"] == 2
    assert report["needsReview"][0]["method"] == inv.METHOD_QUOTE_STRIPPED
    row3 = next(r for r in report["rows"] if r["rowNo"] == 3)
    assert [f["part"] for f in row3["files"]] == [1, 2]
    md = inv.inventory_markdown(report)
    for text in ["| 미등록 | 1 |", "| 완료(HWP) | 2 |", "파일 못 찾음", "어디에도 없음", "QUOTE_STRIPPED", "폴더 다름", "| 합계 | 11 |"]:
        assert text in md
    # 결정적 출력: 두 번 만들어도 같다
    assert inv.inventory_markdown(inv.inventory_report(run(repo), "a", "b")) == inv.inventory_markdown(
        inv.inventory_report(run(repo), "a", "b")
    )


def test_markdown_when_everything_matches():
    report = inv.inventory_report(inv.InventoryResult(rows=[], files=[]), "a", "b")
    md = inv.inventory_markdown(report)
    assert md.count("없음(0건)") >= 6


def test_checksum_roundtrip_and_failures(tmp_path):
    (tmp_path / "a.txt").write_text("A", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b c.txt").write_text("B", encoding="utf-8")
    sums = tmp_path / "SUMS"
    sums.write_text(inv.checksum_lines(tmp_path, ["sub/b c.txt", "a.txt"]) + "\n", encoding="utf-8")
    assert sums.read_text(encoding="utf-8").splitlines()[0].endswith("  a.txt")
    assert inv.verify_checksums(tmp_path, sums) == [("a.txt", "OK"), ("sub/b c.txt", "OK")]
    (tmp_path / "a.txt").write_text("changed", encoding="utf-8")
    (tmp_path / "sub" / "b c.txt").unlink()
    assert inv.verify_checksums(tmp_path, sums) == [("a.txt", "FAILED"), ("sub/b c.txt", "MISSING")]
    with pytest.raises(ValueError):
        inv.checksum_lines(tmp_path, ["bad\nname"])


@pytest.mark.skipif(shutil.which("sha256sum") is None, reason="sha256sum 없음")
def test_checksum_file_is_sha256sum_compatible(tmp_path):
    (tmp_path / "한글 파일.pdf").write_bytes(b"x")
    (tmp_path / "SUMS").write_text(inv.checksum_lines(tmp_path, ["한글 파일.pdf"]), encoding="utf-8")
    proc = subprocess.run(["sha256sum", "-c", "SUMS"], cwd=tmp_path, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr


def test_cli_inventory_writes_outputs_and_checksums_verify(repo, capsys):
    assert cli.main(["--root", str(repo.root), "inventory"]) == cli.EXIT_OK
    out = capsys.readouterr()
    assert "주의" in out.err  # 안 맞는 항목이 있으면 알린다
    report = json.loads((repo.cache_reports / "inventory.json").read_text(encoding="utf-8"))
    assert report["inputs"] == {"csv": "data-src/opis/opis_30yrs_list.csv", "reportsDir": "data-src/opis/reports"}
    assert str(repo.root) not in (repo.cache_reports / "inventory.json").read_text(encoding="utf-8")
    assert repo.inventory_md.is_file()
    lines = repo.checksums_file.read_text(encoding="utf-8").splitlines()
    assert lines[0].endswith("  opis_30yrs_list.csv")
    assert len(lines) == 1 + 13
    assert cli.main(["--root", str(repo.root), "checksums", "--verify"]) == cli.EXIT_OK
    (repo.reports_dir / f"기타/2006-06-06_{M} 한글 문서.hwp").write_bytes(b"tampered")
    assert cli.main(["--root", str(repo.root), "checksums"]) == cli.EXIT_FAILED
    assert "FAILED" in capsys.readouterr().err


def test_cli_inventory_without_reports_link(tmp_path, capsys):
    write_csv(Paths(tmp_path).incidents_csv, [])
    assert cli.main(["--root", str(tmp_path), "inventory"]) == cli.EXIT_MISSING_INPUT
    assert "opis-edu-data" in capsys.readouterr().err


def test_cli_checksums_without_file(tmp_path):
    assert cli.main(["--root", str(tmp_path), "checksums"]) == cli.EXIT_MISSING_INPUT


def test_cli_inventory_clean_run_has_no_warning(tmp_path, capsys):
    p = Paths(tmp_path)
    write_csv(p.incidents_csv, [row(1, "가상1호기", "2001-01-01 01:00", f"{M} 깨끗")])
    (p.reports_dir / "기계 결함").mkdir(parents=True)
    (p.reports_dir / f"기계 결함/2001-01-01_{M} 깨끗.pdf").write_bytes(b"x")
    assert cli.main(["--root", str(tmp_path), "inventory"]) == cli.EXIT_OK
    assert "주의" not in capsys.readouterr().err


def test_committed_inventory_summary_matches_csv_status_counts():
    """커밋된 요약(INVENTORY.md·SHA256SUMS)이 정본 CSV 상태별 건수와 맞는다(보고서 링크 없이 확인 가능)."""
    p = Paths.default()
    md = p.inventory_md.read_text(encoding="utf-8")
    for text in ["| 완료 | 384 |", "| 완료(HWP) | 3 |", "| 미등록 | 85 |", "| 합계 | 472 |"]:
        assert text in md
    sums = p.checksums_file.read_text(encoding="utf-8").splitlines()
    assert sums[0].endswith("  opis_30yrs_list.csv")
    assert sum(1 for line in sums if "  reports/" in line) == 396
    assert inv.verify_checksums(p.opis_dir, p.checksums_file)[0] == ("opis_30yrs_list.csv", "OK")
