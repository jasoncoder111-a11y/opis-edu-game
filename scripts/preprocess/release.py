"""CP-09 릴리스 빌드(작업 13, 도메인 ENT-17·BR-12·BR-31·BR-33·BR-40, docs/3-architecture.md 4.1~4.2절·5.2절).

승인(APPROVED)된 항목만으로 public/data 9종(+ 시나리오 본문 파일)을 만든다.

1. CP-01~CP-04: 사건·호기·원칙 + 사망사고 제외(원문 전체 검색까지 끝난 상태여야 함, strict)
2. 시나리오: CP-07 근거 검증 통과 + CP-08 검수 게이트 통과(review.decide)한 것만
3. 용어·코스: 항목별 검수 통과 + (용어) 근거 시나리오가 릴리스에 있고 인용이 원문 쪽에 있음 + (코스) 시나리오가 모두 릴리스에 있음
4. 스키마 검증, 크기 예산(4.2절), 제외 사건이 manifest.excludedIncidentIds 밖에 없는지 전체 출력 검색
5. 후보 해시(builtAt 을 뺀 manifest 의 sha256)에 대한 G3_RELEASE 승인 기록이 있어야 출력 폴더에 쓴다(BR-33).
   기록이 없으면 후보를 .cache/release/ 에 두고 .cache/reports/release.json(릴리스 리포트)에 후보 해시를 남긴 채 실패한다.
builtAt 은 실행 시각이 아니라 G3_RELEASE 기록의 reviewedAt 이다 — 같은 입력이면 같은 바이트가 나온다.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from scripts.preprocess import review as rv
from scripts.preprocess import schemas
from scripts.preprocess import verify as vf
from scripts.preprocess.jsonio import dumps_stable
from scripts.preprocess.paths import (
    CONTENT_VERSION,
    OPIS_LIST_URL,
    OPIS_OPERATION_URL,
    SCHEMA_VERSION,
    SOURCE_SNAPSHOT_DATE,
)
from scripts.preprocess.textnorm import quote_in_page

MASTER_SET_ID = "opis_30yrs_list.csv"
SOURCES = [
    {"label": "KINS OPIS 사건·고장 현황", "url": OPIS_LIST_URL},
    {"label": "KINS OPIS 원전운전현황", "url": OPIS_OPERATION_URL},
]

KB = 1024
# docs/3-architecture.md 4.2절 크기 예산 [기본값 적용, 변경 가능]. "gzip" 표시가 있는 파일만 gzip 크기로 잰다
SIZE_BUDGETS = {
    "manifest.json": (5 * KB, False),
    "incidents.json": (120 * KB, True),
    "plants.json": (10 * KB, False),
    "principles.json": (15 * KB, False),
    "scenarios/index.json": (10 * KB, False),
    "lessons.json": (60 * KB, True),
    "glossary.json": (20 * KB, False),
    "courses.json": (3 * KB, False),
}
SCENARIO_FILE_BUDGET = 50 * KB
BLOCKED_STATUSES = ("RETIRED", "REJECTED")  # 작성자 표시가 이 값이면 승인 기록과 상관없이 뺀다


class ReleaseError(RuntimeError):
    def __init__(self, problems: list[str], report: dict | None = None):
        self.problems = problems
        self.report = report
        super().__init__("릴리스 빌드(CP-09) 실패(%d건):\n  %s" % (len(problems), "\n  ".join(problems)))


@dataclass
class Candidate:
    files: dict[str, dict]  # public/data 기준 경로 → 문서(manifest 제외)
    manifest_base: dict  # builtAt 을 뺀 manifest
    candidate_hash: str
    report: dict
    problems: list[str] = field(default_factory=list)


def item_hash(item: dict) -> str:
    """용어·코스 항목의 contentHash: 정렬 JSON 의 sha256."""
    return hashlib.sha256(json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _versioned(body: dict) -> dict:
    return {"schemaVersion": SCHEMA_VERSION, "contentVersion": CONTENT_VERSION, **body}


def _load_yaml(path: Path, schema: str, key: str) -> list[dict]:
    if not path.exists():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {key: []}
    schemas.validate(schema, data)
    return data[key]


# ---- 시나리오 → 공개 JSON ----


def scenario_document(sc: dict, incident: dict, decision: rv.Decision) -> dict:
    """시나리오 소스 + 사건 레코드 → scenarios/<scenarioId>.json. 브리핑·원인·등급·sourceRef 는 사건 레코드 값(BR-01)."""
    facts = {f["factId"]: f for f in sc.get("facts", [])}
    doc = _versioned(
        {
            "scenarioId": sc["scenarioId"],
            "incidentId": sc["incidentId"],
            "titleKo": sc["titleKo"],
            "difficulty": sc["difficulty"],
            "role": sc["role"],
            "briefing": {
                "facilityLabel": incident["facilityLabel"],
                "unitIds": incident["unitIds"],
                "eventDateTime": incident["eventDateTime"],
                "plantStateAtEvent": incident["plantStateAtEvent"],
                "reactorPowerPct": incident["reactorPowerPct"],
                "systemSide": incident["systemSide"],
            },
            "timeline": sc["timeline"],
            "decisionPoints": [
                {
                    **dp,
                    # 공개 선택지는 evidence 를 싣지 않는다(근거는 소스·검증 리포트에 남음)
                    "choices": [{k: v for k, v in ch.items() if k != "evidence"} for ch in dp["choices"]],
                }
                for dp in sc["decisionPoints"]
            ],
            "breakpoint": sc["breakpoint"],
            "reveal": {
                "summaryKo": sc["reveal"]["summaryKo"],
                "causeCategory": incident["causeCategory"],
                "tripType": incident["tripType"],
                "grade": incident["grade"],
                "sourceRef": incident["sourceRef"],
            },
            "links": sc["links"],
            "lessonIds": [les["lessonId"] for les in sc["lessons"]],
            "reviewSummary": {"selfCheckedAt": decision.self_checked_at, "crossCheckedAt": decision.cross_checked_at},
        }
    )
    if sc.get("precursorBlocks"):
        doc["precursorBlocks"] = [
            {
                "blockId": b["blockId"],
                "textKo": facts[b["factId"]]["textKo"],
                "evidence": facts[b["factId"]]["evidence"],
                "requiredCode": b["requiredCode"],
                "hp": b["hp"],
            }
            for b in sc["precursorBlocks"]
        ]
    return doc


# ---- 후보 만들기 ----


def build_candidate(paths, base, ex) -> Candidate:
    from scripts.preprocess import normalize as nz
    from scripts.preprocess.exclusions import apply

    records = rv.load_records(paths.reviews_dir)
    ctx = vf.make_context(paths, base, set(ex.excluded_ids))
    incidents_by_id = base.incident_by_id()
    problems: list[str] = []
    report: dict = {"contentVersion": CONTENT_VERSION, "scenarios": [], "glossary": [], "courses": []}

    # 시나리오
    released: dict[str, dict] = {}  # scenarioId → 소스
    scenario_docs: dict[str, dict] = {}
    for sid, f in vf.scenario_files(paths).items():
        rep = vf.run_verify(paths, ctx, {sid: f})[0]
        entry = {"scenarioId": sid, "contentHash": rep["contentHash"], "verifyPassed": rep["passed"], "included": False,
                 "reasons": []}
        if not rep["passed"]:
            entry["reasons"].append(f"근거 검증 실패 {rep['failureCount']}건({paths.rel(vf.report_path(paths, sid))})")
        sc = yaml.safe_load(f.read_text(encoding="utf-8")) if rep["passed"] else None
        decision = rv.decide(records, "SCENARIO", sid, rep["contentHash"])
        entry["reviewStatus"] = decision.status
        entry["reasons"] += decision.reasons
        if sc and sc["status"] in BLOCKED_STATUSES:
            entry["reasons"].append(f"시나리오 status {sc['status']}")
        if sc and decision.approved and not entry["reasons"]:
            entry["included"] = True
            released[sid] = sc
            scenario_docs[sid] = scenario_document(sc, incidents_by_id[sc["incidentId"]], decision)
        report["scenarios"].append(entry)

    # 용어
    terms_out = []
    for term in _load_yaml(paths.glossary_yaml, "glossary-source", "terms"):
        entry = {"id": term["id"], "included": False, "reasons": []}
        decision = rv.decide(records, "GLOSSARY_TERM", term["id"], item_hash(term))
        entry["reasons"] += decision.reasons
        src = term["source"]
        if term["sourceKind"] == "REPORT_QUOTE":
            sc = released.get(src["scenarioId"])
            if sc is None:
                entry["reasons"].append(f"근거 시나리오 {src['scenarioId']} 이(가) 릴리스에 없음")
            else:
                _, pages = vf.source_pages(ctx, sc)
                if not quote_in_page(src["quote"], pages.get(src["page"], "")):
                    entry["reasons"].append(f"인용이 {src['page']}쪽에 없음")
        if decision.approved and not entry["reasons"]:
            entry["included"] = True
            public_src = {k: v for k, v in src.items() if k != "quote"}
            terms_out.append({**{k: v for k, v in term.items() if k != "source"}, "source": public_src})
        report["glossary"].append(entry)

    # 코스
    courses_out = []
    for course in _load_yaml(paths.courses_yaml, "courses-source", "courses"):
        entry = {"id": course["id"], "included": False, "reasons": []}
        decision = rv.decide(records, "COURSE", course["id"], item_hash(course))
        entry["reasons"] += decision.reasons
        missing = [s for s in course["scenarioIds"] if s not in released]
        if missing:
            entry["reasons"].append("릴리스에 없는 시나리오: " + ", ".join(missing))
        if decision.approved and not entry["reasons"]:
            entry["included"] = True
            courses_out.append(course)
        report["courses"].append(entry)

    # 공개 파일
    kept = apply(base.incidents, ex)
    by_incident = {sc["incidentId"]: sid for sid, sc in released.items()}
    incidents = [{**i, "scenarioId": by_incident[i["incidentId"]]} if i["incidentId"] in by_incident else i for i in kept]
    course_ids: dict[str, list[str]] = {}
    for c in courses_out:
        for s in c["scenarioIds"]:
            course_ids.setdefault(s, []).append(c["id"])
    index = []
    lessons = []
    for sid, sc in sorted(released.items()):
        principles = sorted({lk["principleCode"] for lk in sc["links"]} | set(sc["breakpoint"]["validPrincipleCodes"]))
        index.append({"scenarioId": sid, "incidentId": sc["incidentId"], "titleKo": sc["titleKo"],
                      "difficulty": sc["difficulty"], "role": sc["role"], "principleCodes": principles,
                      "estMinutes": sc["estMinutes"], "courseIds": sorted(course_ids.get(sid, []))})
        for les in sc["lessons"]:
            lessons.append({"lessonId": les["lessonId"], "scenarioId": sid, "incidentId": sc["incidentId"],
                            "principleCodes": les["principleCodes"], "attributeCodes": les["attributeCodes"],
                            "titleKo": les["titleKo"], "textKo": les["textKo"], "evidenceRefs": les["evidenceRefs"]})

    files: dict[str, dict] = {
        "incidents.json": nz.incidents_document(incidents),
        "plants.json": base.plants_doc,
        "principles.json": base.principles_doc,
        "scenarios/index.json": _versioned({"scenarios": index}),
        "lessons.json": _versioned({"lessons": lessons}),
        "glossary.json": _versioned({"terms": sorted(terms_out, key=lambda t: t["id"])}),
        "courses.json": _versioned({"courses": sorted(courses_out, key=lambda c: c["id"])}),
    }
    for sid, doc in scenario_docs.items():
        files[f"scenarios/{sid}.json"] = doc

    schema_of = {"incidents.json": "incidents", "plants.json": "plants", "principles.json": "principles",
                 "scenarios/index.json": "scenarios-index", "lessons.json": "lessons", "glossary.json": "glossary",
                 "courses.json": "courses"}
    for rel, doc in files.items():
        problems += [f"{rel}{e}" for e in schemas.errors(schema_of.get(rel, "scenario"), doc)]

    texts = {rel: dumps_stable(doc) for rel, doc in sorted(files.items())}
    manifest_base = _versioned(
        {
            "sourceSnapshotDate": SOURCE_SNAPSHOT_DATE,
            "masterSetId": MASTER_SET_ID,
            "counts": {"incidents": len(incidents), "scenarios": len(index), "lessons": len(lessons),
                       "glossary": len(terms_out)},
            "excludedIncidentIds": ex.excluded_ids,
            "files": [{"path": rel, "sha256": _sha(t), "bytes": len(t.encode("utf-8"))} for rel, t in texts.items()],
            "sources": SOURCES,
        }
    )
    problems += check_budgets(texts)
    problems += check_exclusions_absent(texts, ex, incidents_by_id)
    candidate_hash = _sha(dumps_stable(manifest_base))
    report |= {
        "candidateHash": candidate_hash,
        "counts": manifest_base["counts"],
        "excludedIncidentIds": ex.excluded_ids,
        "files": manifest_base["files"],
    }
    return Candidate(files, manifest_base, candidate_hash, report, problems)


def check_budgets(texts: dict[str, str]) -> list[str]:
    out = []
    for rel, text in texts.items():
        raw = text.encode("utf-8")
        if rel.startswith("scenarios/") and rel != "scenarios/index.json":
            limit, gz = SCENARIO_FILE_BUDGET, False
        else:
            limit, gz = SIZE_BUDGETS[rel]
        size = len(gzip.compress(raw, mtime=0)) if gz else len(raw)
        if size > limit:
            out.append(f"크기 예산 초과: {rel} {size:,}바이트{'(gzip)' if gz else ''} > {limit:,}바이트(4.2절)")
    return out


def check_exclusions_absent(texts: dict[str, str], ex, incidents_by_id: dict[str, dict]) -> list[str]:
    """제외 사건의 ID·제목이 manifest.excludedIncidentIds 밖 어떤 출력에도 없어야 한다(BR-12)."""
    out = []
    for iid in ex.excluded_ids:
        title = incidents_by_id[iid]["title"]
        for rel, text in texts.items():
            if iid in text or title in text:
                out.append(f"제외 사건 {iid} 이(가) {rel} 에 나옴(BR-12)")
    return out


def final_manifest(manifest_base: dict, release_rec: dict) -> dict:
    when = release_rec["reviewedAt"]
    built_at = when if "T" in when else f"{when}T00:00+09:00"
    manifest = {**manifest_base, "builtAt": built_at}
    schemas.validate("manifest", manifest)
    return manifest


def write_tree(out_dir: Path, texts: dict[str, str]) -> None:
    """out_dir 를 texts 와 같게 만든다(이전 릴리스의 남은 시나리오 파일은 지움)."""
    keep = set(texts)
    if out_dir.exists():
        for f in sorted(out_dir.rglob("*.json")):
            rel = f.relative_to(out_dir).as_posix()
            if rel not in keep:
                f.unlink()
    for rel, text in texts.items():
        target = out_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")


def run_release(paths, out_dir: Path | None = None) -> dict:
    """릴리스를 만든다. 성공하면 out_dir(기본 public/data)에 쓰고 릴리스 리포트를 돌려준다. 실패하면 ReleaseError."""
    from scripts.preprocess.cli import run_exclusions
    from scripts.preprocess.jsonio import write_json
    from scripts.preprocess.pipeline import load_base

    out_dir = out_dir or paths.public_data
    base = load_base(paths)
    ex, _, _ = run_exclusions(paths, base.incidents, strict=True)
    cand = build_candidate(paths, base, ex)
    texts = {rel: dumps_stable(doc) for rel, doc in sorted(cand.files.items())}

    staging = paths.release_staging
    if staging.exists():
        shutil.rmtree(staging)
    write_tree(staging, texts)

    problems = list(cand.problems)
    rec = rv.release_record(rv.load_records(paths.reviews_dir), CONTENT_VERSION, cand.candidate_hash)
    if rec is None:
        problems.append(
            f"G3_RELEASE 승인 기록이 없습니다 — 교차검증자(CROSS_CHECK_APPROVER)가 릴리스 리포트 "
            f"{paths.rel(paths.release_report)} 와 후보 {paths.rel(staging)}/ 를 확인한 뒤 content/reviews/release.review.yaml 에 "
            f"targetType DATASET_RELEASE, targetId {CONTENT_VERSION}, gate G3_RELEASE, contentHash {cand.candidate_hash} 로 기록합니다(BR-33)"
        )
    cand.report["g3Release"] = {"reviewId": rec["reviewId"], "reviewer": rec["reviewer"], "reviewedAt": rec["reviewedAt"]} if rec else None
    cand.report["problems"] = problems
    write_json(paths.release_report, cand.report)
    if problems:
        raise ReleaseError(problems, cand.report)

    manifest = final_manifest(cand.manifest_base, rec)
    texts["manifest.json"] = dumps_stable(manifest)
    budget = check_budgets({"manifest.json": texts["manifest.json"]})
    if budget:
        raise ReleaseError(budget, cand.report)
    write_tree(out_dir, texts)
    return cand.report
