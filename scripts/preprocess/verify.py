"""CP-07 근거 검증기(작업 12, docs/3-architecture.md 5.3절, PRD CP-07·AI-02·NFR-08, 도메인 BR-01~BR-03·BR-06·BR-10~BR-14·BR-37~BR-39).

시나리오 소스(content/scenarios/<scenarioId>.yaml) + 쪽별 텍스트 캐시 + 사건 레코드 → 규칙별 검증 리포트.
  규칙 1 인용 존재 · 2 숫자·날짜 일치 · 3 호기·고유명사 · 4 코드·ID 유효성 · 5 사건 자격 · 6 표현 규칙 · 7 리포트
하나라도 실패하면 릴리스할 수 없다. 리포트는 결정적이다(실행 시각 없음).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from scripts.preprocess import schemas
from scripts.preprocess.textnorm import allowed_numbers, compact, number_tokens, quote_in_page

QUOTE_MIN, QUOTE_MAX = 8, 200
PRINCIPLE_CODES = ("PA", "QA", "CO", "LA", "DM", "WE", "CL", "PI", "RC", "WP")

RULES = {
    "R0": "형식(시나리오 소스 스키마)",
    "R1": "인용 존재",
    "R2": "숫자·날짜 일치",
    "R3": "호기·고유명사",
    "R4": "코드·ID 유효성",
    "R5": "사건 자격",
    "R6": "표현 규칙",
}

# docs/4-style-guide.md 10.4절 — 이 목록과 함께 관리한다
FORBIDDEN_WORDS = ("끔찍한", "충격적인", "참사", "대재앙", "아찔한", "공포의", "죽음의", "정답", "오답", "틀렸습니다", "실패자")
FORBIDDEN_PATTERNS = (re.compile(r"책임자는"),)
# 게임 데이터에는 사망사고 사건이 없다(BR-12) — 어떤 문장에도 쓰지 않는다
FATALITY_WORDS = ("사망", "숨졌", "숨진", "시신", "사체", "유족")
# 부상 묘사는 원문 수준을 넘지 않는다 — 그 문장의 인용에 같은 말이 있을 때만 허용
INJURY_WORDS = ("절단", "골절", "출혈", "화상", "피투성이", "중상", "부상")
SURNAMES = "김이박최정강조윤장임한오서신권황안송류전홍고문양손배백허유남심노하곽성차주우구민진나엄채원천방공현함변염여추도소석선설마길연위표명기반왕금옥육인맹제모탁국어은편용예경봉사부"
# 성씨 + 이름 2자 + 직함(뒤에 조사가 붙어도 잡는다). 휴리스틱이므로 교차검증자가 함께 본다
PERSON_RE = re.compile(
    rf"(?<![가-힣])(?P<name>[{SURNAMES}][가-힣]{{2}})\s?(?:씨|님|과장|차장|부장|대리|주임|팀장|소장|실장|처장|본부장)"
)
MASKED_NAME_RE = re.compile(r"[가-힣A-Z]?[○◯〇●]{2,3}")
ATTR_LABEL_RE = re.compile(r"(?P<code>(?:PA|QA|CO|LA|DM|WE|CL|PI|RC|WP)[1-9])\s*[\[(「]\s*(?P<label>[^\])」]+?)\s*[\])」]")
UNIT_MENTION_RE = re.compile(r"(?<![가-힣])(?P<prefix>[가-힣]+?)\s*(?:원전\s*)?(?P<nums>\d+(?:\s*[,·및]\s*\d+)*)\s*호기")


def content_hash(path: Path) -> str:
    """검수 대상 YAML 파일 바이트의 sha256(docs/3-architecture.md 4.3절 contentHash)."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


@dataclass
class VerifyContext:
    incidents: dict[str, dict]  # 제외 반영 전 전체 사건
    excluded_ids: set[str]
    plants_doc: dict
    principles_doc: dict
    cache_dir: Path
    text_usable_ids: set[str] | None  # 추출 리포트가 없으면 None
    glossary_ids: set[str] | None = None  # content/glossary.yaml 의 용어 ID(파일이 없으면 빈 집합으로 본다)


@dataclass
class Failure:
    rule: str
    location: str
    message: str
    text: str | None = None


