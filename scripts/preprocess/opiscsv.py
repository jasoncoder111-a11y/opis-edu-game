"""정본 사건 목록 CSV(data-src/opis/opis_30yrs_list.csv, 도메인 DS-03) 읽기.

열 이름은 OPIS 내보내기 원래 표기를 그대로 쓴다(공백 2칸인 "원전  상태" 포함). 값은 바꾸지 않고 문자열 그대로 돌려준다.
해석(HTML 엔터티 디코딩, 분류값 변환)은 normalize.py(CP-01)가 맡는다.
"""

from __future__ import annotations

import csv
import html
import unicodedata
from dataclasses import dataclass
from pathlib import Path

EXPECTED_HEADER = [
    "순번",
    "시설",
    "발생일자",
    "원전  상태",
    "사건제목",
    "원자로출력 (%)",
    "발전기 출력 (MWe)",
    "계통",
    "원인",
    "정지 유형",
    "등급",
    "다운로드 완료 여부",
]

# "다운로드 완료 여부" 값(도메인 DS-03)
STATUS_PDF = "완료"
STATUS_HWP = "완료(HWP)"
STATUS_NONE = "미등록"
DOWNLOAD_STATUSES = (STATUS_PDF, STATUS_HWP, STATUS_NONE)


class CsvFormatError(ValueError):
    """CSV 머리줄·열 수가 예상과 다를 때."""


@dataclass(frozen=True)
class MasterRow:
    """CSV 한 행. row_no 는 CSV 안의 순서(1부터, 머리줄 제외)이며 ID 로 쓰지 않는다(FM-01)."""

    row_no: int
    seq: str
    facility_label: str
    event_datetime_raw: str
    plant_state: str
    title_raw: str
    reactor_power_raw: str
    generator_output_raw: str
    system_side: str
    cause: str
    trip_type: str
    grade: str
    download_status: str

    @property
    def event_date(self) -> str:
        return self.event_datetime_raw[:10]

    @property
    def title(self) -> str:
        """HTML 엔터티만 디코딩한 제목(FM-05). 그 밖의 글자는 바꾸지 않는다."""
        return decode_title(self.title_raw)


def decode_title(raw: str) -> str:
    """&#039; &#034; 같은 HTML 엔터티를 디코딩하고 유니코드 NFC 로 맞춘다. 공백·문장부호는 그대로 둔다."""
    return unicodedata.normalize("NFC", html.unescape(raw))


def read_master_rows(path: Path) -> list[MasterRow]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if header != EXPECTED_HEADER:
            raise CsvFormatError(f"CSV 머리줄이 예상과 다릅니다: {header!r}")
        rows: list[MasterRow] = []
        for i, cells in enumerate(reader, start=1):
            if not cells:
                continue
            if len(cells) != len(EXPECTED_HEADER):
                raise CsvFormatError(f"{i}번째 행의 열 수가 {len(cells)}개입니다(예상 {len(EXPECTED_HEADER)}개)")
            rows.append(MasterRow(i, *cells))
    return rows
