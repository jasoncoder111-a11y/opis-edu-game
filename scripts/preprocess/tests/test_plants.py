"""작업 8: CP-02 호기 레지스트리·별칭·시설 매칭."""

import copy
import json

import pytest
import yaml

from scripts.preprocess import cli
from scripts.preprocess import normalize as nz
from scripts.preprocess import plants as pl
from scripts.preprocess import schemas
from scripts.preprocess.opiscsv import read_master_rows
from scripts.preprocess.paths import OPIS_LIST_URL, Paths

from .conftest import M, copy_principle_inputs, row, write_csv, write_empty_exclusions

REAL = Paths.default()
HEADER = pl.PLANTS_HEADER
GOOD_ROWS = [
    ["Fixture-1", "가상1호기", "PWR", "1000", "960", "WH", "1980-01-01", "1985-01-01", "2017-06-18", "정지"],
    ["Fixture-2", "가상2호기", "PHWR", "700", "", "AECL;KHIC;KAERI", "1990-01-01", "", "-", "건설"],
    ["New-Fixture-1", "신가상1호기", "PWR", "", "", "", "2000-01-01", "2005-01-01", "-", "운영"],
]


# ---- 부록 A ↔ CSV (글자 단위) ----


def _appendix_cells_independent():
    """도메인 문서에서 부록 A 표를 이 테스트 안에서 따로 읽는다(plants.py 파서와 독립)."""
    text = REAL.domain_doc.read_text(encoding="utf-8")
    section = text.split("## 부록 A.", 1)[1].split("\n## ", 1)[0]
    lines = [line for line in section.splitlines() if line.startswith("| ")]
    return [[c.strip() for c in line.strip().strip("|").split("|")] for line in lines]


def test_plants_csv_is_character_identical_to_appendix_a():
    table = _appendix_cells_independent()
    header, rows = pl.read_plants_csv(REAL.plants_csv)
    assert header == table[0]
    assert rows == table[1:]
    assert len(rows) == 32
    # 파서도 같은 결과
    assert pl.parse_appendix_a(REAL.domain_doc) == (header, rows)


def test_write_and_read_csv_roundtrip(tmp_path):
    p = tmp_path / "plants_opis_2026-12-16.csv"
    pl.write_plants_csv(p, HEADER, GOOD_ROWS)
    assert pl.read_plants_csv(p) == (HEADER, GOOD_ROWS)
    assert b"\r\n" not in p.read_bytes()
    assert pl.verified_at_from_filename(p) == "2026-12-16"
    with pytest.raises(pl.PlantsError):
        pl.verified_at_from_filename(tmp_path / "plants.csv")


# ---- 호기 변환 ----


def test_build_units_maps_values_without_changing_them():
    sites, units = pl.build_units(HEADER, GOOD_ROWS, "2026-12-16")
    assert [s["siteId"] for s in sites] == ["fixture", "new-fixture"]
    assert sites[0] == {"siteId": "fixture", "nameKo": "가상", "nameEn": "Fixture", "aliases": []}
    u1, u2, u3 = units
    assert u1 == {
        "unitId": "fixture-1", "siteId": "fixture", "unitNo": 1, "nameKo": "가상1호기", "nameEn": "Fixture-1",
        "reactorType": "PWR", "grossMWe": 1000, "netMWe": 960, "supplier": "WH", "constructionStart": "1980-01-01",
        "commercialOperation": "1985-01-01", "shutdownDate": "2017-06-18", "operatingStatus": "정지",
        "verifiedAt": "2026-12-16", "aliases": [],
    }
    assert (u2["netMWe"], u2["commercialOperation"], u2["shutdownDate"], u2["supplier"]) == (None, None, None, "AECL;KHIC;KAERI")
    assert (u3["grossMWe"], u3["supplier"], u3["siteId"]) == (None, None, "new-fixture")


