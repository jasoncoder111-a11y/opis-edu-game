"""작업 13: CP-08 검수 게이트와 CP-09 릴리스 빌드.

가상 픽스처(scripts/preprocess/tests/fakerepo.py, [테스트용 가상 사건])로 전체 빌드를 끝까지 돌린다.
결과는 tests/fixtures/release/data/ 에 커밋돼 있고 Vitest 계약 테스트(tests/contract/fixtureRelease.test.ts)가 같은 스키마로 검증한다.
픽스처 결과를 다시 만들려면: UPDATE_RELEASE_FIXTURE=1 python3 -m pytest scripts/preprocess/tests/test_release.py
"""

from __future__ import annotations

import json
import os
import shutil

import pytest
import yaml

from scripts.preprocess import cli
from scripts.preprocess import release as rl
from scripts.preprocess import review as rv
from scripts.preprocess.paths import CONTENT_VERSION, REPO_ROOT, Paths

from .fakerepo import (
    COURSES,
    FATAL_INCIDENT,
    FATAL_TITLE,
    GLOSSARY,
    SCN_ID,
    SCN_INCIDENT,
    approvals,
    g3_record,
    rec,
    write_reviews,
    write_scenario_inputs,
)

FIXTURE_OUT = REPO_ROOT / "tests/fixtures/release/data"
H = "a" * 64
H2 = "b" * 64


def release(paths, *extra):
    return cli.main(["--root", str(paths.root), "release", *extra])


def candidate_hash(paths) -> str:
    return json.loads(paths.release_report.read_text(encoding="utf-8"))["candidateHash"]


def approved_repo(tmp_path):
    p = write_scenario_inputs(tmp_path)
    write_reviews(p, approvals(p))
    return p


def released_repo(tmp_path, capsys=None):
    """승인 기록 + G3_RELEASE 까지 넣고 릴리스를 끝낸 가상 저장소."""
    p = approved_repo(tmp_path)
    assert release(p) == cli.EXIT_FAILED  # 처음에는 G3_RELEASE 기록이 없다
    write_reviews(p, [g3_record(candidate_hash(p))], name="release")
    assert release(p) == cli.EXIT_OK
    return p


def public_texts(p) -> dict[str, str]:
    return {f.relative_to(p.public_data).as_posix(): f.read_text(encoding="utf-8") for f in sorted(p.public_data.rglob("*.json"))}


def report(p) -> dict:
    return json.loads(p.release_report.read_text(encoding="utf-8"))


def entry(p, kind, key) -> dict:
    return next(e for e in report(p)[kind] if (e.get("scenarioId") or e.get("id")) == key)


# ---- CP-08 판정(review.decide) ----


def test_decide_requires_self_check_and_cross_check():
    self_ok = rec("REV-1", "SCENARIO", SCN_ID, H, "AUTHOR_SELF_CHECK", selfCheckReportRef="x")
    cross_ok = rec("REV-2", "SCENARIO", SCN_ID, H, "CROSS_CHECK_APPROVER", at="2099-01-12")
    assert rv.decide([], "SCENARIO", SCN_ID, H).reasons == ["검수 기록 없음(DRAFT)"]
    only_self = rv.decide([self_ok], "SCENARIO", SCN_ID, H)
    assert not only_self.approved and "자체점검만으로는 릴리스하지 않음" in only_self.reasons[0]
    assert only_self.status == "IN_REVIEW"
    only_cross = rv.decide([cross_ok], "SCENARIO", SCN_ID, H)
    assert not only_cross.approved and "AUTHOR_SELF_CHECK 통과 기록 없음(ST-02)" in only_cross.reasons
    both = rv.decide([self_ok, cross_ok], "SCENARIO", SCN_ID, H)
    assert both.approved and both.status == "APPROVED"
    assert (both.self_checked_at, both.cross_checked_at) == ("2099-01-11", "2099-01-12")


