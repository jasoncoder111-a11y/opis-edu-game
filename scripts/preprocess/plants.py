"""CP-02 호기 레지스트리(작업 8, 도메인 ENT-01·ENT-02·FM-20~FM-27·BR-07~BR-09·OQ-07·부록 A).

입력
- data-src/opis/plants_opis_2026-12-16.csv: 도메인 부록 A 표를 글자 그대로 옮긴 파일(값을 바꾸지 않는다)
- content/aliases.yaml: 옛 명칭 → 현재 발전소·호기 별칭표. 항목마다 근거 필수(BR-08)
출력
- plants.json(발전소·호기), 사건 "시설" 값 → unitId 매칭 함수(normalize.py 에 주입)

사건 당시 상태(VO-03, 사건 레코드)와 현재 운영 상태(VO-02, 호기 레코드)는 다른 필드·어휘로 둔다(BR-09).
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import yaml

from scripts.preprocess.opiscsv import MasterRow
from scripts.preprocess.paths import CONTENT_VERSION, OPIS_LIST_URL, OPIS_OPERATION_URL, SCHEMA_VERSION

PLANTS_HEADER = ["영문(OPIS)", "한글(제안)", "노형", "총용량", "순용량", "공급자", "착공일", "상업운전일", "정지일", "운영 상태"]
REACTOR_TYPES = ("PWR", "PHWR")  # VO-01
OPERATING_STATUSES = ("건설", "시운전", "운영", "정지", "보류")  # VO-02
APPENDIX_A_HEADING = "## 부록 A."
FACILITY_RE = re.compile(r"^(?P<base>\S.*?호기)(?: 외 (?P<n>\d+)개 호기)?$")
NAME_KO_RE = re.compile(r"^(?P<site>\S+?)(?P<no>\d+)호기$")
NAME_EN_RE = re.compile(r"^(?P<site>[A-Za-z]+(?:-[A-Za-z]+)*)-(?P<no>\d+)$")
VERIFIED_RE = re.compile(r"plants_opis_(\d{4}-\d{2}-\d{2})\.csv$")
EVIDENCE_KINDS = ("OPIS_LIST_ROW", "REPORT_PAGE", "PUBLIC_URL")


class PlantsError(ValueError):
    """호기 표·별칭표가 규칙에 맞지 않을 때. problems 에 항목별 문제를 담는다."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("호기 레지스트리 오류(%d건):\n  %s" % (len(problems), "\n  ".join(problems)))


# ---- 부록 A ↔ CSV ----


def parse_appendix_a(domain_md: Path) -> tuple[list[str], list[list[str]]]:
    """도메인 문서 부록 A 표의 머리줄과 행(셀 문자열 그대로, 앞뒤 공백만 제거)."""
    lines = domain_md.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(APPENDIX_A_HEADING))
    table: list[list[str]] = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("|"):
            table.append([c.strip() for c in line.strip()[1:-1].split("|")])
        elif table:
            break
    header, rows = table[0], [r for r in table[2:]]
    return header, rows


def read_plants_csv(path: Path) -> tuple[list[str], list[list[str]]]:
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        return header, [r for r in reader if r]


def write_plants_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def verified_at_from_filename(path: Path) -> str:
    m = VERIFIED_RE.search(path.name)
    if not m:
        raise PlantsError([f"파일 이름에서 확인 날짜를 읽지 못함: {path.name}"])
    return m.group(1)


# ---- 호기·발전소 ----


def _int_or_none(raw: str, where: str, problems: list[str]) -> int | None:
    if raw == "":
        return None
    if not raw.isdigit():
        problems.append(f"{where}: 정수가 아님 '{raw}'")
        return None
    return int(raw)


def _date_or_none(raw: str, where: str, problems: list[str], *, dash_is_none: bool) -> str | None:
    if raw == "" or (dash_is_none and raw == "-"):
        return None
    try:
        date.fromisoformat(raw)
    except ValueError:
        problems.append(f"{where}: 날짜 형식 아님 '{raw}'")
        return None
    return raw