@dataclass
class TextItem:
    location: str
    text: str
    quotes: list[dict] = field(default_factory=list)  # 이 문장의 근거
    is_fact: bool = False


# ---- YAML 위치(줄 번호) ----


def line_index(text: str) -> dict[str, int]:
    """'timeline[0].textKo' 같은 경로 → YAML 줄 번호(1부터)."""
    out: dict[str, int] = {}
    try:
        root = yaml.compose(text)
    except yaml.YAMLError:
        return out

    def walk(node, path: str) -> None:
        out[path] = node.start_mark.line + 1
        if isinstance(node, yaml.MappingNode):
            for k, v in node.value:
                walk(v, f"{path}.{k.value}" if path else str(k.value))
        elif isinstance(node, yaml.SequenceNode):
            for i, v in enumerate(node.value):
                walk(v, f"{path}[{i}]")

    if root is not None:
        walk(root, "")
    return out


# ---- 문장 모으기 ----


def collect_texts(sc: dict) -> list[TextItem]:
    items: list[TextItem] = [TextItem("titleKo", sc["titleKo"])]
    for k, f in enumerate(sc.get("facts", [])):
        items.append(TextItem(f"facts[{k}].textKo", f["textKo"], [f["evidence"]], True))
    for i, card in enumerate(sc["timeline"]):
        items.append(TextItem(f"timeline[{i}].textKo", card["textKo"], [card["evidence"]], True))
    for d, dp in enumerate(sc["decisionPoints"]):
        items.append(TextItem(f"decisionPoints[{d}].promptKo", dp["promptKo"]))
        for k, f in enumerate(dp["contextFacts"]):
            items.append(TextItem(f"decisionPoints[{d}].contextFacts[{k}].textKo", f["textKo"], [f["evidence"]], True))
        for c, ch in enumerate(dp["choices"]):
            real = ch.get("isFictional") is False and "evidence" in ch
            items.append(TextItem(f"decisionPoints[{d}].choices[{c}].textKo", ch["textKo"], [ch["evidence"]] if real else [], real))
            items.append(TextItem(f"decisionPoints[{d}].choices[{c}].feedbackKo", ch["feedbackKo"]))
    bp = sc["breakpoint"]
    items.append(TextItem("breakpoint.explanationKo", bp["explanationKo"], list(bp["evidence"]), True))
    for k, f in enumerate(sc["reveal"]["summaryKo"]):
        items.append(TextItem(f"reveal.summaryKo[{k}].textKo", f["textKo"], [f["evidence"]], True))
    for k, link in enumerate(sc["links"]):
        items.append(TextItem(f"links[{k}].rationaleKo", link["rationaleKo"], [link["evidence"]], True))
    for k, les in enumerate(sc["lessons"]):
        items.append(TextItem(f"lessons[{k}].titleKo", les["titleKo"]))
        items.append(TextItem(f"lessons[{k}].textKo", les["textKo"], list(les["evidenceRefs"]), True))
    return items


def collect_evidence(sc: dict) -> list[tuple[str, dict]]:
    out = []
    for k, f in enumerate(sc.get("facts", [])):
        out.append((f"facts[{k}].evidence", f["evidence"]))
    for i, card in enumerate(sc["timeline"]):
        out.append((f"timeline[{i}].evidence", card["evidence"]))
    for d, dp in enumerate(sc["decisionPoints"]):
        for k, f in enumerate(dp["contextFacts"]):
            out.append((f"decisionPoints[{d}].contextFacts[{k}].evidence", f["evidence"]))
        for c, ch in enumerate(dp["choices"]):
            if "evidence" in ch:
                out.append((f"decisionPoints[{d}].choices[{c}].evidence", ch["evidence"]))
    for k, ev in enumerate(sc["breakpoint"]["evidence"]):
        out.append((f"breakpoint.evidence[{k}]", ev))
    for k, f in enumerate(sc["reveal"]["summaryKo"]):
        out.append((f"reveal.summaryKo[{k}].evidence", f["evidence"]))
    for k, link in enumerate(sc["links"]):
        out.append((f"links[{k}].evidence", link["evidence"]))
    for k, les in enumerate(sc["lessons"]):
        for j, ev in enumerate(les["evidenceRefs"]):
            out.append((f"lessons[{k}].evidenceRefs[{j}]", ev))
    return out


