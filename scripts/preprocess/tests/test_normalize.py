"""작업 7: CP-01 사건 정규화. 모든 행은 가상이다(BR-01)."""

import pytest

from scripts.preprocess import normalize as nz
from scripts.preprocess import schemas
from scripts.preprocess.opiscsv import read_master_rows

from .conftest import M, row, write_csv


def fake_resolver(label: str):
    """테스트용: '가상N호기[ 외 K개 호기]' → fixture-N"""
    import re

    m = re.match(r"^가상(\d+)호기( 외 \d+개 호기)?$", label)
    if not m:
        raise LookupError(label)
    return f"fixture-{m.group(1)}", bool(m.group(2))


def load(tmp_path, rows):
    p = tmp_path / "list.csv"
    write_csv(p, rows)
    return read_master_rows(p)


def test_normalizes_all_fields(tmp_path):
    rows = load(
        tmp_path,
        [
            row(1, "가상1호기", "2025-09-19 12:03", f"{M} 펌프 &#039;A&#039; 정지", power="83.2 %", gen="0 MWe", cause="인적 오류",
                side="1차", trip="없음", grade="1"),
            row(2, "가상2호기 외 3개 호기", "2001-01-02 03:04", f"{M} 태풍 &#034;매미&#034;", power=" %", gen=" MWe",
                status="미등록", state="시운전"),
            row(3, "가상3호기", "2002-02-02 02:02", f"{M} 한글 문서", status="완료(HWP)", state="폐로", trip="수동", grade="-"),
        ],
    )
    out = nz.normalize_rows(rows, fake_resolver)
    assert [i["incidentId"] for i in out] == [
        "INC-20010102-0304-fixture-2",
        "INC-20020202-0202-fixture-3",
        "INC-20250919-1203-fixture-1",
    ]
    first = out[2]
    assert first == {
        "incidentId": "INC-20250919-1203-fixture-1",
        "eventDateTime": "2025-09-19T12:03+09:00",
        "facilityLabel": "가상1호기",
        "unitIds": ["fixture-1"],
        "isMultiUnit": False,
        "plantStateAtEvent": "가동",
        "title": f"{M} 펌프 'A' 정지",
        "reactorPowerPct": 83.2,
        "generatorOutputMWe": 0,
        "systemSide": "1차",
        "causeCategory": "HUMAN",
        "tripType": "NONE",
        "grade": "1",
        "status": "CONFIRMED",
        "sourceRef": {
            "listUrl": "https://opis.kins.re.kr/accident/SearchAccidentFailPresent.do",
            "eventDate": "2025-09-19",
            "facilityLabel": "가상1호기",
            "title": f"{M} 펌프 'A' 정지",
        },
        "hasSourceDocument": True,
        "sourceDocumentFormat": "pdf",
    }
    multi = out[0]
    assert multi["isMultiUnit"] is True and multi["unitIds"] == ["fixture-2"]
    assert multi["reactorPowerPct"] is None and multi["generatorOutputMWe"] is None
    assert multi["title"] == f'{M} 태풍 "매미"'
    assert multi["hasSourceDocument"] is False and multi["sourceDocumentFormat"] is None
    assert out[1]["sourceDocumentFormat"] == "hwp" and out[1]["tripType"] == "MANUAL" and out[1]["grade"] == "-"
    schemas.validate("incidents", nz.incidents_document(out))


def test_entity_decoding_keeps_meaning(tmp_path):
    raw = f"{M} 4.16 kV 안전모선 &#039;B&#039; 계열 저전압  (시운전)"
    out = nz.normalize_rows(load(tmp_path, [row(1, "가상1호기", "2000-01-01 00:00", raw)]), fake_resolver)
    assert out[0]["title"] == f"{M} 4.16 kV 안전모선 'B' 계열 저전압  (시운전)"
    assert "&#" not in out[0]["title"]


@pytest.mark.parametrize(
    "field,kwargs,needle",
    [
        ("원인", {"cause": "설계 결함"}, "원인 허용값 밖"),
        ("계통", {"side": "3차"}, "계통 허용값 밖"),
        ("정지 유형", {"trip": "반자동"}, "정지 유형 허용값 밖"),
        ("등급", {"grade": "7"}, "등급 허용값 밖"),
        ("원전 상태", {"state": "건설"}, "원전 상태 허용값 밖"),
        ("다운로드", {"status": "진행중"}, "다운로드 완료 여부 허용값 밖"),
        ("출력", {"power": "약 80 %"}, "원자로출력 형식"),
        ("발전기", {"gen": "100 kW"}, "발전기 출력 형식"),
    ],
)
def test_out_of_range_values_fail(tmp_path, field, kwargs, needle):
    rows = load(tmp_path, [row(1, "가상1호기", "2000-01-01 00:00", f"{M} {field}", **kwargs)])
    with pytest.raises(nz.NormalizeError) as exc:
        nz.normalize_rows(rows, fake_resolver)
    assert needle in str(exc.value)


def test_bad_datetime_title_and_facility_are_reported_together(tmp_path):
    rows = load(
        tmp_path,
        [
            row(1, "가상1호기", "2000-02-30 00:00", f"{M} 없는 날짜"),
            row(2, "가상1호기", "2000/01/01", f"{M} 형식"),
            row(3, "가상1호기", "2000-01-01 00:00", "   "),
            row(4, "알수없음", "2000-01-01 00:00", f"{M} 시설"),
        ],
    )
    with pytest.raises(nz.NormalizeError) as exc:
        nz.normalize_rows(rows, fake_resolver)
    assert len(exc.value.problems) == 4
    assert "시설을 호기에 매칭하지 못함" in str(exc.value)