def test_decide_invalidates_approval_when_content_changes():
    recs = [rec("REV-1", "SCENARIO", SCN_ID, H, "AUTHOR_SELF_CHECK"), rec("REV-2", "SCENARIO", SCN_ID, H, "CROSS_CHECK_APPROVER")]
    d = rv.decide(recs, "SCENARIO", SCN_ID, H2)
    assert not d.approved and "ST-08" in d.reasons[0]


def test_decide_dissent_waits_for_owner_final():
    base = [rec("REV-1", "SCENARIO", SCN_ID, H, "AUTHOR_SELF_CHECK", at="2099-01-10")]
    for decision in ("CHANGES_REQUESTED", "REJECTED"):
        dissent = rec("REV-2", "SCENARIO", SCN_ID, H, "CROSS_CHECK_APPROVER", decision=decision, at="2099-01-11")
        d = rv.decide(base + [dissent], "SCENARIO", SCN_ID, H)
        assert not d.approved and f"교차검증 이견({decision}) — OWNER_FINAL 결정 대기(BR-40)" in d.reasons
        # 이견보다 앞선 OWNER_FINAL 은 결정이 아니다
        early = rec("REV-0", "SCENARIO", SCN_ID, H, "OWNER_FINAL", at="2099-01-09")
        assert not rv.decide(base + [early, dissent], "SCENARIO", SCN_ID, H).approved
        owner = rec("REV-3", "SCENARIO", SCN_ID, H, "OWNER_FINAL", at="2099-01-12")
        d = rv.decide(base + [dissent, owner], "SCENARIO", SCN_ID, H)
        assert d.approved and d.cross_checked_at == "2099-01-12"
        no = rec("REV-3", "SCENARIO", SCN_ID, H, "OWNER_FINAL", decision="REJECTED", at="2099-01-12")
        d = rv.decide(base + [dissent, no], "SCENARIO", SCN_ID, H)
        assert not d.approved and d.status == "REJECTED"


def test_decide_rejects_same_reviewer_and_owner_veto():
    recs = [rec("REV-1", "SCENARIO", SCN_ID, H, "AUTHOR_SELF_CHECK", reviewer="claude-code"),
            rec("REV-2", "SCENARIO", SCN_ID, H, "CROSS_CHECK_APPROVER", reviewer="claude-code")]
    assert "작성자와 같은 검토자가 교차검증함(ROL-03)" in rv.decide(recs, "SCENARIO", SCN_ID, H).reasons
    veto = [*recs[:1], rec("REV-2", "SCENARIO", SCN_ID, H, "CROSS_CHECK_APPROVER"),
            rec("REV-3", "SCENARIO", SCN_ID, H, "OWNER_FINAL", decision="REJECTED", at="2099-02-01")]
    assert not rv.decide(veto, "SCENARIO", SCN_ID, H).approved


def test_release_record_requires_matching_hash_and_approval():
    g3 = rec("REV-R", "DATASET_RELEASE", CONTENT_VERSION, H, "CROSS_CHECK_APPROVER")
    assert rv.release_record([g3], CONTENT_VERSION, H)["reviewId"] == "REV-R"
    assert rv.release_record([g3], CONTENT_VERSION, H2) is None
    assert rv.release_record([g3], "2000.01.01-1", H) is None
    author = rec("REV-A", "DATASET_RELEASE", CONTENT_VERSION, H, "AUTHOR_SELF_CHECK")
    assert rv.release_record([author], CONTENT_VERSION, H) is None
    no = rec("REV-N", "DATASET_RELEASE", CONTENT_VERSION, H, "OWNER_FINAL", decision="REJECTED", at="2099-02-01")
    assert rv.release_record([g3, no], CONTENT_VERSION, H) is None