@pytest.mark.parametrize(
    "patch,needle",
    [
        ({2: "BWR"}, "노형 허용값 밖"),
        ({9: "가동"}, "운영 상태 허용값 밖"),
        ({3: "1,000"}, "정수가 아님"),
        ({6: "1980/01/01"}, "날짜 형식 아님"),
        ({6: ""}, "착공일 없음"),
        ({7: "2020-13-01"}, "날짜 형식 아님"),
        ({1: "가상2호기"}, "형식이 맞지 않음"),
        ({0: "Fixture"}, "형식이 맞지 않음"),
    ],
)
def test_build_units_rejects_bad_values(patch, needle):
    bad = copy.deepcopy(GOOD_ROWS)
    for col, value in patch.items():
        bad[0][col] = value
    with pytest.raises(pl.PlantsError) as exc:
        pl.build_units(HEADER, bad, "2026-12-16")
    assert needle in str(exc.value)


def test_build_units_rejects_header_columns_duplicates_and_site_name():
    with pytest.raises(pl.PlantsError, match="머리줄"):
        pl.build_units(["x"], GOOD_ROWS, "d")
    with pytest.raises(pl.PlantsError, match="열 수"):
        pl.build_units(HEADER, [["Fixture-1"]], "d")
    with pytest.raises(pl.PlantsError, match="중복"):
        pl.build_units(HEADER, [GOOD_ROWS[0], GOOD_ROWS[0]], "d")
    other = copy.deepcopy(GOOD_ROWS[1])
    other[1] = "딴이름2호기"
    with pytest.raises(pl.PlantsError, match="한글 이름이 다름"):
        pl.build_units(HEADER, [GOOD_ROWS[0], other], "d")


# ---- 별칭(BR-08) ----


def _master(tmp_path):
    p = tmp_path / "list.csv"
    write_csv(
        p,
        [
            row(1, "가상1호기", "2000-01-01 00:00", f"{M} 옛가상 1호기 펌프 정지"),
            row(2, "가상2호기 외 1개 호기", "2000-02-02 00:00", f"{M} 옛가상 2호기 정지"),
        ],
    )
    return read_master_rows(p)


def _alias(alias="옛가상1호기", ttype="unit", tid="fixture-1", **ev):
    evidence = {"kind": "OPIS_LIST_ROW", "url": OPIS_LIST_URL, "eventDate": "2000-01-01", "facilityLabel": "가상1호기",
                "title": f"{M} 옛가상 1호기 펌프 정지"}
    evidence.update(ev)
    return {"aliasKo": alias, "target": {"type": ttype, "id": tid}, "evidence": {k: v for k, v in evidence.items() if v is not None}}


def _apply(tmp_path, aliases):
    sites, units = pl.build_units(HEADER, GOOD_ROWS, "2026-12-16")
    pl.apply_aliases(aliases, sites, units, _master(tmp_path))
    return sites, units


def test_valid_aliases_are_attached(tmp_path):
    sites, units = _apply(
        tmp_path,
        [
            _alias(),
            _alias("옛가상", "site", "fixture", eventDate="2000-02-02", facilityLabel="가상2호기 외 1개 호기", title=f"{M} 옛가상 2호기 정지"),
            {"aliasKo": "옛가상2호기", "target": {"type": "unit", "id": "fixture-2"},
             "evidence": {"kind": "REPORT_PAGE", "file": "reports/x.pdf", "page": 2, "quote": "옛가상 2호기(현 가상2호기)"}},
            {"aliasKo": "옛신가상1호기", "target": {"type": "unit", "id": "new-fixture-1"},
             "evidence": {"kind": "PUBLIC_URL", "url": "https://example.org/rename", "note": "가상 공고"}},
        ],
    )
    assert units[0]["aliases"][0]["aliasKo"] == "옛가상1호기"
    assert units[0]["aliases"][0]["evidence"]["kind"] == "OPIS_LIST_ROW"
    assert sites[0]["aliases"][0]["aliasKo"] == "옛가상"
    assert units[1]["aliases"][0]["evidence"]["page"] == 2
    assert units[2]["aliases"][0]["evidence"]["note"] == "가상 공고"
    resolve = pl.make_unit_resolver(units)
    assert resolve("옛가상 1호기") == ("fixture-1", False)