def test_error_message_truncates_long_lists():
    err = nz.NormalizeError([f"문제 {i}" for i in range(40)])
    assert "외 10건" in str(err)


def test_ids_are_deterministic_across_runs_and_row_order(tmp_path):
    rows_a = [
        row(1, "가상1호기", "2000-01-01 00:00", f"{M} 하나"),
        row(2, "가상2호기", "2000-01-01 00:00", f"{M} 둘"),
    ]
    out1 = nz.normalize_rows(load(tmp_path, rows_a), fake_resolver)
    out2 = nz.normalize_rows(load(tmp_path, rows_a), fake_resolver)
    out3 = nz.normalize_rows(load(tmp_path, list(reversed(rows_a))), fake_resolver)
    assert out1 == out2
    assert [i["incidentId"] for i in out1] == [i["incidentId"] for i in out3]


def test_collision_suffix_by_title_order(tmp_path):
    rows = load(
        tmp_path,
        [
            row(1, "가상1호기", "2000-01-01 00:00", f"{M} 다"),
            row(2, "가상1호기 외 1개 호기", "2000-01-01 00:00", f"{M} 가"),
            row(3, "가상1호기", "2000-01-01 00:00", f"{M} 나"),
        ],
    )
    out = {i["title"]: i["incidentId"] for i in nz.normalize_rows(rows, fake_resolver)}
    assert out == {
        f"{M} 가": "INC-20000101-0000-fixture-1",
        f"{M} 나": "INC-20000101-0000-fixture-1-b",
        f"{M} 다": "INC-20000101-0000-fixture-1-c",
    }


def test_assign_ids_same_title_uses_row_order_and_limits():
    assert nz.assign_incident_ids([("X", "t", 5), ("X", "t", 2)]) == {2: "X", 5: "X-b"}
    with pytest.raises(ValueError):
        nz.assign_incident_ids([("X", "t", i) for i in range(30)])


def test_base_incident_id_rejects_bad_datetime():
    with pytest.raises(ValueError):
        nz.base_incident_id("2000-01-01", "fixture-1")


def test_under_investigation_status(tmp_path):
    rows = load(
        tmp_path,
        [
            row(1, "가상1호기", "2000-01-01 00:00", f"(조사중) {M} 접두어"),
            row(2, "가상1호기", "2000-01-02 00:00", f"{M} 원인 조사중", cause="조사중"),
            row(3, "가상1호기", "2000-01-03 00:00", f"{M} 계통 조사중", side="조사중"),
            row(4, "가상1호기", "2000-01-04 00:00", f"{M} 등급 평가예정", grade="평가예정"),
            row(5, "가상1호기", "2000-01-05 00:00", f"{M} 확정"),
        ],
    )
    out = nz.normalize_rows(rows, fake_resolver)
    assert [i["status"] for i in out] == ["UNDER_INVESTIGATION"] * 4 + ["CONFIRMED"]
    assert out[0]["title"] == f"{M} 접두어"
    assert out[0]["sourceRef"]["title"] == f"(조사중) {M} 접두어"  # OPIS 검색용 원래 제목
    assert out[1]["causeCategory"] == "UNDER_INVESTIGATION"
    assert out[3]["grade"] == "PENDING"
    schemas.validate("incidents", nz.incidents_document(out))


def test_summary_counts(tmp_path):
    rows = load(
        tmp_path,
        [row(1, "가상1호기", "2000-01-01 00:00", f"{M} 가"), row(2, "가상1호기", "2000-01-01 00:00", f"{M} 나", status="미등록")],
    )
    s = nz.normalize_summary(nz.normalize_rows(rows, fake_resolver))
    assert s["incidents"] == 2 and s["hasSourceDocument"] == 1
    assert s["causeCategory"] == {"MECHANICAL": 2}
    assert s["idsWithSuffix"] == ["INC-20000101-0000-fixture-1-b"]


def test_committed_master_csv_parses_all_472_rows():
    """커밋된 정본 CSV 472행이 실패 0건으로 파싱된다(호기 매칭은 작업 8에서 따로 검사)."""
    from scripts.preprocess.paths import Paths

    rows = read_master_rows(Paths.default().incidents_csv)
    out = nz.normalize_rows(rows, lambda label: ("probe-1", " 외 " in label))
    assert len(rows) == len(out) == 472
    s = nz.normalize_summary(out)
    # 도메인 부록 B 분포와 같다
    assert s["causeCategory"] == {"ELECTRICAL": 101, "EXTERNAL": 60, "HUMAN": 87, "I_AND_C": 103, "MECHANICAL": 112, "OTHER": 9}
    assert s["systemSide"] == {"1차": 199, "2차": 256, "기타": 17}
    assert s["tripType"] == {"AUTO": 246, "MANUAL": 96, "NONE": 130}
    assert s["grade"] == {"-": 84, "0": 348, "1": 37, "2": 3}
    assert s["plantStateAtEvent"] == {"가동": 422, "시운전": 49, "폐로": 1}
    assert s["hasSourceDocument"] == 387
