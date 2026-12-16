import pytest

from scripts.preprocess.opiscsv import CsvFormatError, decode_title, read_master_rows

from .conftest import M, row, write_csv


def test_reads_rows_in_order_with_row_numbers(tmp_path):
    p = tmp_path / "list.csv"
    write_csv(p, [row(2, "가상1호기", "2001-02-03 04:05", f"{M} 펌프 &#039;A&#039; 정지"), row(1, "가상2호기", "2000-01-01 00:00", f"{M} 둘")])
    rows = read_master_rows(p)
    assert [r.row_no for r in rows] == [1, 2]
    assert rows[0].seq == "2"
    assert rows[0].event_date == "2001-02-03"
    assert rows[0].title == f"{M} 펌프 'A' 정지"
    assert rows[0].title_raw.endswith("&#039;A&#039; 정지")


def test_bom_is_stripped_and_blank_lines_ignored(tmp_path):
    p = tmp_path / "list.csv"
    write_csv(p, [row(1, "가상1호기", "2000-01-01 00:00", f"{M} 하나"), []])
    assert len(read_master_rows(p)) == 1


def test_wrong_header_is_rejected(tmp_path):
    p = tmp_path / "list.csv"
    write_csv(p, [], header=["순번", "시설"])
    with pytest.raises(CsvFormatError):
        read_master_rows(p)


def test_wrong_column_count_is_rejected(tmp_path):
    p = tmp_path / "list.csv"
    write_csv(p, [["1", "가상1호기"]])
    with pytest.raises(CsvFormatError, match="1번째 행"):
        read_master_rows(p)


def test_decode_title_only_decodes_entities():
    assert decode_title("태풍 &#034;매미&#034;  영향") == '태풍 "매미"  영향'
    assert decode_title("터빈/발전기") == "터빈/발전기"