# ---- 원문 ----


def source_pages(ctx: VerifyContext, sc: dict) -> tuple[dict | None, dict[int, str]]:
    from scripts.preprocess.extract import load_pages

    cache = load_pages(ctx.cache_dir, sc["incidentId"])
    if cache is None:
        return None, {}
    doc = next((d for d in cache["documents"] if d["path"] == sc["sourceDocument"]), None)
    if doc is None:
        return None, {}
    return doc, {p["page"]: p["text"] for p in doc["pages"]}


def csv_numbers(incident: dict) -> set[str]:
    ref = incident["sourceRef"]
    texts = [ref["eventDate"], incident["eventDateTime"][11:16], ref["facilityLabel"], ref["title"]]
    for key in ("reactorPowerPct", "generatorOutputMWe"):
        if incident.get(key) is not None:
            texts.append(str(incident[key]))
    return allowed_numbers(*texts)


# ---- 호기 이름 ----


@dataclass
class NameIndex:
    site_names: dict[str, str]  # 한글 발전소명·별칭 → siteId
    unit_names: dict[str, str]  # 공백 없는 호기명·별칭 → unitId
    unit_ids: set[str]

    @classmethod
    def from_plants(cls, plants_doc: dict) -> "NameIndex":
        sites, units = {}, {}
        for s in plants_doc["sites"]:
            sites[s["nameKo"]] = s["siteId"]
            for a in s["aliases"]:
                sites[a["aliasKo"]] = s["siteId"]
        for u in plants_doc["units"]:
            units[compact(u["nameKo"])] = u["unitId"]
            for a in u["aliases"]:
                units[compact(a["aliasKo"])] = u["unitId"]
        return cls(sites, units, {u["unitId"] for u in plants_doc["units"]})

    def mentions(self, text: str) -> list[tuple[str, str | None]]:
        """[(표기, unitId 또는 None=알 수 없는 이름)]."""
        found = []
        for m in UNIT_MENTION_RE.finditer(text):
            prefix = m.group("prefix")
            # '같은 2호기'처럼 앞말이 발전소명으로 끝나지 않으면 가장 긴 발전소명 꼬리를 찾는다
            site = next((prefix[i:] for i in range(len(prefix)) if prefix[i:] in self.site_names), None)
            for num in re.findall(r"\d+", m.group("nums")):
                label = f"{site or prefix}{num}호기"
                if site is None:
                    found.append((label, None))
                    continue
                uid = self.unit_names.get(label)
                if uid is None:
                    candidate = f"{self.site_names[site]}-{num}"
                    uid = candidate if candidate in self.unit_ids else None
                found.append((label, uid))
        return found


# ---- 검증 ----


