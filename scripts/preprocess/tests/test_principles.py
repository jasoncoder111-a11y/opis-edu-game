"""작업 9: CP-03 원칙·속성. 원문과 글자 단위 일치(BR-38), 등급(도메인 3.5절)."""

import json
import re

import pytest

from scripts.preprocess import cli
from scripts.preprocess import principles as pr
from scripts.preprocess import schemas
from scripts.preprocess.paths import Paths

REAL = Paths.default()
TIER_KO = {"핵심(A)": "CORE", "보조(B)": "SUPPORTING", "조직·배경(C)": "ORGANIZATIONAL"}
COUNTS = {"PA": 3, "QA": 4, "CO": 4, "LA": 8, "DM": 3, "WE": 4, "CL": 4, "PI": 4, "RC": 2, "WP": 4}


@pytest.fixture(scope="module")
def doc():
    return pr.build_principles(REAL.principles_ref, REAL.game_tiers_yaml)


def ref_lines():
    lines = REAL.principles_ref.read_text(encoding="utf-8").splitlines()
    return [line for line in lines if re.match(r"^(\d+\.|[A-Z]{2}\d+\.) ", line)]


def test_ten_principles_forty_attributes_pa1_codes(doc):
    assert [p["principleCode"] for p in doc["principles"]] == list(pr.PRINCIPLE_CODES)
    assert [p["principleNo"] for p in doc["principles"]] == list(range(1, 11))
    assert len(doc["attributes"]) == 40
    assert all(re.fullmatch(r"(PA|QA|CO|LA|DM|WE|CL|PI|RC|WP)[1-8]", a["attributeCode"]) for a in doc["attributes"])
    assert not any("." in a["attributeCode"] for a in doc["attributes"])
    assert {p["principleCode"]: len(p["attributeCodes"]) for p in doc["principles"]} == COUNTS
    schemas.validate("principles", doc)


def test_every_text_is_character_identical_to_reference(doc):
    """원칙 문장·원칙명(영문)·속성명·속성 문장을 원문 줄로 다시 조립하면 ref 파일 줄과 한 글자도 다르지 않다."""
    rebuilt = []
    attrs = {a["attributeCode"]: a for a in doc["attributes"]}
    for p in doc["principles"]:
        rebuilt.append(f"{p['principleNo']}. {p['statementKo']}({p['principleCode']}, {p['labelEn']})")
        for code in p["attributeCodes"]:
            a = attrs[code]
            rebuilt.append(f"{code}. [{a['labelKo']}] {a['statementKo']}")
    assert rebuilt == ref_lines()
    assert len(rebuilt) == 50


def test_special_characters_are_preserved(doc):
    attrs = {a["attributeCode"]: a for a in doc["attributes"]}
    assert "수직•수평" in attrs["CO3"]["statementKo"]  # U+2022 그대로
    assert attrs["LA3"]["labelKo"] == "인센티브, 보상 및 징벌"
    assert attrs["PI1"]["statementKo"].endswith("운영개선프로그램(CAP)을 운영한다.")
    assert attrs["RC1"]["statementKo"].startswith("원자력안전에 관한 우려사항을 제기 할 수")  # 원문 띄어쓰기 유지


def test_matches_domain_section_3_4_tables(doc):
    """도메인 3.4절 표(원칙 문장·영문명, 속성명·속성 문장)와도 같다."""
    text = REAL.domain_doc.read_text(encoding="utf-8")
    sec = text.split("### 3.4 ", 1)[1].split("\n### ", 1)[0]
    prin = re.findall(r"^\| (\d+) \| ([A-Z]{2}) \| (.+?) \| (.+?) \| (\d+) \|$", sec, re.M)
    attr = re.findall(r"^\| ([A-Z]{2}\d) \| \[(.+?)\] \| (.+?) \|$", sec, re.M)
    assert [(int(n), c, s, e) for n, c, s, e, _ in prin] == [
        (p["principleNo"], p["principleCode"], p["statementKo"], p["labelEn"]) for p in doc["principles"]
    ]
    assert attr == [(a["attributeCode"], a["labelKo"], a["statementKo"]) for a in doc["attributes"]]