def test_load_records_validates(tmp_path):
    p = Paths(tmp_path)
    assert rv.load_records(p.reviews_dir) == []
    write_reviews(p, [rec("REV-1", "SCENARIO", SCN_ID, H, "AUTHOR_SELF_CHECK")])
    with pytest.raises(rv.ReviewError, match="selfCheckReportRef 필요"):
        rv.load_records(p.reviews_dir)
    write_reviews(p, [rec("REV-1", "SCENARIO", SCN_ID, H, "CROSS_CHECK_APPROVER", decision="REJECTED", note=" ")])
    with pytest.raises(rv.ReviewError, match="note 필수"):
        rv.load_records(p.reviews_dir)
    write_reviews(p, [rec("REV-1", "COURSE", "CRS-01", H, "OWNER_FINAL"), rec("REV-1", "COURSE", "CRS-01", H, "OWNER_FINAL")])
    with pytest.raises(rv.ReviewError, match="reviewId 중복: REV-1"):
        rv.load_records(p.reviews_dir)
    write_reviews(p, [{"reviewId": "REV-1"}])
    with pytest.raises(rv.ReviewError, match="fixture.review.yaml"):
        rv.load_records(p.reviews_dir)
    (p.reviews_dir / "fixture.review.yaml").write_text("", encoding="utf-8")
    assert rv.load_records(p.reviews_dir) == []


# ---- CP-09 전체 빌드(가상 픽스처) ----


def test_full_fixture_build_requires_g3_release_then_writes_public_data(tmp_path, capsys):
    p = approved_repo(tmp_path)
    assert release(p) == cli.EXIT_FAILED
    err = capsys.readouterr().err
    assert "G3_RELEASE 승인 기록이 없습니다" in err and "public/data 는 바꾸지 않았습니다" in err
    assert not (p.public_data / "manifest.json").exists()
    assert (p.release_staging / f"scenarios/{SCN_ID}.json").is_file()  # 교차검증자가 볼 후보
    first_hash = candidate_hash(p)

    write_reviews(p, [g3_record(first_hash)], name="release")
    assert release(p) == cli.EXIT_OK
    out = capsys.readouterr().out
    assert "CP-09 릴리스: 2026.12.16-1 (G3_RELEASE REV-REL-1) → public/data/" in out
    texts = public_texts(p)
    assert sorted(texts) == ["courses.json", "glossary.json", "incidents.json", "lessons.json", "manifest.json",
                             "plants.json", "principles.json", f"scenarios/{SCN_ID}.json", "scenarios/index.json"]
    manifest = json.loads(texts["manifest.json"])
    assert manifest["contentVersion"] == CONTENT_VERSION
    assert manifest["builtAt"] == "2099-01-12T10:00+09:00"  # G3_RELEASE reviewedAt — 실행 시각이 아님
    assert manifest["sourceSnapshotDate"] == "2026-12-16" and manifest["masterSetId"] == "opis_30yrs_list.csv"
    assert manifest["counts"] == {"incidents": 4, "scenarios": 1, "lessons": 1, "glossary": 2}
    assert manifest["excludedIncidentIds"] == [FATAL_INCIDENT]
    assert [s["url"] for s in manifest["sources"]] == [
        "https://opis.kins.re.kr/accident/SearchAccidentFailPresent.do",
        "https://opis.kins.re.kr/operation/SearchNationNuclearOperationPresent.do"]
    import hashlib

    for f in manifest["files"]:
        raw = texts[f["path"]].encode("utf-8")
        assert f["sha256"] == hashlib.sha256(raw).hexdigest() and f["bytes"] == len(raw)
    assert "manifest.json" not in [f["path"] for f in manifest["files"]]

    scenario = json.loads(texts[f"scenarios/{SCN_ID}.json"])
    assert scenario["briefing"]["reactorPowerPct"] == 83.2  # 사건 레코드(정본 CSV) 값
    assert scenario["reveal"]["sourceRef"]["eventDate"] == "2099-01-01"
    assert scenario["reviewSummary"] == {"selfCheckedAt": "2099-01-10", "crossCheckedAt": "2099-01-11"}
    assert [b["textKo"] for b in scenario["precursorBlocks"]] == [
        "운전원은 진동 경보를 확인했지만 점검 절차서의 확인 단계를 생략했다.", "급수 유량이 줄어 원자로가 자동 정지했다."]
    assert scenario["precursorBlocks"][0]["evidence"] == {"page": 2, "quote": "점검 절차서의 확인 단계를 생략하고 운전을 계속하였다"}
    assert "evidence" not in scenario["decisionPoints"][0]["choices"][1]
    index = json.loads(texts["scenarios/index.json"])["scenarios"]
    assert index == [{"scenarioId": SCN_ID, "incidentId": SCN_INCIDENT, "titleKo": "[테스트용 가상 사건] 가상 급수펌프 경보",
                      "difficulty": 1, "role": "operator", "principleCodes": ["WP"], "estMinutes": 5, "courseIds": ["CRS-01"]}]
    incidents = json.loads(texts["incidents.json"])["incidents"]
    assert next(i for i in incidents if i["incidentId"] == SCN_INCIDENT)["scenarioId"] == SCN_ID
    glossary = json.loads(texts["glossary.json"])["terms"]
    assert glossary[0]["source"] == {"scenarioId": SCN_ID, "page": 2}  # 인용은 공개 파일에 싣지 않는다

    # 결정적: 다시 돌려도 같은 바이트
    assert release(p) == cli.EXIT_OK
    assert public_texts(p) == texts
    if os.environ.get("UPDATE_RELEASE_FIXTURE"):
        if FIXTURE_OUT.exists():
            shutil.rmtree(FIXTURE_OUT)
        shutil.copytree(p.public_data, FIXTURE_OUT)
    committed = {f.relative_to(FIXTURE_OUT).as_posix(): f.read_text(encoding="utf-8") for f in sorted(FIXTURE_OUT.rglob("*.json"))}
    assert committed == texts, "tests/fixtures/release/data 가 빌드 결과와 다르다(UPDATE_RELEASE_FIXTURE=1 로 다시 만든다)"


