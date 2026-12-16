"""CP-01 사건 정규화(작업 7, 도메인 ENT-03·FM-01~FM-14·VO-03~VO-07·BR-04~BR-06).

정본 CSV 행 → 사건 레코드. 값은 OPIS 표기를 그대로 옮기고, 분류값만 허용값 표로 코드화한다.
허용값 밖 값·형식이 다른 값이 하나라도 있으면 NormalizeError 로 빌드를 멈춘다(추정으로 채우지 않음).
호기 매칭(시설 → unitId, "외 N개 호기")은 CP-02(plants.py)가 주는 resolve_unit 함수로 한다.
"""

from __future__ import annotations

import re
import string
from collections import Counter
from datetime import datetime
from typing import Callable

from scripts.preprocess.opiscsv import STATUS_HWP, STATUS_NONE, STATUS_PDF, MasterRow
from scripts.preprocess.paths import CONTENT_VERSION, OPIS_LIST_URL, SCHEMA_VERSION

# VO-03 사건 당시 원전 상태(관찰값, 전체 목록 미확인 — 새 값이 나오면 빌드 실패로 알린다)
PLANT_STATES = ("가동", "시운전", "폐로")
# VO-04
SYSTEM_SIDES = ("1차", "2차", "기타", "조사중")
# VO-05 (OPIS 표기 → 코드)
CAUSE_CODES = {
    "인적 오류": "HUMAN",
    "기계 결함": "MECHANICAL",
    "전기 결함": "ELECTRICAL",
    "계측 결함": "I_AND_C",
    "외부 영향": "EXTERNAL",
    "기타": "OTHER",
    "조사중": "UNDER_INVESTIGATION",
}
# VO-06
TRIP_CODES = {"자동": "AUTO", "수동": "MANUAL", "없음": "NONE"}
# VO-07 (문자열로 보관, 데이터에 없는 INES 값은 만들지 않음)
GRADE_CODES = {"0": "0", "1": "1", "2": "2", "-": "-", "평가예정": "PENDING"}

UNDER_INVESTIGATION_PREFIX = "(조사중)"
DATETIME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})$")
POWER_RE = re.compile(r"^\s*(?P<num>\d+(?:\.\d+)?)?\s*%\s*$")
MWE_RE = re.compile(r"^\s*(?P<num>\d+(?:\.\d+)?)?\s*MWe\s*$")
SUFFIXES = list(string.ascii_lowercase[1:])  # b, c, d, … (첫 번째는 접미사 없음)

UnitResolver = Callable[[str], tuple[str, bool]]