def test_all_forty_have_tier_equal_to_domain_3_5(doc):
    text = REAL.domain_doc.read_text(encoding="utf-8")
    sec = text.split("### 3.5 ", 1)[1].split("\n### ", 1)[0]
    table = {code: TIER_KO[t] for code, t in re.findall(r"^\| ([A-Z]{2}\d) \| \[.+?\] \| (.+?) \|$", sec, re.M)}
    assert len(table) == 40
    assert {a["attributeCode"]: a["gameTier"] for a in doc["attributes"]} == table
    assert pr.load_game_tiers(REAL.game_tiers_yaml) == table


def test_source_citation(doc):
    assert doc["source"] == "사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반"


# ---- 오류 처리 ----

MINI = """# 제목
(출처)

1. 가상 원칙 문장.(PA, Fixture One)
PA1. [가상] 가상 속성 문장.
"""


def test_parse_reports_count_and_format_problems():
    with pytest.raises(pr.PrinciplesError) as exc:
        pr.parse_reference(MINI + "형식이 아닌 줄\n")
    msg = str(exc.value)
    assert "원칙이 10개가 아님" in msg and "속성이 40개가 아님" in msg and "형식이 아님" in msg


@pytest.mark.parametrize(
    "text,needle",
    [
        ("2. 가상.(PA, X)\nPA1. [a] b\n", "원칙 번호"),
        ("1. 가상.(ZZ, X)\nZZ1. [a] b\n", "원칙 코드 허용값 밖"),
        ("1. 가상.(PA, X)\nQA1. [a] b\n", "속성 코드 'QA1'"),
        ("1. 가상.(PA, X)\nPA2. [a] b\n", "속성 코드 'PA2'"),
    ],
)
def test_parse_rejects_wrong_codes(text, needle):
    with pytest.raises(pr.PrinciplesError) as exc:
        pr.parse_reference(text)
    assert needle in str(exc.value)


def test_tiers_missing_invalid_and_extra(tmp_path):
    attrs = [{"attributeCode": "PA1"}, {"attributeCode": "PA2"}]
    with pytest.raises(pr.PrinciplesError) as exc:
        pr.apply_tiers(attrs, {"PA1": "CRITICAL", "QA9": "CORE"})
    msg = str(exc.value)
    assert "PA1: 등급 허용값 밖" in msg and "PA2: 등급 없음" in msg and "QA9" in msg
    p = tmp_path / "t.yaml"
    p.write_text("tiers: [1, 2]\n", encoding="utf-8")
    with pytest.raises(pr.PrinciplesError):
        pr.load_game_tiers(p)
    p.write_text("", encoding="utf-8")
    assert pr.load_game_tiers(p) == {}


def _copy_real_inputs(root):
    import shutil

    for rel in ["data-src/opis/opis_30yrs_list.csv", "data-src/opis/plants_opis_2026-12-16.csv", "content/aliases.yaml", "content/exclusions.yaml",
                "docs/ref-khnp-safety-culture-model.md", "content/game-tiers.yaml"]:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REAL.root / rel, root / rel)


def test_cli_build_output_equals_committed_public_data(tmp_path):
    """저장소 입력을 복사해 build 하면 커밋된 public/data 의 principles.json·plants.json 과 바이트 단위로 같다."""
    _copy_real_inputs(tmp_path)
    assert cli.main(["--root", str(tmp_path), "build"]) == cli.EXIT_OK
    for name in ["principles.json", "plants.json"]:
        assert (tmp_path / "public/data" / name).read_bytes() == (REAL.public_data / name).read_bytes(), name
    written = json.loads((tmp_path / "public/data/principles.json").read_text(encoding="utf-8"))
    assert written == pr.build_principles(REAL.principles_ref, REAL.game_tiers_yaml)


def test_cli_build_fails_when_tier_missing(tmp_path, capsys):
    _copy_real_inputs(tmp_path)
    tiers = REAL.game_tiers_yaml.read_text(encoding="utf-8").replace("  WP4: CORE  # [절차 준수]\n", "")
    (tmp_path / "content/game-tiers.yaml").write_text(tiers, encoding="utf-8")
    assert cli.main(["--root", str(tmp_path), "build"]) == cli.EXIT_FAILED
    assert "WP4: 등급 없음" in capsys.readouterr().err