def test_excluded_incident_appears_only_in_manifest_excluded_ids(tmp_path):
    """전체 출력 검색: 제외 사건 ID·제목은 manifest.excludedIncidentIds 에만 있다(BR-12)."""
    p = released_repo(tmp_path)
    for rel, text in public_texts(p).items():
        assert FATAL_TITLE not in text, rel
        if rel == "manifest.json":
            data = json.loads(text)
            assert data["excludedIncidentIds"] == [FATAL_INCIDENT]
            data.pop("excludedIncidentIds")
            assert FATAL_INCIDENT not in json.dumps(data)
        else:
            assert FATAL_INCIDENT not in text, rel


def test_check_exclusions_absent_catches_leak():
    class Ex:
        excluded_ids = [FATAL_INCIDENT]

    problems = rl.check_exclusions_absent({"lessons.json": f"... {FATAL_INCIDENT} ..."}, Ex(),
                                          {FATAL_INCIDENT: {"title": FATAL_TITLE}})
    assert problems == [f"제외 사건 {FATAL_INCIDENT} 이(가) lessons.json 에 나옴(BR-12)"]


def test_changed_scenario_after_approval_is_left_out(tmp_path, capsys):
    p = released_repo(tmp_path)
    f = p.scenarios_dir / f"{SCN_ID}.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace("estMinutes: 5", "estMinutes: 6"), encoding="utf-8")
    assert release(p) == cli.EXIT_FAILED  # 후보가 바뀌어 G3_RELEASE 해시가 맞지 않는다
    err = capsys.readouterr()
    assert "G3_RELEASE 승인 기록이 없습니다" in err.err
    assert f"제외됨 {SCN_ID}: 승인 뒤 내용이 바뀜" in err.out
    e = entry(p, "scenarios", SCN_ID)
    assert e["included"] is False and e["verifyPassed"] is True
    # 시나리오가 빠지면 그 시나리오에 기대는 용어(REPORT_QUOTE)·코스도 빠진다
    assert "근거 시나리오" in entry(p, "glossary", "TERM-FIXTURE-1")["reasons"][0]
    assert entry(p, "glossary", "TERM-FIXTURE-2")["included"] is True
    assert "릴리스에 없는 시나리오" in entry(p, "courses", "CRS-01")["reasons"][0]
    # 새 후보를 G3_RELEASE 로 확인하면 시나리오 없이 릴리스된다(미승인 0건, BR-33)
    write_reviews(p, [g3_record(candidate_hash(p))], name="release")
    assert release(p) == cli.EXIT_OK
    texts = public_texts(p)
    assert f"scenarios/{SCN_ID}.json" not in texts
    assert json.loads(texts["scenarios/index.json"])["scenarios"] == []
    assert json.loads(texts["manifest.json"])["counts"] == {"incidents": 4, "scenarios": 0, "lessons": 0, "glossary": 1}
    assert "scenarioId" not in next(i for i in json.loads(texts["incidents.json"])["incidents"] if i["incidentId"] == SCN_INCIDENT)