class NormalizeError(ValueError):
    """CSV 값이 허용값·형식 밖일 때. problems 에 행별 문제를 모두 담는다."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        head = "\n  ".join(problems[:30])
        more = f"\n  … 외 {len(problems) - 30}건" if len(problems) > 30 else ""
        super().__init__(f"사건 정규화 실패({len(problems)}건):\n  {head}{more}")


def parse_number(raw: str, pattern: re.Pattern[str]) -> int | float | None:
    """'83.2 %' → 83.2, '0 MWe' → 0, ' %' → None(FM-06·FM-07). 형식이 다르면 ValueError."""
    m = pattern.match(raw)
    if not m:
        raise ValueError(raw)
    num = m.group("num")
    if num is None:
        return None
    return float(num) if "." in num else int(num)


def parse_event_datetime(raw: str) -> str:
    """'2025-09-19 12:03' → '2025-09-19T12:03+09:00'(KST, FM-02). 값은 바꾸지 않는다."""
    if not DATETIME_RE.match(raw):
        raise ValueError(raw)
    datetime.strptime(raw, "%Y-%m-%d %H:%M")  # 존재하지 않는 날짜 거부
    return f"{raw[:10]}T{raw[11:]}+09:00"


def split_status(title: str, cause: str, system_side: str, grade: str) -> tuple[str, str]:
    """(조사중) 접두어를 status 로 분리한다(FM-05, BR-06). 원인·계통 조사중, 등급 평가예정도 조사중."""
    status = "CONFIRMED"
    if title.startswith(UNDER_INVESTIGATION_PREFIX):
        title = title[len(UNDER_INVESTIGATION_PREFIX):].lstrip()
        status = "UNDER_INVESTIGATION"
    if cause == "조사중" or system_side == "조사중" or grade == "평가예정":
        status = "UNDER_INVESTIGATION"
    return title, status


def base_incident_id(event_datetime_raw: str, unit_id: str) -> str:
    """INC-YYYYMMDD-HHMM-<unitId>(FM-01, BR-05). OPIS 순번은 쓰지 않는다."""
    m = DATETIME_RE.match(event_datetime_raw)
    if not m:
        raise ValueError(event_datetime_raw)
    y, mo, d, h, mi = m.groups()
    return f"INC-{y}{mo}{d}-{h}{mi}-{unit_id}"


def assign_incident_ids(items: list[tuple[str, str, int]]) -> dict[int, str]:
    """[(기본 ID, 제목, 행 번호)] → {행 번호: incidentId}.

    같은 기본 ID 가 겹치면 제목 사전순(같으면 행 번호순)으로 첫 번째는 그대로, 다음부터 -b, -c … 를 붙인다(4.1절).
    """
    groups: dict[str, list[tuple[str, int]]] = {}
    for base, title, row_no in items:
        groups.setdefault(base, []).append((title, row_no))
    out: dict[int, str] = {}
    for base, members in groups.items():
        members.sort()
        if len(members) > len(SUFFIXES) + 1:
            raise ValueError(f"같은 기본 ID 가 너무 많습니다: {base}")
        for i, (_, row_no) in enumerate(members):
            out[row_no] = base if i == 0 else f"{base}-{SUFFIXES[i - 1]}"
    return out


def normalize_rows(rows: list[MasterRow], resolve_unit: UnitResolver, row_ids: dict[int, str] | None = None) -> list[dict]:
    """row_ids 를 주면 {CSV 행 번호: incidentId} 를 채운다(보고서 파일 ↔ 사건 연결용)."""
    problems: list[str] = []
    partial: list[tuple[MasterRow, dict, str]] = []
    for r in rows:
        where = f"{r.row_no}행({r.event_datetime_raw} {r.facility_label})"
        rec: dict = {}
        try:
            rec["eventDateTime"] = parse_event_datetime(r.event_datetime_raw)
        except ValueError:
            problems.append(f"{where}: 발생일자 형식 '{r.event_datetime_raw}'")
        if r.plant_state not in PLANT_STATES:
            problems.append(f"{where}: 원전 상태 허용값 밖 '{r.plant_state}'")
        if r.system_side not in SYSTEM_SIDES:
            problems.append(f"{where}: 계통 허용값 밖 '{r.system_side}'")
        if r.cause not in CAUSE_CODES:
            problems.append(f"{where}: 원인 허용값 밖 '{r.cause}'")
        if r.trip_type not in TRIP_CODES:
            problems.append(f"{where}: 정지 유형 허용값 밖 '{r.trip_type}'")
        if r.grade not in GRADE_CODES:
            problems.append(f"{where}: 등급 허용값 밖 '{r.grade}'")
        if r.download_status not in (STATUS_PDF, STATUS_HWP, STATUS_NONE):
            problems.append(f"{where}: 다운로드 완료 여부 허용값 밖 '{r.download_status}'")
        for label, raw, pattern, key in (
            ("원자로출력", r.reactor_power_raw, POWER_RE, "reactorPowerPct"),
            ("발전기 출력", r.generator_output_raw, MWE_RE, "generatorOutputMWe"),
        ):
            try:
                rec[key] = parse_number(raw, pattern)
            except ValueError:
                problems.append(f"{where}: {label} 형식 '{raw}'")
        title = r.title
        if not title.strip():
            problems.append(f"{where}: 사건제목 없음")
        unit_id = ""
        try:
            unit_id, is_multi = resolve_unit(r.facility_label)
            rec["unitIds"] = [unit_id]
            rec["isMultiUnit"] = is_multi
        except LookupError as exc:
            problems.append(f"{where}: 시설을 호기에 매칭하지 못함 — {exc}")
        partial.append((r, rec, unit_id))
    if problems:
        raise NormalizeError(problems)

    ids = assign_incident_ids(
        [(base_incident_id(r.event_datetime_raw, unit_id), r.title, r.row_no) for r, _, unit_id in partial]
    )
    incidents = []
    for r, rec, _ in partial:
        title, status = split_status(r.title, r.cause, r.system_side, r.grade)
        rec.update(
            {
                "incidentId": ids[r.row_no],
                "facilityLabel": r.facility_label,
                "plantStateAtEvent": r.plant_state,
                "title": title,
                "systemSide": r.system_side,
                "causeCategory": CAUSE_CODES[r.cause],
                "tripType": TRIP_CODES[r.trip_type],
                "grade": GRADE_CODES[r.grade],
                "status": status,
                "sourceRef": {
                    "listUrl": OPIS_LIST_URL,
                    "eventDate": r.event_date,
                    "facilityLabel": r.facility_label,
                    "title": r.title,
                },
                "hasSourceDocument": r.download_status in (STATUS_PDF, STATUS_HWP),
                "sourceDocumentFormat": {STATUS_PDF: "pdf", STATUS_HWP: "hwp"}.get(r.download_status),
            }
        )
        incidents.append(rec)
        if row_ids is not None:
            row_ids[r.row_no] = rec["incidentId"]
    incidents.sort(key=lambda x: (x["eventDateTime"], x["incidentId"]))
    return incidents


def incidents_document(incidents: list[dict], content_version: str = CONTENT_VERSION) -> dict:
    return {"schemaVersion": SCHEMA_VERSION, "contentVersion": content_version, "incidents": incidents}


def normalize_summary(incidents: list[dict]) -> dict:
    """정규화 결과 분포(도메인 부록 B 와 대조용)."""

    def count(key: str) -> dict:
        return dict(sorted(Counter(i[key] for i in incidents).items()))

    return {
        "incidents": len(incidents),
        "causeCategory": count("causeCategory"),
        "systemSide": count("systemSide"),
        "tripType": count("tripType"),
        "grade": count("grade"),
        "plantStateAtEvent": count("plantStateAtEvent"),
        "status": count("status"),
        "isMultiUnit": sum(1 for i in incidents if i["isMultiUnit"]),
        "hasSourceDocument": sum(1 for i in incidents if i["hasSourceDocument"]),
        "idsWithSuffix": sorted(i["incidentId"] for i in incidents if re.search(r"-[b-z]$", i["incidentId"])),
    }