def verify_scenario(path: Path, ctx: VerifyContext) -> dict:
    """한 시나리오를 검증해 리포트(dict)를 돌려준다."""
    raw = path.read_text(encoding="utf-8")
    lines = line_index(raw)
    failures: list[Failure] = []
    base = {"file": path.name, "contentHash": content_hash(path)}
    try:
        sc = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        return _report(base | {"scenarioId": path.stem}, [Failure("R0", "", f"YAML 을 읽지 못함: {exc}")], lines, schema_failed=True)
    problems = schemas.errors("scenario-source", sc)
    if problems:
        sid = sc.get("scenarioId", path.stem) if isinstance(sc, dict) else path.stem
        return _report(base | {"scenarioId": sid}, [Failure("R0", "", p) for p in problems], lines, schema_failed=True)

    base |= {"scenarioId": sc["scenarioId"], "incidentId": sc["incidentId"], "sourceDocument": sc["sourceDocument"]}
    incident = ctx.incidents.get(sc["incidentId"])
    doc, pages = source_pages(ctx, sc)
    texts = collect_texts(sc)

    # 규칙 1 — 인용 존재
    if doc is None:
        failures.append(Failure("R1", "sourceDocument", "쪽별 텍스트에서 이 원문 파일을 찾지 못함(extract 결과·파일 경로 확인)", sc["sourceDocument"]))
    for loc, ev in collect_evidence(sc):
        q = ev["quote"].strip()
        if not QUOTE_MIN <= len(q) <= QUOTE_MAX:
            failures.append(Failure("R1", f"{loc}.quote", f"인용 길이 {len(q)}자(허용 {QUOTE_MIN}~{QUOTE_MAX}자)", q))
        if doc is None:
            continue
        if ev["page"] not in pages:
            failures.append(Failure("R1", f"{loc}.page", f"원문에 {ev['page']}쪽이 없음(전체 {len(pages)}쪽)"))
        elif not quote_in_page(q, pages[ev["page"]]):
            failures.append(Failure("R1", f"{loc}.quote", f"{ev['page']}쪽 텍스트에 인용이 없음", q))

    # 규칙 2 — 숫자·날짜 일치
    csv_nums = csv_numbers(incident) if incident else set()
    all_quotes = [ev["quote"] for _, ev in collect_evidence(sc)]
    for item in texts:
        allowed = csv_nums | allowed_numbers(*[q["quote"] for q in item.quotes] if item.is_fact else all_quotes)
        missing = [n for n in number_tokens(item.text) if n not in allowed]
        if missing:
            where = "이 문장의 인용이나 정본 CSV 행" if item.is_fact else "시나리오 인용이나 정본 CSV 행"
            failures.append(Failure("R2", item.location, f"숫자 {', '.join(missing)} 이(가) {where}에 없음", item.text))

    # 규칙 3 — 호기·고유명사
    names = NameIndex.from_plants(ctx.plants_doc)
    allowed_units: set[str] = set()
    if incident:
        allowed_units = set(incident["unitIds"])
        for label in (incident["sourceRef"]["title"], incident["facilityLabel"]):
            allowed_units |= {u for _, u in names.mentions(label) if u}
    for item in texts:
        extra = set()
        if incident and incident["isMultiUnit"]:
            for q in item.quotes:
                extra |= {u for _, u in names.mentions(q["quote"]) if u}
        for label, uid in names.mentions(item.text):
            if uid is None:
                failures.append(Failure("R3", item.location, f"알 수 없는 호기명 '{label}'(plants.json 이름·별칭이 아님)", item.text))
            elif uid not in allowed_units | extra:
                failures.append(Failure("R3", item.location, f"'{label}'({uid})은(는) 이 사건의 호기가 아님", item.text))

    # 규칙 4 — 코드·ID 유효성
    failures += _check_codes(sc, ctx)

    # 규칙 5 — 사건 자격
    failures += _check_eligibility(sc, ctx, incident, doc)

    # 규칙 6 — 표현 규칙
    failures += _check_expressions(sc, texts, set(names.site_names))

    return _report(base, failures, lines)


