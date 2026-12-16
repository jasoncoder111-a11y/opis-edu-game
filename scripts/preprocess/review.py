"""CP-08 검수 게이트(작업 13, 도메인 BR-33·BR-40·ENT-13·VO-08·VO-09·VO-15·ST-01~ST-09·ROL-01~ROL-05).

content/reviews/*.review.yaml 의 검수 기록(ReviewRecord)으로 항목마다 릴리스 포함 여부를 판정한다.

판정 규칙(같은 contentHash 기록만 유효 — 승인 뒤 내용이 바뀌면 이전 기록은 모두 무효, ST-08)
1. AUTHOR_SELF_CHECK 가 APPROVED 여야 한다(ST-02). 시나리오는 근거 검증 리포트 경로(selfCheckReportRef)가 필요하다
2. CROSS_CHECK_APPROVER 의 마지막 기록이 APPROVED 이고, 작성자와 다른 검토자여야 한다(ST-03, ROL-03)
3. 교차검증자의 CHANGES_REQUESTED/REJECTED(이견)가 하나라도 있으면 그 뒤의 OWNER_FINAL APPROVED 가 있어야 한다(BR-40)
4. OWNER_FINAL 의 마지막 결정이 REJECTED/CHANGES_REQUESTED 이면 제외한다(ST-04, ST-07)
데이터셋 릴리스는 DATASET_RELEASE 대상의 G3_RELEASE 기록(CROSS_CHECK_APPROVER 또는 OWNER_FINAL, APPROVED)이 필요하다(BR-33).
자체점검만 통과한 콘텐츠는 릴리스하지 않는다.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from scripts.preprocess import schemas

SELF = "AUTHOR_SELF_CHECK"
CROSS = "CROSS_CHECK_APPROVER"
OWNER = "OWNER_FINAL"
APPROVED = "APPROVED"
DISSENT = ("REJECTED", "CHANGES_REQUESTED")
GATE_RELEASE = "G3_RELEASE"
CONTENT_GATES = ("G1_SOURCE", "G2_SCENARIO")


class ReviewError(ValueError):
    """검수 기록 파일 형식 오류."""


@dataclass
class Decision:
    approved: bool
    reasons: list[str] = field(default_factory=list)
    self_checked_at: str | None = None
    cross_checked_at: str | None = None

    @property
    def status(self) -> str:
        """판정 결과를 검수 상태(VO-08) 이름으로: 승인이면 APPROVED, 아니면 IN_REVIEW(또는 반려)."""
        if self.approved:
            return APPROVED
        return "REJECTED" if any("반려" in r for r in self.reasons) else "IN_REVIEW"


def load_records(reviews_dir: Path) -> list[dict]:
    """content/reviews/*.review.yaml 전부(파일 이름순, 파일 안 순서 유지). reviewId 는 유일해야 한다."""
    records: list[dict] = []
    if not reviews_dir.exists():
        return records
    problems = []
    for f in sorted(reviews_dir.glob("*.review.yaml")):
        data = yaml.safe_load(f.read_text(encoding="utf-8")) or {"records": []}
        errs = schemas.errors("review-records", data)
        if errs:
            problems += [f"content/reviews/{f.name}{e}" for e in errs]
            continue
        for r in data["records"]:
            if r["decision"] in DISSENT and not r["note"].strip():
                problems.append(f"content/reviews/{f.name}: {r['reviewId']} — 반려·수정 요청은 note 필수(ST-04, ST-05)")
            if r["reviewerRole"] == SELF and r["targetType"] == "SCENARIO" and r["decision"] == APPROVED \
                    and "selfCheckReportRef" not in r:
                problems.append(f"content/reviews/{f.name}: {r['reviewId']} — 시나리오 자체점검에는 selfCheckReportRef 필요")
            records.append({**r, "_file": f.name})
    ids = [r["reviewId"] for r in records]
    problems += [f"reviewId 중복: {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    if problems:
        raise ReviewError("검수 기록 형식 오류(%d건):\n  %s" % (len(problems), "\n  ".join(problems)))
    return records


def _when(r: dict) -> str:
    """reviewedAt 정렬 키: 날짜만 있으면 그날 00:00."""
    v = r["reviewedAt"]
    return v if "T" in v else f"{v}T00:00+09:00"


def _order(records: list[dict]) -> list[dict]:
    # 같은 시각이면 기록 순서(파일 이름순, 파일 안 순서)
    return [r for _, _, r in sorted((_when(r), i, r) for i, r in enumerate(records))]


def decide(records: list[dict], target_type: str, target_id: str, content_hash: str) -> Decision:
    """한 항목(시나리오·용어·코스)의 릴리스 포함 여부."""
    mine = [r for r in records if r["targetType"] == target_type and r["targetId"] == target_id]
    current = _order([r for r in mine if r["contentHash"] == content_hash and r["gate"] in CONTENT_GATES])
    reasons: list[str] = []
    if not mine:
        return Decision(False, ["검수 기록 없음(DRAFT)"])
    if not current:
        return Decision(False, ["승인 뒤 내용이 바뀜 — 기록의 contentHash 와 현재 내용이 다름(ST-08, 다시 ST-02부터)"])

    selfs = [r for r in current if r["reviewerRole"] == SELF]
    crosses = [r for r in current if r["reviewerRole"] == CROSS]
    owners = [r for r in current if r["reviewerRole"] == OWNER]
    self_ok = bool(selfs) and selfs[-1]["decision"] == APPROVED
    if not self_ok:
        reasons.append("AUTHOR_SELF_CHECK 통과 기록 없음(ST-02)")
    authors = {r["reviewer"] for r in selfs}
    dissents = [r for r in crosses if r["decision"] in DISSENT]
    owner_last = owners[-1] if owners else None
    cross_at = None

    if owner_last and owner_last["decision"] != APPROVED:
        reasons.append(f"OWNER_FINAL {owner_last['decision']} — 반려(ST-04)")
    elif dissents:
        if owner_last is None or _when(owner_last) < _when(dissents[-1]):
            reasons.append(f"교차검증 이견({dissents[-1]['decision']}) — OWNER_FINAL 결정 대기(BR-40)")
        else:
            cross_at = owner_last["reviewedAt"]
    else:
        if not crosses or crosses[-1]["decision"] != APPROVED:
            reasons.append("CROSS_CHECK_APPROVER 승인 기록 없음 — 자체점검만으로는 릴리스하지 않음(BR-40)")
        elif crosses[-1]["reviewer"] in authors:
            reasons.append("작성자와 같은 검토자가 교차검증함(ROL-03)")
        else:
            cross_at = crosses[-1]["reviewedAt"]
    approved = self_ok and not reasons
    return Decision(
        approved,
        reasons,
        self_checked_at=selfs[-1]["reviewedAt"][:10] if self_ok else None,
        cross_checked_at=cross_at[:10] if (approved and cross_at) else None,
    )


def release_record(records: list[dict], content_version: str, candidate_hash: str) -> dict | None:
    """G3_RELEASE 승인 기록(마지막 것). 대상 = DATASET_RELEASE/<contentVersion>, contentHash = 후보 해시."""
    found = _order(
        [
            r for r in records
            if r["targetType"] == "DATASET_RELEASE" and r["targetId"] == content_version and r["gate"] == GATE_RELEASE
            and r["contentHash"] == candidate_hash and r["reviewerRole"] in (CROSS, OWNER)
        ]
    )
    if not found or found[-1]["decision"] != APPROVED:
        return None
    return found[-1]