def test_dissent_excludes_until_owner_final(tmp_path):
    p = write_scenario_inputs(tmp_path)
    recs = approvals(p)
    h = recs[0]["contentHash"]
    recs[1] = rec("REV-SCN-2", "SCENARIO", SCN_ID, h, "CROSS_CHECK_APPROVER", decision="CHANGES_REQUESTED",
                  note="가상 수정 요청", at="2099-01-11")
    write_reviews(p, recs)
    assert release(p) == cli.EXIT_FAILED
    assert "OWNER_FINAL 결정 대기" in " ".join(entry(p, "scenarios", SCN_ID)["reasons"])
    recs.append(rec("REV-SCN-3", "SCENARIO", SCN_ID, h, "OWNER_FINAL", at="2099-01-12"))
    write_reviews(p, recs)
    assert release(p) == cli.EXIT_FAILED  # G3 기록은 아직 없음
    assert entry(p, "scenarios", SCN_ID)["included"] is True


def test_verify_failure_or_retired_status_blocks_release(tmp_path):
    p = approved_repo(tmp_path)
    f = p.scenarios_dir / f"{SCN_ID}.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace("83.2 %로", "85.2 %로"), encoding="utf-8")
    write_reviews(p, approvals(p))  # 바뀐 내용으로 승인했어도 근거 검증이 실패하면 빠진다
    assert release(p) == cli.EXIT_FAILED
    e = entry(p, "scenarios", SCN_ID)
    assert e["included"] is False and e["verifyPassed"] is False and "근거 검증 실패 1건" in e["reasons"][0]

    p2 = write_scenario_inputs(tmp_path / "b")
    f2 = p2.scenarios_dir / f"{SCN_ID}.yaml"
    f2.write_text(f2.read_text(encoding="utf-8").replace("status: IN_REVIEW", "status: RETIRED"), encoding="utf-8")
    write_reviews(p2, approvals(p2))
    assert release(p2) == cli.EXIT_FAILED
    assert entry(p2, "scenarios", SCN_ID)["reasons"] == ["시나리오 status RETIRED"]


def test_report_quote_term_needs_quote_on_page(tmp_path):
    p = write_scenario_inputs(tmp_path)
    data = yaml.safe_load(p.glossary_yaml.read_text(encoding="utf-8"))
    data["terms"][0]["source"]["quote"] = "원문에 없는 가상 인용"
    p.glossary_yaml.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    recs = [r for r in approvals(p) if not r["reviewId"].startswith("REV-TERM-1")]
    from scripts.preprocess.release import item_hash

    recs += [rec("REV-T1-1", "GLOSSARY_TERM", "TERM-FIXTURE-1", item_hash(data["terms"][0]), "AUTHOR_SELF_CHECK"),
             rec("REV-T1-2", "GLOSSARY_TERM", "TERM-FIXTURE-1", item_hash(data["terms"][0]), "CROSS_CHECK_APPROVER")]
    write_reviews(p, recs)
    assert release(p) == cli.EXIT_FAILED
    assert entry(p, "glossary", "TERM-FIXTURE-1")["reasons"] == ["인용이 2쪽에 없음"]


def test_size_budget_failure(tmp_path, monkeypatch, capsys):
    p = approved_repo(tmp_path)
    monkeypatch.setitem(rl.SIZE_BUDGETS, "plants.json", (100, False))
    monkeypatch.setitem(rl.SIZE_BUDGETS, "incidents.json", (100, True))
    monkeypatch.setattr(rl, "SCENARIO_FILE_BUDGET", 100)
    assert release(p) == cli.EXIT_FAILED
    err = capsys.readouterr().err
    assert "크기 예산 초과: plants.json" in err and "incidents.json" in err and "(gzip)" in err
    assert f"크기 예산 초과: scenarios/{SCN_ID}.json" in err