def _check_codes(sc: dict, ctx: VerifyContext) -> list[Failure]:
    out: list[Failure] = []
    sid = sc["scenarioId"]
    expected_sid = "SCN-" + sc["incidentId"][len("INC-"):]
    if sid != expected_sid:
        out.append(Failure("R4", "scenarioId", f"scenarioId 는 '{expected_sid}' 이어야 함(BR-05, 4.1절)", sid))
    card_ids = []
    for i, card in enumerate(sc["timeline"], 1):
        card_ids.append(card["cardId"])
        if card["cardId"] != f"{sid}-T{i}":
            out.append(Failure("R4", f"timeline[{i - 1}].cardId", f"카드 ID 는 '{sid}-T{i}' 이어야 함", card["cardId"]))
    for d, dp in enumerate(sc["decisionPoints"], 1):
        dpid = f"{sid}-DP{d}"
        if dp["decisionPointId"] != dpid:
            out.append(Failure("R4", f"decisionPoints[{d - 1}].decisionPointId", f"판단 지점 ID 는 '{dpid}' 이어야 함", dp["decisionPointId"]))
        for c, ch in enumerate(dp["choices"], 1):
            if ch["choiceId"] != f"{dpid}-C{c}":
                out.append(Failure("R4", f"decisionPoints[{d - 1}].choices[{c - 1}].choiceId", f"선택지 ID 는 '{dpid}-C{c}' 이어야 함", ch["choiceId"]))
    for k, les in enumerate(sc["lessons"], 1):
        lid = f"LSN-{sid[len('SCN-'):]}-{k}"
        if les["lessonId"] != lid:
            out.append(Failure("R4", f"lessons[{k - 1}].lessonId", f"교훈 ID 는 '{lid}' 이어야 함", les["lessonId"]))
    fact_ids = []
    for k, fact in enumerate(sc.get("facts", []), 1):
        fact_ids.append(fact["factId"])
        if fact["factId"] != f"{sid}-F{k}":
            out.append(Failure("R4", f"facts[{k - 1}].factId", f"사실 ID 는 '{sid}-F{k}' 이어야 함", fact["factId"]))
    for k, cid in enumerate(sc["breakpoint"]["validCardIds"]):
        if cid not in card_ids:
            out.append(Failure("R4", f"breakpoint.validCardIds[{k}]", "타임라인에 없는 카드 ID", cid))

    attrs = {a["attributeCode"]: a for a in ctx.principles_doc["attributes"]}
    principles = {p["principleCode"] for p in ctx.principles_doc["principles"]}

    def check_attr(loc: str, code: str, principle_set: set[str] | None = None) -> None:
        if code not in attrs:
            out.append(Failure("R4", loc, f"principles.json 에 없는 속성 코드 '{code}'", code))
        elif principle_set is not None and attrs[code]["principleCode"] not in principle_set:
            out.append(Failure("R4", loc, f"속성 '{code}' 의 원칙({attrs[code]['principleCode']})이 함께 적은 원칙에 없음", code))

    def check_principles(loc: str, codes: list[str]) -> None:
        for k, code in enumerate(codes):
            if code not in principles:
                out.append(Failure("R4", f"{loc}[{k}]", f"principles.json 에 없는 원칙 코드 '{code}'", code))

    for d, dp in enumerate(sc["decisionPoints"]):
        for c, ch in enumerate(dp["choices"]):
            for e, eff in enumerate(ch["attributeEffects"]):
                loc = f"decisionPoints[{d}].choices[{c}].attributeEffects[{e}]"
                check_attr(loc, eff["attributeCode"])
                if attrs.get(eff["attributeCode"], {}).get("gameTier") == "ORGANIZATIONAL":
                    out.append(Failure("R4", loc, f"조직·배경(ORGANIZATIONAL) 속성 '{eff['attributeCode']}' 은 점수에 쓸 수 없음(BR-39)", eff["attributeCode"]))
    bp = sc["breakpoint"]
    check_principles("breakpoint.validPrincipleCodes", bp["validPrincipleCodes"])
    for k, code in enumerate(bp["validAttributeCodes"]):
        check_attr(f"breakpoint.validAttributeCodes[{k}]", code, set(bp["validPrincipleCodes"]))
    for k, link in enumerate(sc["links"]):
        check_principles(f"links[{k}].principleCode", [link["principleCode"]])
        check_attr(f"links[{k}].attributeCode", link["attributeCode"], {link["principleCode"]})
    for k, les in enumerate(sc["lessons"]):
        check_principles(f"lessons[{k}].principleCodes", les["principleCodes"])
        for j, code in enumerate(les["attributeCodes"]):
            check_attr(f"lessons[{k}].attributeCodes[{j}]", code, set(les["principleCodes"]))
    # 화면 문구에 속성명을 쓰면 원문과 같아야 한다(BR-38): 'QA2(불확실성 확인)' 형식
    for item in collect_texts(sc):
        for m in ATTR_LABEL_RE.finditer(item.text):
            a = attrs.get(m.group("code"))
            if a and m.group("label") != a["labelKo"]:
                out.append(Failure("R4", item.location, f"속성명 '{m.group('label')}' 이(가) 원문 '{a['labelKo']}' 과(와) 다름(BR-38)", item.text))
    # 전조 블록(타일 매칭 퍼즐): 사실 참조, 요구 코드(원칙 또는 속성)
    for k, block in enumerate(sc.get("precursorBlocks", []), 1):
        loc = f"precursorBlocks[{k - 1}]"
        if block["blockId"] != f"{sid}-B{k}":
            out.append(Failure("R4", f"{loc}.blockId", f"전조 블록 ID 는 '{sid}-B{k}' 이어야 함", block["blockId"]))
        if block["factId"] not in fact_ids:
            out.append(Failure("R4", f"{loc}.factId", "facts 에 없는 사실 ID — 전조 블록은 근거가 있는 사실만 참조한다", block["factId"]))
        code = block["requiredCode"]
        if len(code) == 2:
            check_principles(f"{loc}.requiredCode", [code])
        else:
            check_attr(f"{loc}.requiredCode", code)
            if attrs.get(code, {}).get("gameTier") == "ORGANIZATIONAL":
                out.append(Failure("R4", f"{loc}.requiredCode", f"조직·배경(ORGANIZATIONAL) 속성 '{code}' 은 점수에 쓸 수 없음(BR-39)", code))
    glossary_refs = [(f"timeline[{i}].glossaryIds", card["glossaryIds"]) for i, card in enumerate(sc["timeline"])]
    glossary_refs += [(f"facts[{i}].glossaryIds", f.get("glossaryIds", [])) for i, f in enumerate(sc.get("facts", []))]
    known = ctx.glossary_ids or set()
    for loc, ids in glossary_refs:
        for g in ids:
            if g not in known:
                out.append(Failure("R4", loc, f"content/glossary.yaml 에 없는 용어 '{g}'", g))
    return out