@pytest.mark.parametrize(
    "alias,needle",
    [
        ({"aliasKo": "옛가상1호기", "target": {"type": "unit", "id": "fixture-1"}}, "근거(evidence)가 없거나"),
        (_alias(kind="RUMOR"), "근거(evidence)가 없거나"),
        (_alias(title=None), "없음"),
        (_alias(url="http://insecure"), "https://"),
        (_alias(eventDate="1999-01-01"), "정본 CSV 에 없음"),
        (_alias("옛가상1호기", "unit", "fixture-2"), "대상과 다름"),
        (_alias("엉뚱한이름"), "별칭 '엉뚱한이름' 이(가) 없음"),
        (_alias("가상1호기"), "현재 이름과 같은 별칭"),
        (_alias(ttype="site", tid="nowhere"), "대상 site:nowhere"),
        ({"target": {"type": "unit", "id": "fixture-1"}}, "aliasKo·target 필수"),
        ("문자열", "aliasKo·target 필수"),
        ({"aliasKo": "x", "target": {"type": "unit", "id": "fixture-1"},
          "evidence": {"kind": "REPORT_PAGE", "file": "a.pdf", "page": 0, "quote": "q"}}, "쪽 번호"),
    ],
)
def test_alias_without_valid_evidence_fails(tmp_path, alias, needle):
    with pytest.raises(pl.PlantsError) as exc:
        _apply(tmp_path, [alias])
    assert needle in str(exc.value)


def test_duplicate_alias_fails(tmp_path):
    with pytest.raises(pl.PlantsError, match="두 번"):
        _apply(tmp_path, [_alias(), _alias("옛가상 1호기")])


def test_load_aliases(tmp_path):
    p = tmp_path / "aliases.yaml"
    p.write_text("aliases:\n  - aliasKo: a\n", encoding="utf-8")
    assert pl.load_aliases(p) == [{"aliasKo": "a"}]
    p.write_text("", encoding="utf-8")
    assert pl.load_aliases(p) == []
    p.write_text("aliases: {a: 1}\n", encoding="utf-8")
    with pytest.raises(pl.PlantsError):
        pl.load_aliases(p)


def test_committed_aliases_all_have_valid_evidence():
    data = yaml.safe_load(REAL.aliases_yaml.read_text(encoding="utf-8"))
    assert data["aliases"], "별칭표가 비어 있다"
    for a in data["aliases"]:
        assert a["evidence"]["kind"] in pl.EVIDENCE_KINDS
    # 실제 CSV 로 근거 행까지 다시 확인한다(실패하면 PlantsError)
    reg = pl.load_registry(REAL.plants_csv, REAL.aliases_yaml, read_master_rows(REAL.incidents_csv))
    assert sum(len(x["aliases"]) for x in [*reg.sites, *reg.units]) == len(data["aliases"])


# ---- 시설 매칭(BR-07) ----


def test_resolver_handles_multi_unit_and_errors():
    _, units = pl.build_units(HEADER, GOOD_ROWS, "d")
    resolve = pl.make_unit_resolver(units)
    assert resolve("가상1호기") == ("fixture-1", False)
    assert resolve("가상2호기 외 6개 호기") == ("fixture-2", True)
    with pytest.raises(LookupError, match="없는 시설"):
        resolve("없는3호기")
    with pytest.raises(LookupError, match="형식"):
        resolve("가상")


def test_every_committed_facility_value_matches_a_unit():
    master = read_master_rows(REAL.incidents_csv)
    reg = pl.load_registry(REAL.plants_csv, REAL.aliases_yaml, master)
    resolve = reg.resolver()
    unmatched = []
    multi = 0
    for r in master:
        try:
            unit_id, is_multi = resolve(r.facility_label)
        except LookupError:
            unmatched.append(r.facility_label)
            continue
        multi += is_multi
        assert unit_id in {u["unitId"] for u in reg.units}
        if is_multi:  # 대표 호기 = "외 N개 호기" 앞의 호기(BR-07)
            base = r.facility_label.split(" 외 ")[0]
            assert next(u for u in reg.units if u["unitId"] == unit_id)["nameKo"] == base
    assert unmatched == []
    assert multi == 14


