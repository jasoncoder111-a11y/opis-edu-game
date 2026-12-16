"""작업 12: 시나리오 소스 형식과 CP-07 근거 검증기(docs/3-architecture.md 4.3절·5.3절 규칙 1~7).

가상 픽스처(가짜 쪽 텍스트 + [테스트용 가상 사건] 시나리오)만 쓴다. 실제 보고서·실제 사건 내용은 쓰지 않는다.
"""

from __future__ import annotations

import copy
import json

import pytest
import yaml

from scripts.preprocess import cli
from scripts.preprocess import exclusions as exm
from scripts.preprocess import schemas
from scripts.preprocess import verify as vf
from scripts.preprocess.pipeline import load_base

from .fakerepo import (
    FATAL_INCIDENT,
    INVESTIGATING_INCIDENT,
    NO_DOC_INCIDENT,
    SCANNED_INCIDENT,
    SCN_ID,
    SCN_YAML,
    write_scenario_inputs,
)

SOURCE = yaml.safe_load(SCN_YAML.read_text(encoding="utf-8"))


@pytest.fixture()
def repo(tmp_path):
    return write_scenario_inputs(tmp_path)


def context(paths):
    base = load_base(paths)
    ex = exm.resolve(exm.load_exclusions_yaml(paths.exclusions_yaml), base.incidents)
    return vf.make_context(paths, base, set(ex.excluded_ids))


