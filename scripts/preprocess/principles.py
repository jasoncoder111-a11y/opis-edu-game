"""CP-03 안전문화 원칙·속성(작업 9, 도메인 3.4절·3.5절·ENT-07·ENT-18·VO-10·VO-11·VO-14·BR-38·BR-39).

입력
- docs/ref-khnp-safety-culture-model.md: 사용자 제공 한수원 10원칙·40속성 원문(정본). 문구를 한 글자도 바꾸지 않는다
- content/game-tiers.yaml: 속성 게임 적용 등급(도메인 3.5절)
출력: principles.json
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from scripts.preprocess.paths import CONTENT_VERSION, SCHEMA_VERSION

SOURCE_CITATION = "사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반"
PRINCIPLE_CODES = ("PA", "QA", "CO", "LA", "DM", "WE", "CL", "PI", "RC", "WP")  # VO-10
GAME_TIERS = ("CORE", "SUPPORTING", "ORGANIZATIONAL")  # VO-14
PRINCIPLE_RE = re.compile(r"^(?P<no>\d+)\. (?P<statement>.+?)\((?P<code>[A-Z]{2}), (?P<label_en>[^()]+)\)$")
ATTRIBUTE_RE = re.compile(r"^(?P<code>(?P<principle>[A-Z]{2})(?P<n>\d+))\. \[(?P<label>[^\[\]]+)\] (?P<statement>.+)$")


class PrinciplesError(ValueError):
    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("원칙·속성 오류(%d건):\n  %s" % (len(problems), "\n  ".join(problems)))


def parse_reference(text: str) -> tuple[list[dict], list[dict]]:
    """ref 원문 → (원칙 10개, 속성 40개). 첫 원칙 줄 앞(제목·출처 줄)은 건너뛰고, 그 뒤 형식에 안 맞는 줄은 오류."""
    principles: list[dict] = []
    attributes: list[dict] = []
    problems: list[str] = []
    started = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        pm = PRINCIPLE_RE.match(line)
        am = ATTRIBUTE_RE.match(line)
        if pm:
            started = True
            no, code = int(pm.group("no")), pm.group("code")
            if no != len(principles) + 1:
                problems.append(f"{lineno}행: 원칙 번호가 순서와 다름({no})")
            if code not in PRINCIPLE_CODES:
                problems.append(f"{lineno}행: 원칙 코드 허용값 밖 '{code}'")
            principles.append(
                {"principleCode": code, "principleNo": no, "statementKo": pm.group("statement"),
                 "labelEn": pm.group("label_en"), "attributeCodes": []}
            )
        elif am and started:
            current = principles[-1]
            expected_n = len(current["attributeCodes"]) + 1
            if am.group("principle") != current["principleCode"] or int(am.group("n")) != expected_n:
                problems.append(f"{lineno}행: 속성 코드 '{am.group('code')}' 가 원칙 {current['principleCode']}의 {expected_n}번이 아님")
            current["attributeCodes"].append(am.group("code"))
            attributes.append(
                {"attributeCode": am.group("code"), "principleCode": current["principleCode"],
                 "labelKo": am.group("label"), "statementKo": am.group("statement")}
            )
        elif started:
            problems.append(f"{lineno}행: 원칙·속성 형식이 아님: {line[:40]}")
    if len(principles) != 10:
        problems.append(f"원칙이 10개가 아님({len(principles)}개)")
    if len(attributes) != 40:
        problems.append(f"속성이 40개가 아님({len(attributes)}개)")
    if problems:
        raise PrinciplesError(problems)
    return principles, attributes


def load_game_tiers(path: Path) -> dict[str, str]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    tiers = data.get("tiers") or {}
    if not isinstance(tiers, dict):
        raise PrinciplesError(["game-tiers.yaml 의 tiers 는 {속성 코드: 등급} 이어야 함"])
    return {str(k): v for k, v in tiers.items()}


def apply_tiers(attributes: list[dict], tiers: dict[str, str]) -> None:
    problems = []
    codes = {a["attributeCode"] for a in attributes}
    for a in attributes:
        tier = tiers.get(a["attributeCode"])
        if tier is None:
            problems.append(f"{a['attributeCode']}: 등급 없음")
        elif tier not in GAME_TIERS:
            problems.append(f"{a['attributeCode']}: 등급 허용값 밖 '{tier}'")
        else:
            a["gameTier"] = tier
    for extra in sorted(set(tiers) - codes):
        problems.append(f"{extra}: 원문에 없는 속성 코드에 등급이 있음")
    if problems:
        raise PrinciplesError(problems)


def build_principles(ref_path: Path, tiers_path: Path, content_version: str = CONTENT_VERSION) -> dict:
    principles, attributes = parse_reference(ref_path.read_text(encoding="utf-8"))
    apply_tiers(attributes, load_game_tiers(tiers_path))
    return {
        "schemaVersion": SCHEMA_VERSION,
        "contentVersion": content_version,
        "source": SOURCE_CITATION,
        "principles": principles,
        "attributes": attributes,
    }