def build_units(header: list[str], rows: list[list[str]], verified_at: str) -> tuple[list[dict], list[dict]]:
    """CSV 행 → (sites, units). 값은 옮기기만 한다(빈 칸·'-' 는 null)."""
    problems: list[str] = []
    if header != PLANTS_HEADER:
        raise PlantsError([f"호기 CSV 머리줄이 예상과 다름: {header!r}"])
    sites: dict[str, dict] = {}
    units: list[dict] = []
    for cells in rows:
        if len(cells) != len(PLANTS_HEADER):
            problems.append(f"열 수가 다름: {cells!r}")
            continue
        name_en, name_ko, rtype, gross, net, supplier, start, cod, shutdown, status = cells
        where = name_en
        en = NAME_EN_RE.match(name_en)
        ko = NAME_KO_RE.match(name_ko)
        if not en or not ko or en.group("no") != ko.group("no"):
            problems.append(f"{where}: 영문·한글 이름 형식이 맞지 않음 ('{name_en}', '{name_ko}')")
            continue
        if rtype not in REACTOR_TYPES:
            problems.append(f"{where}: 노형 허용값 밖 '{rtype}'")
        if status not in OPERATING_STATUSES:
            problems.append(f"{where}: 운영 상태 허용값 밖 '{status}'")
        site_id = en.group("site").lower()
        site = sites.setdefault(site_id, {"siteId": site_id, "nameKo": ko.group("site"), "nameEn": en.group("site"), "aliases": []})
        if site["nameKo"] != ko.group("site"):
            problems.append(f"{where}: 같은 발전소의 한글 이름이 다름 ('{site['nameKo']}', '{ko.group('site')}')")
        construction = _date_or_none(start, where, problems, dash_is_none=False)
        if construction is None and start == "":
            problems.append(f"{where}: 착공일 없음")
        units.append(
            {
                "unitId": name_en.lower(),
                "siteId": site_id,
                "unitNo": int(en.group("no")),
                "nameKo": name_ko,
                "nameEn": name_en,
                "reactorType": rtype,
                "grossMWe": _int_or_none(gross, where, problems),
                "netMWe": _int_or_none(net, where, problems),
                "supplier": supplier or None,
                "constructionStart": construction,
                "commercialOperation": _date_or_none(cod, where, problems, dash_is_none=True),
                "shutdownDate": _date_or_none(shutdown, where, problems, dash_is_none=True),
                "operatingStatus": status,
                "verifiedAt": verified_at,
                "aliases": [],
            }
        )
    ids = [u["unitId"] for u in units]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        problems.append(f"unitId 중복: {dup}")
    if problems:
        raise PlantsError(problems)
    return list(sites.values()), units


# ---- 별칭(BR-08) ----


def _compact(text: str) -> str:
    return re.sub(r"\s+", "", text)


def load_aliases(path: Path) -> list[dict]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    aliases = data.get("aliases") or []
    if not isinstance(aliases, list):
        raise PlantsError(["aliases 는 목록이어야 함"])
    return aliases


def _check_evidence(alias: dict, target_unit_ids: set[str], unit_by_name: dict[str, dict], master: dict, where: str) -> list[str]:
    ev = alias.get("evidence")
    if not isinstance(ev, dict) or ev.get("kind") not in EVIDENCE_KINDS:
        return [f"{where}: 근거(evidence)가 없거나 종류가 {EVIDENCE_KINDS} 가 아님"]
    kind = ev["kind"]
    required = {
        "OPIS_LIST_ROW": ("url", "eventDate", "facilityLabel", "title"),
        "REPORT_PAGE": ("file", "page", "quote"),
        "PUBLIC_URL": ("url",),
    }[kind]
    missing = [k for k in required if ev.get(k) in (None, "")]
    if missing:
        return [f"{where}: 근거({kind})에 {missing} 없음"]
    if "url" in ev and not str(ev["url"]).startswith("https://"):
        return [f"{where}: 근거 URL 은 https:// 로 시작해야 함"]
    if kind == "REPORT_PAGE" and (not isinstance(ev["page"], int) or ev["page"] < 1):
        return [f"{where}: 근거 쪽 번호가 1 이상의 정수가 아님"]
    if kind != "OPIS_LIST_ROW":
        return []
    # 정본 CSV 행으로 근거를 다시 확인한다: 시설은 대상 호기(현재 이름), 제목에는 옛 이름이 있어야 한다
    row = master.get((ev["eventDate"], ev["facilityLabel"], ev["title"]))
    if row is None:
        return [f"{where}: 근거 행이 정본 CSV 에 없음 ({ev['eventDate']} {ev['facilityLabel']})"]
    m = FACILITY_RE.match(row.facility_label)
    unit = unit_by_name.get(m.group("base")) if m else None
    if unit is None or unit["unitId"] not in target_unit_ids:
        return [f"{where}: 근거 행의 시설 '{row.facility_label}' 이(가) 대상과 다름"]
    if _compact(alias["aliasKo"]) not in _compact(row.title):
        return [f"{where}: 근거 행 제목에 별칭 '{alias['aliasKo']}' 이(가) 없음"]
    return []