def _check_eligibility(sc: dict, ctx: VerifyContext, incident: dict | None, doc: dict | None) -> list[Failure]:
    out: list[Failure] = []
    iid = sc["incidentId"]
    if incident is None:
        return [Failure("R5", "incidentId", "정본 CSV 사건에 없는 incidentId(BR-35)", iid)]
    if iid in ctx.excluded_ids:
        out.append(Failure("R5", "incidentId", "제외 사건(content/exclusions.yaml)은 시나리오로 만들 수 없음(BR-12)", iid))
    if not incident["hasSourceDocument"] or incident["sourceDocumentFormat"] != "pdf":
        out.append(Failure("R5", "incidentId", f"원문 PDF 가 없는 사건(형식 {incident['sourceDocumentFormat']}, BR-37)", iid))
    if incident["status"] != "CONFIRMED":
        out.append(Failure("R5", "incidentId", "조사중·평가예정 사건은 시나리오로 만들 수 없음(BR-06)", iid))
    if ctx.text_usable_ids is None:
        out.append(Failure("R5", "sourceDocument", "추출 품질 리포트가 없음(extract 먼저, PQ-04)"))
    elif doc is not None and doc["quality"] != "OK":
        out.append(Failure("R5", "sourceDocument", f"원문 텍스트 품질 {doc['quality']} — 스캔본·깨진 문서는 시나리오 대상 아님(PQ-04)", sc["sourceDocument"]))
    return out


def _check_expressions(sc: dict, texts: list[TextItem], site_names: set[str]) -> list[Failure]:
    out: list[Failure] = []
    for item in texts:
        t = item.text
        for w in FORBIDDEN_WORDS:
            if w in t:
                out.append(Failure("R6", item.location, f"금지 표현 '{w}'(스타일 가이드 10.4절)", t))
        for p in FORBIDDEN_PATTERNS:
            if p.search(t):
                out.append(Failure("R6", item.location, f"금지 표현 '{p.pattern}'(비난, BR-11)", t))
        for w in FATALITY_WORDS:
            if w in t:
                out.append(Failure("R6", item.location, f"사망 묘사 '{w}' — 게임 데이터에 쓰지 않음(BR-12)", t))
        quotes = compact(" ".join(q["quote"] for q in item.quotes))
        for w in INJURY_WORDS:
            if w in t and w not in quotes:
                out.append(Failure("R6", item.location, f"부상 묘사 '{w}' 이(가) 이 문장의 인용에 없음(원문 수준을 넘지 않음)", t))
        for m in PERSON_RE.finditer(t):
            if m.group("name") not in site_names:
                out.append(Failure("R6", item.location, f"개인 실명으로 보이는 표기 '{m.group(0)}'(BR-11)", t))
        for m in MASKED_NAME_RE.finditer(t):
            out.append(Failure("R6", item.location, f"개인을 가리키는 표기 '{m.group(0)}'(BR-11)", t))
    for d, dp in enumerate(sc["decisionPoints"]):
        for c, ch in enumerate(dp["choices"]):
            loc = f"decisionPoints[{d}].choices[{c}]"
            if "isFictional" not in ch:
                out.append(Failure("R6", loc, "isFictional 이 없음 — 가상 선택지는 isFictional: true, 실제 기록은 false + evidence(BR-13)", ch["textKo"]))
            elif ch["isFictional"] is False and "evidence" not in ch:
                out.append(Failure("R6", loc, "실제 기록 선택지(isFictional: false)에 evidence 가 없음(BR-13, AI-02)", ch["textKo"]))
    return out