def test_manifest_budget_checked_after_built_at(tmp_path, monkeypatch, capsys):
    p = approved_repo(tmp_path)
    assert release(p) == cli.EXIT_FAILED
    write_reviews(p, [g3_record(candidate_hash(p), at="2099-01-12")], name="release")
    monkeypatch.setitem(rl.SIZE_BUDGETS, "manifest.json", (100, False))
    assert release(p) == cli.EXIT_FAILED
    assert "크기 예산 초과: manifest.json" in capsys.readouterr().err
    monkeypatch.setitem(rl.SIZE_BUDGETS, "manifest.json", (5 * 1024, False))
    assert release(p) == cli.EXIT_OK
    assert json.loads((p.public_data / "manifest.json").read_text(encoding="utf-8"))["builtAt"] == "2099-01-12T00:00+09:00"


def test_release_to_other_folder_and_stale_files_removed(tmp_path, capsys):
    p = released_repo(tmp_path)
    stale = p.public_data / "scenarios/SCN-OLD.json"
    stale.write_text("{}", encoding="utf-8")
    assert release(p) == cli.EXIT_OK
    assert not stale.exists()
    out = tmp_path / "other"
    assert release(p, "--out", str(out)) == cli.EXIT_OK
    assert (out / "manifest.json").is_file()
    assert "→ other/" in capsys.readouterr().out
    outside = tmp_path.parent / f"{tmp_path.name}-outside"
    assert release(p, "--out", str(outside)) == cli.EXIT_OK
    assert f"→ {outside.name}/" in capsys.readouterr().out
    shutil.rmtree(outside)


def test_release_requires_full_text_search(tmp_path, capsys):
    p = approved_repo(tmp_path)
    p.extract_report.unlink()
    assert release(p) == cli.EXIT_FAILED
    assert "원문 전체 검색과 PDF 근거 확인을 하지 못했습니다" in capsys.readouterr().err


def test_release_reports_bad_review_file_and_missing_input(tmp_path, capsys):
    p = approved_repo(tmp_path)
    write_reviews(p, [{"reviewId": "x"}], name="broken")
    assert release(p) == cli.EXIT_FAILED
    assert "검수 기록 형식 오류" in capsys.readouterr().err
    assert cli.main(["--root", str(tmp_path / "empty"), "release"]) == cli.EXIT_MISSING_INPUT


def test_release_without_content_sources(tmp_path):
    """시나리오·용어·코스 소스가 없어도 사건·호기·원칙만으로 후보를 만든다(G3 확인 전에는 쓰지 않음)."""
    p = write_scenario_inputs(tmp_path)
    (p.scenarios_dir / f"{SCN_ID}.yaml").unlink()
    p.glossary_yaml.unlink()
    p.courses_yaml.unlink()
    assert release(p) == cli.EXIT_FAILED
    r = report(p)
    assert r["counts"] == {"incidents": 4, "scenarios": 0, "lessons": 0, "glossary": 0}
    assert r["g3Release"] is None


def test_item_hash_is_order_independent():
    a = {"id": "CRS-01", "titleKo": "가"}
    assert rl.item_hash(a) == rl.item_hash({"titleKo": "가", "id": "CRS-01"})
    assert COURSES["courses"][0]["id"] == "CRS-01" and len(GLOSSARY["terms"]) == 2


def test_fixture_is_not_in_real_public_data():
    """픽스처는 public/data 에 들어가지 않는다."""
    real = Paths.default().public_data
    for f in real.rglob("*.json"):
        text = f.read_text(encoding="utf-8")
        assert "테스트용 가상 사건" not in text and "fixture-1" not in text, f


def test_package_json_has_release_script():
    pkg = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
    assert pkg["scripts"]["data:release"] == "python3 -m scripts.preprocess.cli release"
    for name in ("build", "start", "postinstall", "prepare"):
        assert "python" not in pkg["scripts"].get(name, "")