def apply_aliases(aliases: list[dict], sites: list[dict], units: list[dict], master_rows: list[MasterRow]) -> None:
    """별칭을 검증해 sites/units 의 aliases 에 넣는다. 근거가 없거나 맞지 않으면 PlantsError(BR-08)."""
    problems: list[str] = []
    site_by_id = {s["siteId"]: s for s in sites}
    unit_by_id = {u["unitId"]: u for u in units}
    unit_by_name = {u["nameKo"]: u for u in units}
    master = {(r.event_date, r.facility_label, r.title): r for r in master_rows}
    seen: set[str] = set()
    for i, alias in enumerate(aliases, start=1):
        where = f"aliases[{i}] '{alias.get('aliasKo', '?') if isinstance(alias, dict) else alias}'"
        if not isinstance(alias, dict) or not alias.get("aliasKo") or not isinstance(alias.get("target"), dict):
            problems.append(f"{where}: aliasKo·target 필수")
            continue
        key = _compact(alias["aliasKo"])
        if key in seen:
            problems.append(f"{where}: 같은 별칭이 두 번 있음")
            continue
        seen.add(key)
        if key in {_compact(u["nameKo"]) for u in units} or key in {_compact(s["nameKo"]) for s in sites}:
            problems.append(f"{where}: 현재 이름과 같은 별칭")
            continue
        ttype, tid = alias["target"].get("type"), alias["target"].get("id")
        if ttype == "unit" and tid in unit_by_id:
            holder, target_units = unit_by_id[tid], {tid}
        elif ttype == "site" and tid in site_by_id:
            holder, target_units = site_by_id[tid], {u["unitId"] for u in units if u["siteId"] == tid}
        else:
            problems.append(f"{where}: 대상 {ttype}:{tid} 이(가) 없음")
            continue
        errs = _check_evidence(alias, target_units, unit_by_name, master, where)
        if errs:
            problems.extend(errs)
            continue
        ev = {k: alias["evidence"][k] for k in ("kind", "url", "eventDate", "facilityLabel", "title", "file", "page", "quote", "note") if k in alias["evidence"]}
        holder["aliases"].append({"aliasKo": alias["aliasKo"], "evidence": ev})
    if problems:
        raise PlantsError(problems)
    for holder in [*sites, *units]:
        holder["aliases"].sort(key=lambda a: a["aliasKo"])


# ---- 시설 → 호기 매칭(BR-07) ----


def make_unit_resolver(units: list[dict]):
    """'한울1호기' → ('hanul-1', False), '한울1호기 외 3개 호기' → ('hanul-1', True).

    별칭(옛 이름)으로 적힌 시설도 맞춘다. 나머지 호기 목록은 원문 확인 전까지 만들지 않는다(BR-07).
    """
    by_name: dict[str, str] = {}
    for u in units:
        by_name[_compact(u["nameKo"])] = u["unitId"]
        for a in u["aliases"]:
            by_name[_compact(a["aliasKo"])] = u["unitId"]

    def resolve(label: str) -> tuple[str, bool]:
        m = FACILITY_RE.match(label.strip())
        if not m:
            raise LookupError(f"시설 표기 형식이 다름: '{label}'")
        unit_id = by_name.get(_compact(m.group("base")))
        if unit_id is None:
            raise LookupError(f"호기 표·별칭표에 없는 시설: '{m.group('base')}'")
        return unit_id, m.group("n") is not None

    return resolve


def plants_document(sites: list[dict], units: list[dict], verified_at: str, content_version: str = CONTENT_VERSION) -> dict[str, Any]:
    return {
        "schemaVersion": SCHEMA_VERSION,
        "contentVersion": content_version,
        "source": {"label": "KINS OPIS 원전운전현황(도메인 부록 A)", "url": OPIS_OPERATION_URL, "verifiedAt": verified_at},
        "sites": sites,
        "units": units,
    }


@dataclass
class Registry:
    sites: list[dict]
    units: list[dict]
    verified_at: str

    def resolver(self):
        return make_unit_resolver(self.units)

    def document(self, content_version: str = CONTENT_VERSION) -> dict:
        return plants_document(self.sites, self.units, self.verified_at, content_version)


def load_registry(plants_csv: Path, aliases_yaml: Path, master_rows: list[MasterRow]) -> Registry:
    header, rows = read_plants_csv(plants_csv)
    verified_at = verified_at_from_filename(plants_csv)
    sites, units = build_units(header, rows, verified_at)
    apply_aliases(load_aliases(aliases_yaml), sites, units, master_rows)
    return Registry(sites, units, verified_at)


__all__ = ["OPIS_LIST_URL", "PlantsError", "Registry", "load_registry", "make_unit_resolver", "parse_appendix_a"]