def _report(base: dict, failures: list[Failure], lines: dict[str, int], schema_failed: bool = False) -> dict:
    rules = []
    for rid, title in RULES.items():
        fs = [f for f in failures if f.rule == rid]
        entry = {"rule": rid, "title": title, "status": "PASS" if not fs else "FAIL", "failures": []}
        if schema_failed and rid != "R0":
            entry["status"] = "SKIPPED"
        for f in fs:
            item = {"location": f.location, "message": f.message}
            line = (lines.get(f.location) or lines.get(f.location.rsplit(".", 1)[0])) if f.location else None
            if line:
                item["line"] = line
            if f.text is not None:
                item["text"] = f.text
            entry["failures"].append(item)
        rules.append(entry)
    return {
        **base,
        "passed": not failures,
        "failureCount": len(failures),
        "rules": rules,
    }


def report_path(paths, scenario_id: str) -> Path:
    return paths.cache_reports / f"{scenario_id}.verify.json"


def summarize(report: dict) -> list[str]:
    result = "통과" if report["passed"] else "실패 %d건" % report["failureCount"]
    out = [f"{report['scenarioId']}: {result}"]
    for r in report["rules"]:
        for f in r["failures"]:
            line = f" (줄 {f['line']})" if "line" in f else ""
            out.append(f"  [{r['rule']} {r['title']}] {f['location']}{line}: {f['message']}")
    return out


# ---- 실행(CLI verify, 릴리스 빌드 공용) ----


class VerifyInputError(RuntimeError):
    """검증에 필요한 입력(시나리오 파일 등)이 없을 때."""


def load_glossary_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {t["id"] for t in data.get("terms", []) if isinstance(t, dict) and "id" in t}


def make_context(paths, base, excluded_ids: set[str]) -> VerifyContext:
    """사건·호기·원칙(CP-01~03) + 제외(CP-04) + 추출 리포트(CP-05) + 용어 목록으로 검증 맥락을 만든다."""
    import json

    from scripts.preprocess.extract import text_usable_ids

    usable = None
    if paths.extract_report.exists():
        usable = text_usable_ids(json.loads(paths.extract_report.read_text(encoding="utf-8")))
    return VerifyContext(
        incidents=base.incident_by_id(),
        excluded_ids=set(excluded_ids),
        plants_doc=base.plants_doc,
        principles_doc=base.principles_doc,
        cache_dir=paths.cache_dir,
        text_usable_ids=usable,
        glossary_ids=load_glossary_ids(paths.glossary_yaml),
    )


def scenario_files(paths) -> dict[str, Path]:
    """content/scenarios/<scenarioId>.yaml 목록(파일 이름 = scenarioId)."""
    if not paths.scenarios_dir.exists():
        return {}
    return {f.stem: f for f in sorted(paths.scenarios_dir.glob("*.yaml"))}


def select_scenarios(paths, wanted: list[str]) -> dict[str, Path]:
    files = scenario_files(paths)
    if not wanted:
        return files
    missing = [w for w in wanted if w not in files]
    if missing:
        raise VerifyInputError(
            "시나리오 파일이 없습니다: " + ", ".join(f"content/scenarios/{m}.yaml" for m in missing)
        )
    return {w: files[w] for w in wanted}


def run_verify(paths, ctx: VerifyContext, files: dict[str, Path]) -> list[dict]:
    """시나리오마다 검증하고 리포트를 .cache/reports/<scenarioId>.verify.json 에 쓴다."""
    from scripts.preprocess.jsonio import write_json

    reports = []
    for sid, f in files.items():
        rep = verify_scenario(f, ctx)
        if rep["scenarioId"] != sid:
            rep["rules"][0]["status"] = "FAIL"
            rep["rules"][0]["failures"].append(
                {"location": "scenarioId", "message": f"파일 이름({sid}.yaml)과 scenarioId 가 다름", "text": rep["scenarioId"]}
            )
            rep["passed"] = False
            rep["failureCount"] += 1
        write_json(report_path(paths, sid), rep)
        reports.append(rep)
    return reports