def run(paths, sc: dict, name: str | None = None) -> dict:
    f = paths.scenarios_dir / f"{name or sc.get('scenarioId', SCN_ID)}.yaml"
    f.write_text(yaml.safe_dump(sc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return vf.verify_scenario(f, context(paths))


def failures(rep: dict) -> dict[str, list[dict]]:
    return {r["rule"]: r["failures"] for r in rep["rules"] if r["failures"]}


def messages(rep: dict, rule: str) -> str:
    return "\n".join(f"{f['location']}: {f['message']}" for f in failures(rep).get(rule, []))


def mutate(fn) -> dict:
    sc = copy.deepcopy(SOURCE)
    fn(sc)
    return sc


# ---- 형식(스키마) ----


def test_fixture_is_valid_and_marked_fictional():
    assert schemas.errors("scenario-source", SOURCE) == []
    assert SOURCE["titleKo"].startswith("[테스트용 가상 사건]")


@pytest.mark.parametrize(
    "path",
    [
        ("facts", 0),
        ("timeline", 0),
        ("reveal", "summaryKo", 0),
        ("links", 0),
        ("decisionPoints", 0, "contextFacts", 0),
    ],
)
def test_schema_fails_when_fact_has_no_evidence(path):
    sc = copy.deepcopy(SOURCE)
    node = sc
    for key in path:
        node = node[key]
    del node["evidence"]
    errs = schemas.errors("scenario-source", sc)
    assert any("'evidence' is a required property" in e for e in errs), errs


def test_schema_fails_without_lesson_evidence_or_breakpoint_evidence():
    sc = mutate(lambda s: s["lessons"][0].update(evidenceRefs=[]))
    assert schemas.errors("scenario-source", sc)
    sc = mutate(lambda s: s["breakpoint"].pop("evidence"))
    assert schemas.errors("scenario-source", sc)


def test_schema_precursor_block_shape():
    bad = mutate(lambda s: s["precursorBlocks"][0].update(hp=0))
    assert any("hp" in e for e in schemas.errors("scenario-source", bad))
    bad = mutate(lambda s: s["precursorBlocks"][0].update(textKo="블록에 직접 쓴 문장"))
    assert schemas.errors("scenario-source", bad)  # 문장은 사실(facts) 참조로만 — 근거 없는 문장 금지


def test_schema_failure_is_reported_as_r0_and_other_rules_skipped(repo):
    rep = run(repo, mutate(lambda s: s["timeline"][0].pop("evidence")))
    assert rep["passed"] is False
    assert "R0" in failures(rep)
    assert {r["rule"]: r["status"] for r in rep["rules"]}["R1"] == "SKIPPED"


def test_unreadable_yaml_is_r0(repo):
    f = repo.scenarios_dir / f"{SCN_ID}.yaml"
    f.write_text("scenarioId: [깨진\n", encoding="utf-8")
    rep = vf.verify_scenario(f, context(repo))
    assert rep["scenarioId"] == SCN_ID and "YAML 을 읽지 못함" in messages(rep, "R0")
    f.write_text("- 목록\n", encoding="utf-8")
    assert vf.verify_scenario(f, context(repo))["scenarioId"] == SCN_ID


# ---- 통과 표본 ----


def test_fixture_passes_every_rule(repo):
    rep = run(repo, SOURCE)
    assert failures(rep) == {}
    assert rep["passed"] is True
    assert [r["rule"] for r in rep["rules"]] == ["R0", "R1", "R2", "R3", "R4", "R5", "R6"]
    assert all(r["status"] == "PASS" for r in rep["rules"])
    assert rep["contentHash"] == vf.content_hash(repo.scenarios_dir / f"{SCN_ID}.yaml")


# ---- 규칙 1 인용 존재 ----


def test_r1_quote_mismatch(repo):
    rep = run(repo, mutate(lambda s: s["facts"][1]["evidence"].update(quote="점검 절차서를 모두 따르고 운전을 멈추었다")))
    assert "facts[1].evidence.quote: 2쪽 텍스트에 인용이 없음" in messages(rep, "R1")


def test_r1_quote_on_wrong_page_and_missing_page(repo):
    rep = run(repo, mutate(lambda s: s["timeline"][0]["evidence"].update(page=1)))
    assert "timeline[0].evidence.quote: 1쪽 텍스트에 인용이 없음" in messages(rep, "R1")
    rep = run(repo, mutate(lambda s: s["timeline"][0]["evidence"].update(page=9)))
    assert "원문에 9쪽이 없음" in messages(rep, "R1")


def test_r1_quote_length_limits(repo):
    rep = run(repo, mutate(lambda s: s["facts"][0]["evidence"].update(quote="가상1호기")))
    assert "인용 길이 5자" in messages(rep, "R1")
    rep = run(repo, mutate(lambda s: s["facts"][0]["evidence"].update(quote="가" * 201)))
    assert "인용 길이 201자" in messages(rep, "R1")


def test_r1_whitespace_and_line_breaks_are_normalized(repo):
    """쪽 텍스트의 여러 칸 공백·줄바꿈('점검하도\\n  록')을 지운 뒤 비교한다."""
    sc = mutate(lambda s: s["timeline"][0]["evidence"].update(quote="가상 급수펌프 A의 진동 경보를"))
    assert "R1" not in failures(run(repo, sc))
    assert SOURCE["lessons"][0]["evidenceRefs"][0]["quote"] == "절차서에 따라 점검하도록"


def test_r1_source_document_not_in_cache(repo):
    rep = run(repo, mutate(lambda s: s.update(sourceDocument="data-src/opis/reports/기타/2099-01-01_없는 파일.pdf")))
    assert "sourceDocument: 쪽별 텍스트에서 이 원문 파일을 찾지 못함" in messages(rep, "R1")
    (repo.pages_dir / "INC-20990101-0900-fixture-1.json").unlink()
    rep = run(repo, SOURCE)
    assert "찾지 못함" in messages(rep, "R1")


# ---- 규칙 2 숫자·날짜 일치 ----


def test_r2_number_mismatch(repo):
    rep = run(repo, mutate(lambda s: s["facts"][0].update(textKo="가상1호기는 원자로출력 85.2 %로 운전 중이었다.")))
    assert "facts[0].textKo: 숫자 85.2" in messages(rep, "R2")


def test_r2_numbers_from_csv_row_are_allowed(repo):
    """CSV 행(일자·시각·출력)에 있는 값은 인용에 없어도 된다."""
    sc = mutate(lambda s: s["timeline"][0].update(textKo="2099년 1월 1일 09:00에 가상 급수펌프 A의 진동 경보가 났다."))
    assert "R2" not in failures(run(repo, sc))
    sc = mutate(lambda s: s["timeline"][0].update(textKo="오후 3시에 가상 급수펌프 A의 진동 경보가 났다."))
    assert "timeline[0].textKo: 숫자 3" in messages(run(repo, sc), "R2")


def test_r2_non_fact_text_checks_against_all_quotes(repo):
    sc = mutate(lambda s: s["decisionPoints"][0].update(promptKo="출력 83.2 % 에서 경보가 났다. 어떻게 할까?"))
    assert "R2" not in failures(run(repo, sc))
    sc = mutate(lambda s: s["decisionPoints"][0].update(promptKo="경보 7개가 났다. 어떻게 할까?"))
    assert "decisionPoints[0].promptKo: 숫자 7" in messages(run(repo, sc), "R2")


# ---- 규칙 3 호기·고유명사 ----


def test_r3_other_unit_name(repo):
    rep = run(repo, mutate(lambda s: s["timeline"][0].update(textKo="가상2호기의 진동 경보가 났다.")))
    assert "'가상2호기'(fixture-2)은(는) 이 사건의 호기가 아님" in messages(rep, "R3")


def test_r3_unknown_unit_name(repo):
    rep = run(repo, mutate(lambda s: s["timeline"][0].update(textKo="없는3호기의 진동 경보가 났다.")))
    assert "알 수 없는 호기명 '없는3호기'" in messages(rep, "R3")


def test_r3_own_unit_passes_with_or_without_space(repo):
    sc = mutate(lambda s: s["timeline"][0].update(textKo="가상 1호기의 진동 경보가 났다."))
    assert "R3" not in failures(run(repo, sc))


# ---- 규칙 4 코드·ID 유효성 ----


def test_r4_unknown_attribute_code(repo):
    rep = run(repo, mutate(lambda s: s["links"][0].update(attributeCode="WP9")))
    assert "principles.json 에 없는 속성 코드 'WP9'" in messages(rep, "R4")


def test_r4_attribute_not_under_principle(repo):
    rep = run(repo, mutate(lambda s: s["links"][0].update(attributeCode="QA2")))
    assert "속성 'QA2' 의 원칙(QA)이 함께 적은 원칙에 없음" in messages(rep, "R4")


def test_r4_organizational_attribute_cannot_score(repo):
    rep = run(repo, mutate(lambda s: s["decisionPoints"][0]["choices"][0]["attributeEffects"].append(
        {"attributeCode": "LA1", "delta": 1})))
    assert "조직·배경(ORGANIZATIONAL) 속성 'LA1' 은 점수에 쓸 수 없음(BR-39)" in messages(rep, "R4")


def test_r4_precursor_block_codes_and_fact_reference(repo):
    def bad(s):
        s["precursorBlocks"][0]["requiredCode"] = "LA1"
        s["precursorBlocks"][1]["factId"] = f"{SCN_ID}-F9"
        s["precursorBlocks"].append({"blockId": f"{SCN_ID}-B9", "factId": f"{SCN_ID}-F1", "requiredCode": "QA9", "hp": 1})

    msg = messages(run(repo, mutate(bad)), "R4")
    assert "precursorBlocks[0].requiredCode: 조직·배경(ORGANIZATIONAL) 속성 'LA1'" in msg
    assert "precursorBlocks[1].factId: facts 에 없는 사실 ID" in msg
    assert f"precursorBlocks[2].blockId: 전조 블록 ID 는 '{SCN_ID}-B3'" in msg
    assert "없는 속성 코드 'QA9'" in msg


def test_r4_precursor_block_principle_code(repo):
    sc = mutate(lambda s: s["precursorBlocks"][1].update(requiredCode="WP"))
    assert "R4" not in failures(run(repo, sc))


def test_r4_ids_follow_naming_rules(repo):
    def bad(s):
        s["scenarioId"] = "SCN-20990101-0900-fixture-9"
        s["timeline"][0]["cardId"] = "SCN-X-T1"

    msg = messages(run(repo, mutate(bad), name=SCN_ID), "R4")
    assert f"scenarioId 는 '{SCN_ID}' 이어야 함" in msg
    assert "카드 ID" in msg and "판단 지점 ID" in msg and "선택지 ID" in msg and "교훈 ID" in msg and "사실 ID" in msg

    msg = messages(run(repo, mutate(lambda s: s["breakpoint"]["validCardIds"].append(f"{SCN_ID}-T9"))), "R4")
    assert "타임라인에 없는 카드 ID" in msg


def test_r4_unknown_principle_and_wrong_attribute_label(repo):
    def bad(s):
        s["lessons"][0]["principleCodes"] = ["WP"]
        s["lessons"][0]["attributeCodes"] = ["QA2"]
        s["lessons"][0]["titleKo"] = "WP4(절차 지키기)를 기억한다"
        s["breakpoint"]["validAttributeCodes"] = ["QA2"]

    msg = messages(run(repo, mutate(bad)), "R4")
    assert "속성명 '절차 지키기' 이(가) 원문 '절차 준수' 과(와) 다름(BR-38)" in msg
    assert "lessons[0].attributeCodes[0]" in msg and "breakpoint.validAttributeCodes[0]" in msg
    ok = mutate(lambda s: s["lessons"][0].update(titleKo="WP4(절차 준수)를 기억한다"))
    assert "R4" not in failures(run(repo, ok))


def test_r4_principle_code_must_exist(repo, monkeypatch):
    # 스키마가 원칙 코드를 막지만, principles.json 과의 대조도 따로 한다(원칙이 줄어든 경우)
    ctx = context(repo)
    ctx.principles_doc = copy.deepcopy(ctx.principles_doc)
    ctx.principles_doc["principles"] = [p for p in ctx.principles_doc["principles"] if p["principleCode"] != "WP"]
    f = repo.scenarios_dir / f"{SCN_ID}.yaml"
    msg = "\n".join(x["message"] for x in failures(vf.verify_scenario(f, ctx))["R4"])
    assert "principles.json 에 없는 원칙 코드 'WP'" in msg


def test_r4_glossary_ids_must_exist(repo):
    repo.glossary_yaml.unlink()
    msg = messages(run(repo, SOURCE), "R4")
    assert "timeline[1].glossaryIds: content/glossary.yaml 에 없는 용어 'TERM-FIXTURE-1'" in msg
    assert "facts[2].glossaryIds" in msg


# ---- 규칙 5 사건 자격 ----


def _for_incident(s, iid):
    s["incidentId"] = iid
    s["scenarioId"] = "SCN-" + iid[len("INC-"):]


@pytest.mark.parametrize(
    "iid, expected",
    [
        (FATAL_INCIDENT, "제외 사건(content/exclusions.yaml)은 시나리오로 만들 수 없음(BR-12)"),
        (NO_DOC_INCIDENT, "원문 PDF 가 없는 사건(형식 None, BR-37)"),
        (INVESTIGATING_INCIDENT, "조사중·평가예정 사건은 시나리오로 만들 수 없음(BR-06)"),
        ("INC-20990909-0900-fixture-1", "정본 CSV 사건에 없는 incidentId(BR-35)"),
    ],
)
def test_r5_ineligible_incidents(repo, iid, expected):
    sc = mutate(lambda s: _for_incident(s, iid))
    assert expected in messages(run(repo, sc), "R5")


def test_r5_scanned_document_is_not_a_candidate(repo):
    def to_scanned(s):
        _for_incident(s, SCANNED_INCIDENT)
        s["sourceDocument"] = "data-src/opis/reports/기계 결함/2099-05-05_[테스트용 가상 사건] 가상 스캔본 사건.pdf"

    assert "원문 텍스트 품질 SCANNED" in messages(run(repo, mutate(to_scanned)), "R5")


def test_r5_requires_extract_report(repo):
    repo.extract_report.unlink()
    assert "추출 품질 리포트가 없음" in messages(run(repo, SOURCE), "R5")


# ---- 규칙 6 표현 규칙 ----


@pytest.mark.parametrize(
    "text, expected",
    [
        ("끔찍한 진동 경보가 났다.", "금지 표현 '끔찍한'"),
        ("이것이 정답이다.", "금지 표현 '정답'"),
        ("책임자는 누구인가.", "금지 표현 '책임자는'"),
        ("작업자가 사망했다.", "사망 묘사 '사망'"),
        ("작업자가 골절을 입었다.", "부상 묘사 '골절' 이(가) 이 문장의 인용에 없음"),
        ("김철수 과장이 경보를 확인했다.", "개인 실명으로 보이는 표기 '김철수 과장'"),
        ("홍○○ 운전원이 경보를 확인했다.", "개인을 가리키는 표기 '홍○○'"),
    ],
)
def test_r6_expression_rules(repo, text, expected):
    rep = run(repo, mutate(lambda s: s["decisionPoints"][0]["choices"][0].update(feedbackKo=text)))
    assert expected in messages(rep, "R6")


def test_r6_site_name_followed_by_title_is_not_a_person(repo):
    sc = mutate(lambda s: s["decisionPoints"][0]["choices"][0].update(feedbackKo="절차서를 따르면 경보를 놓치지 않는다."))
    assert "R6" not in failures(run(repo, sc))


def test_r6_is_fictional_missing_or_real_choice_without_evidence(repo):
    rep = run(repo, mutate(lambda s: s["decisionPoints"][0]["choices"][0].pop("isFictional")))
    assert "decisionPoints[0].choices[0]: isFictional 이 없음" in messages(rep, "R6")
    rep = run(repo, mutate(lambda s: s["decisionPoints"][0]["choices"][1].pop("evidence")))
    assert "실제 기록 선택지(isFictional: false)에 evidence 가 없음" in messages(rep, "R6")


# ---- 규칙 7 리포트 ----


def test_r7_report_has_rule_results_and_failure_positions(repo, capsys):
    sc = mutate(lambda s: s["facts"][0].update(textKo="가상1호기는 원자로출력 85.2 %로 운전 중이었다."))
    (repo.scenarios_dir / f"{SCN_ID}.yaml").write_text(yaml.safe_dump(sc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    assert cli.main(["--root", str(repo.root), "verify", SCN_ID]) == cli.EXIT_FAILED
    err = capsys.readouterr().err
    assert "[R2 숫자·날짜 일치] facts[0].textKo (줄 " in err
    report = json.loads((repo.cache_reports / f"{SCN_ID}.verify.json").read_text(encoding="utf-8"))
    assert report["scenarioId"] == SCN_ID and report["passed"] is False
    r2 = next(r for r in report["rules"] if r["rule"] == "R2")
    assert r2["status"] == "FAIL"
    (fail,) = r2["failures"]
    assert fail["location"] == "facts[0].textKo" and isinstance(fail["line"], int) and fail["text"].startswith("가상1호기")
    assert str(repo.root) not in json.dumps(report, ensure_ascii=False)


def test_line_index_maps_paths_to_lines():
    idx = vf.line_index("a: 1\nb:\n  - x: 2\n    y: 3\n")
    assert idx["a"] == 1 and idx["b[0].y"] == 4
    assert vf.line_index("a: [\n") == {}


# ---- CLI(npm run data:verify -- <scenarioId>) ----


def test_cli_verify_single_scenario(repo, capsys):
    other = mutate(lambda s: _for_incident(s, NO_DOC_INCIDENT))
    (repo.scenarios_dir / f"{other['scenarioId']}.yaml").write_text(yaml.safe_dump(other, allow_unicode=True), encoding="utf-8")
    assert cli.main(["--root", str(repo.root), "verify", SCN_ID]) == cli.EXIT_OK
    out = capsys.readouterr().out
    assert f"{SCN_ID}: 통과" in out and "1/1 통과" in out
    assert not (repo.cache_reports / f"{other['scenarioId']}.verify.json").exists()
    # 전체 검증에서는 원문 없는 사건 시나리오가 실패한다
    assert cli.main(["--root", str(repo.root), "verify"]) == cli.EXIT_FAILED
    assert "1/2 통과" in capsys.readouterr().out


def test_cli_verify_unknown_id_and_empty_dir(repo, capsys):
    assert cli.main(["--root", str(repo.root), "verify", "SCN-없음"]) == cli.EXIT_MISSING_INPUT
    assert "content/scenarios/SCN-없음.yaml" in capsys.readouterr().err
    (repo.scenarios_dir / f"{SCN_ID}.yaml").unlink()
    assert cli.main(["--root", str(repo.root), "verify"]) == cli.EXIT_OK
    assert "검증할 시나리오가 없습니다" in capsys.readouterr().out
    repo.scenarios_dir.rmdir()
    assert vf.scenario_files(repo) == {}


def test_cli_verify_file_name_must_match_scenario_id(repo, capsys):
    (repo.scenarios_dir / f"{SCN_ID}.yaml").rename(repo.scenarios_dir / "SCN-다른이름.yaml")
    assert cli.main(["--root", str(repo.root), "verify"]) == cli.EXIT_FAILED
    assert "파일 이름(SCN-다른이름.yaml)과 scenarioId 가 다름" in capsys.readouterr().err


def test_cli_verify_warns_without_extract_report_and_fails_on_bad_exclusions(repo, capsys):
    repo.extract_report.unlink()
    assert cli.main(["--root", str(repo.root), "verify"]) == cli.EXIT_FAILED
    assert "추출 품질 리포트가 없습니다" in capsys.readouterr().err
    repo.exclusions_yaml.write_text("exclusions: 잘못된 값\nkept: []\n", encoding="utf-8")
    assert cli.main(["--root", str(repo.root), "verify"]) == cli.EXIT_FAILED
    assert "verify 실패" in capsys.readouterr().err


def test_package_json_data_verify_runs_cli():
    pkg = json.loads((vf.Path(__file__).resolve().parents[3] / "package.json").read_text(encoding="utf-8"))
    assert pkg["scripts"]["data:verify"] == "python3 -m scripts.preprocess.cli verify"