def test_event_state_and_operating_status_are_separate_fields():
    """BR-09: 사건 당시 상태(plantStateAtEvent)와 현재 운영 상태(operatingStatus)를 서로 바꾸지 않는다."""
    master = read_master_rows(REAL.incidents_csv)
    reg = pl.load_registry(REAL.plants_csv, REAL.aliases_yaml, master)
    incidents = nz.normalize_rows(master, reg.resolver())
    assert all("operatingStatus" not in i for i in incidents)
    assert all("plantStateAtEvent" not in u for u in reg.units)
    kori1 = next(u for u in reg.units if u["unitId"] == "kori-1")
    decommissioned = [i for i in incidents if i["plantStateAtEvent"] == "폐로"]
    assert kori1["operatingStatus"] == "정지"
    assert [i["unitIds"] for i in decommissioned] == [["kori-1"]]


# ---- CLI build ----


def _fixture_repo(tmp_path, csv_rows, aliases):
    p = Paths(tmp_path)
    write_csv(p.incidents_csv, csv_rows)
    pl.write_plants_csv(p.plants_csv, HEADER, GOOD_ROWS)
    p.aliases_yaml.parent.mkdir(parents=True, exist_ok=True)
    p.aliases_yaml.write_text(yaml.safe_dump({"aliases": aliases}, allow_unicode=True), encoding="utf-8")
    copy_principle_inputs(tmp_path)
    write_empty_exclusions(tmp_path)
    return p


def test_cli_build_writes_plants_and_incident_draft(tmp_path, capsys):
    p = _fixture_repo(
        tmp_path,
        [row(1, "가상1호기", "2000-01-01 00:00", f"{M} 옛가상 1호기 펌프 정지"), row(2, "가상2호기 외 1개 호기", "2000-02-02 00:00", f"{M} 둘")],
        [_alias()],
    )
    assert cli.main(["--root", str(tmp_path), "build"]) == cli.EXIT_OK
    out = capsys.readouterr().out
    assert "호기 3" in out and "사건: 2건" in out
    plants = json.loads((p.public_data / "plants.json").read_text(encoding="utf-8"))
    schemas.validate("plants", plants)
    draft = json.loads(p.incidents_draft.read_text(encoding="utf-8"))
    assert [i["incidentId"] for i in draft["incidents"]] == ["INC-20000101-0000-fixture-1", "INC-20000202-0000-fixture-2"]
    assert not (p.public_data / "incidents.json").exists()  # 제외 반영 전에는 공개 폴더에 쓰지 않는다(BR-12)
    first = (p.public_data / "plants.json").read_bytes()
    assert cli.main(["--root", str(tmp_path), "build"]) == cli.EXIT_OK
    assert (p.public_data / "plants.json").read_bytes() == first  # 결정적


def test_cli_build_fails_on_out_of_range_value(tmp_path, capsys):
    _fixture_repo(tmp_path, [row(1, "가상1호기", "2000-01-01 00:00", f"{M} 허용값 밖", cause="우주 영향")], [])
    assert cli.main(["--root", str(tmp_path), "build"]) == cli.EXIT_FAILED
    assert "원인 허용값 밖" in capsys.readouterr().err


def test_cli_build_fails_on_unmatched_facility(tmp_path, capsys):
    _fixture_repo(tmp_path, [row(1, "없는9호기", "2000-01-01 00:00", f"{M} 시설")], [])
    assert cli.main(["--root", str(tmp_path), "build"]) == cli.EXIT_FAILED
    assert "없는9호기" in capsys.readouterr().err


def test_cli_build_fails_when_alias_has_no_evidence(tmp_path, capsys):
    _fixture_repo(tmp_path, [row(1, "가상1호기", "2000-01-01 00:00", f"{M} 하나")],
                  [{"aliasKo": "옛가상1호기", "target": {"type": "unit", "id": "fixture-1"}}])
    assert cli.main(["--root", str(tmp_path), "build"]) == cli.EXIT_FAILED
    assert "근거" in capsys.readouterr().err


def test_cli_build_fails_on_bad_csv_header(tmp_path, capsys):
    p = _fixture_repo(tmp_path, [], [])
    write_csv(p.incidents_csv, [], header=["순번"])
    assert cli.main(["--root", str(tmp_path), "build"]) == cli.EXIT_FAILED
