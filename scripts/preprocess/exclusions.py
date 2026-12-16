"""CP-04 사망사고 제외(작업 11, 도메인 BR-12·ENT-19·VO-13·OQ-14, PRD CP-04·RSK-10).

- content/exclusions.yaml 의 제외 기록(사유 FATALITY 등)을 사건 ID 로 바꿔 출력에서 뺀다
- 제목 키워드(인명, 사망, 부상, 안전사고)와 원문 전체 텍스트("사망", "별표 1.7")로 후보를 뽑는다
- 후보가 제외(exclusions)나 유지 결정(kept)에 없으면 결정 전까지 빌드를 멈춘다(사용자 확인 목록으로 보고)
- 근거 인용은 원문(쪽별 텍스트 캐시) 또는 정본 CSV 제목에 실제로 있어야 한다
추정으로 사망 여부를 판단하지 않는다. 판단은 최종 결정자(OWNER_FINAL)가 한다.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from scripts.preprocess import schemas
from scripts.preprocess.textnorm import compact, quote_in_page

TITLE_KEYWORDS = ("인명", "사망", "부상", "안전사고")  # BR-12
FULLTEXT_KEYWORDS = {"사망": "사망", "별표 1.7": "별표1.7"}  # 표시용 → 공백 제거 후 찾을 문자열(PRD CP-04)
CONTEXT_CHARS = 30
CSV_EVIDENCE_FILE = "data-src/opis/opis_30yrs_list.csv"

DECISION_EXCLUDED = "EXCLUDED"
DECISION_KEPT = "KEPT"
DECISION_UNDECIDED = "UNDECIDED"


class ExclusionError(ValueError):
    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("사망사고 제외(CP-04) 검사 실패(%d건):\n  %s" % (len(problems), "\n  ".join(problems)))


@dataclass
class ExclusionSet:
    excluded: dict[str, dict] = field(default_factory=dict)  # incidentId → 기록
    kept: dict[str, dict] = field(default_factory=dict)

    @property
    def excluded_ids(self) -> list[str]:
        return sorted(self.excluded)


def load_exclusions_yaml(path: Path) -> dict:
    if not path.exists():
        raise ExclusionError([f"제외 기록 파일이 없습니다: content/{path.name} (BR-12, 도메인 OQ-14 확정 목록을 옮깁니다)"])
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    try:
        schemas.validate("exclusions", data)
    except schemas.SchemaValidationError as exc:
        raise ExclusionError([str(exc)]) from exc
    return data


def key_text(key: dict) -> str:
    return f"{key['date']} {key['facilityLabel']} — {key['title']}"


def resolve(data: dict, incidents: list[dict]) -> ExclusionSet:
    """incidentKey(일자·시설·제목) → incidentId. 꼭 한 건과 맞아야 한다."""
    index: dict[tuple[str, str, str], list[str]] = {}
    for inc in incidents:
        ref = inc["sourceRef"]
        index.setdefault((ref["eventDate"], ref["facilityLabel"], ref["title"]), []).append(inc["incidentId"])
    out = ExclusionSet()
    problems = []
    for section, target in (("exclusions", out.excluded), ("kept", out.kept)):
        for rec in data[section]:
            k = rec["incidentKey"]
            ids = index.get((k["date"], k["facilityLabel"], k["title"]), [])
            if len(ids) != 1:
                problems.append(f"{section}: 정본 CSV 에서 {len(ids)}건과 맞음(1건이어야 함) — {key_text(k)}")
                continue
            if ids[0] in out.excluded or ids[0] in out.kept:
                problems.append(f"{section}: 같은 사건이 두 번 나옴 — {key_text(k)}")
                continue
            target[ids[0]] = rec
    if problems:
        raise ExclusionError(problems)
    return out


def title_hits(title: str) -> list[str]:
    return [k for k in TITLE_KEYWORDS if k in title]


def text_hits(pages_doc: dict) -> list[dict]:
    """쪽별 텍스트 캐시 한 사건 → [{path, page, keyword, context}]."""
    hits = []
    for doc in pages_doc["documents"]:
        for page in doc["pages"]:
            flat = compact(page["text"])
            for label, needle in FULLTEXT_KEYWORDS.items():
                for m in re.finditer(re.escape(needle), flat):
                    hits.append(
                        {
                            "path": doc["path"],
                            "page": page["page"],
                            "keyword": label,
                            "context": flat[max(0, m.start() - CONTEXT_CHARS): m.end() + CONTEXT_CHARS],
                        }
                    )
    return hits


def check_evidence(ex: ExclusionSet, incidents: dict[str, dict], cache_dir: Path) -> list[str]:
    """근거 인용이 원문(쪽 캐시) 또는 정본 CSV 제목에 실제로 있는지. 쪽 캐시가 없으면 확인하지 못한 것으로 보고한다."""
    problems = []
    for iid, rec in sorted({**ex.excluded, **ex.kept}.items()):
        ev = rec["evidence"]
        where = key_text(rec["incidentKey"])
        if ev["file"] == CSV_EVIDENCE_FILE:
            if compact(ev["quote"]) not in compact(incidents[iid]["sourceRef"]["title"]):
                problems.append(f"근거 인용이 CSV 제목에 없음 — {where}")
            continue
        if not ev["file"].endswith(".pdf") or not ev.get("pages"):
            problems.append(f"근거는 정본 CSV 또는 보고서 PDF 쪽이어야 함 — {where}")
            continue
        cache = cache_dir / "pages" / f"{iid}.json"
        if not cache.exists():
            problems.append(f"쪽별 텍스트 캐시가 없어 근거를 확인하지 못함(extract 먼저) — {where}")
            continue
        doc = next((d for d in json.loads(cache.read_text(encoding="utf-8"))["documents"] if d["path"] == ev["file"]), None)
        if doc is None:
            problems.append(f"근거 파일이 이 사건의 보고서가 아님: {ev['file']} — {where}")
            continue
        texts = {p["page"]: p["text"] for p in doc["pages"]}
        if not any(quote_in_page(ev["quote"], texts.get(n, "")) for n in ev["pages"]):
            problems.append(f"근거 인용이 {ev['pages']}쪽에 없음 — {where}")
    return problems


def scan(incidents: list[dict], ex: ExclusionSet, cache_dir: Path, extract_report: dict | None) -> dict:
    """키워드 후보 리포트. extract_report 가 없으면 원문 전체 검색을 하지 못한 것으로 표시한다."""
    by_id = {i["incidentId"]: i for i in incidents}
    searched = extract_report is not None
    cand: dict[str, dict] = {}
    for inc in incidents:
        hits = title_hits(inc["sourceRef"]["title"])
        if hits:
            cand.setdefault(inc["incidentId"], {"titleKeywords": [], "textHits": []})["titleKeywords"] = hits
    not_searchable = []
    if searched:
        for doc_ids in sorted({iid for f in extract_report["files"] for iid in f["incidentIds"]}):
            cache = cache_dir / "pages" / f"{doc_ids}.json"
            if not cache.exists():
                continue
            hits = text_hits(json.loads(cache.read_text(encoding="utf-8")))
            if hits:
                cand.setdefault(doc_ids, {"titleKeywords": [], "textHits": []})["textHits"] = hits
        for f in extract_report["files"]:
            if f["quality"] != "OK":
                not_searchable.append({"path": f["path"], "quality": f["quality"], "incidentIds": f["incidentIds"]})
        for h in extract_report["hwpSkipped"]:
            not_searchable.append({"path": h["path"], "quality": "HWP", "incidentIds": h["incidentIds"]})

    candidates = []
    for iid in sorted(cand):
        if iid not in by_id:  # 캐시는 있는데 정본에 없는 사건(있을 수 없음 — 방어)
            continue
        inc = by_id[iid]
        decision = DECISION_EXCLUDED if iid in ex.excluded else DECISION_KEPT if iid in ex.kept else DECISION_UNDECIDED
        candidates.append(
            {
                "incidentId": iid,
                "date": inc["sourceRef"]["eventDate"],
                "facilityLabel": inc["facilityLabel"],
                "title": inc["sourceRef"]["title"],
                "hasSourceDocument": inc["hasSourceDocument"],
                **cand[iid],
                "decision": decision,
            }
        )
    return {
        "keywords": {"title": list(TITLE_KEYWORDS), "fullText": list(FULLTEXT_KEYWORDS)},
        "fullTextSearched": searched,
        "candidates": candidates,
        "unresolved": [c["incidentId"] for c in candidates if c["decision"] == DECISION_UNDECIDED],
        "excludedIncidentIds": ex.excluded_ids,
        "keptIncidentIds": sorted(ex.kept),
        "notSearchable": not_searchable,
        "incidentsWithoutPdf": sum(1 for i in incidents if i["sourceDocumentFormat"] != "pdf"),
    }


def apply(incidents: list[dict], ex: ExclusionSet) -> list[dict]:
    return [i for i in incidents if i["incidentId"] not in ex.excluded]


def unresolved_problems(report: dict) -> list[str]:
    return [
        f"결정 안 된 후보(사용자 확인 필요): {c['date']} {c['facilityLabel']} — {c['title']} "
        f"(제목 {c['titleKeywords'] or '-'}, 원문 {len(c['textHits'])}곳)"
        for c in report["candidates"]
        if c["decision"] == DECISION_UNDECIDED
    ]


def scan_markdown(report: dict) -> str:
    lines = [
        "# 사망사고 키워드 검색 리포트 (CP-04)",
        "",
        "`python3 -m scripts.preprocess.cli build`가 만든 요약이다(작업 11). 손으로 고치지 않는다.",
        "제외·유지 결정의 정본은 `content/exclusions.yaml`이고, 결정 근거는 도메인 `BR-12`·`OQ-14`다.",
        "",
        f"- 제목 키워드: {', '.join(report['keywords']['title'])}",
        f"- 원문 전체 검색: {', '.join(report['keywords']['fullText'])} (공백을 지우고 검색) — "
        + ("검색함" if report["fullTextSearched"] else "**검색 안 함(extract 먼저)**"),
        f"- 제외 {len(report['excludedIncidentIds'])}건, 유지 결정 {len(report['keptIncidentIds'])}건, "
        f"**결정 안 된 후보 {len(report['unresolved'])}건**",
        "",
        "## 후보",
        "",
        "| 결정 | 일자 | 시설 | 제목 | 제목 키워드 | 원문 검색 |",
        "|---|---|---|---|---|---|",
    ]
    for c in report["candidates"]:
        hits = "; ".join(f"p.{h['page']} {h['keyword']}" for h in c["textHits"]) or "-"
        title = c["title"].replace("|", "\\|")
        lines.append(
            f"| {c['decision']} | {c['date']} | {c['facilityLabel']} | {title} | "
            f"{', '.join(c['titleKeywords']) or '-'} | {hits} |"
        )
    lines += [
        "",
        "## 원문 검색 문맥 (제외 확정이 아닌 후보만)",
        "",
        "제외가 확정된 사건은 문맥을 싣지 않는다(근거는 `content/exclusions.yaml`). 같은 쪽·키워드는 첫 문맥만 싣는다.",
        "",
    ]
    shown = 0
    for c in report["candidates"]:
        if c["decision"] == DECISION_EXCLUDED:
            continue
        seen = set()
        for h in c["textHits"]:
            if (h["path"], h["page"], h["keyword"]) in seen:
                continue
            seen.add((h["path"], h["page"], h["keyword"]))
            name = h["path"].rsplit("/", 1)[-1]
            lines.append(f"- [{c['decision']}] {c['date']} {c['facilityLabel']} `{name}` p.{h['page']} ({h['keyword']}): …{h['context']}…")
            shown += 1
    if not shown:
        lines.append("없음")
    ns = report["notSearchable"]
    lines += [
        "",
        "## 원문 검색이 닿지 않는 범위",
        "",
        f"- 텍스트를 뽑지 못한(OK 아님) PDF·HWP {len(ns)}개: 제목 키워드로만 걸러진다. 목록은 `data-src/opis/EXTRACTION.md`",
        f"- 원문 PDF가 없는 사건(미등록·HWP) {report['incidentsWithoutPdf']}건: 제목 키워드로만 걸러진다",
        "",
    ]
    return "\n".join(lines)
