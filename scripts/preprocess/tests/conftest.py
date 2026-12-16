"""전처리 테스트 공용 픽스처. 실제 data-src/ 나 별도 저장소의 보고서에 의존하지 않도록 작은 가짜 저장소를 만든다.

모든 사건 행은 가상이다(제목에 [테스트용 가상 사건] 표시, BR-01).
"""

from __future__ import annotations

import csv
from pathlib import Path

from scripts.preprocess.opiscsv import EXPECTED_HEADER

M = "[테스트용 가상 사건]"


def write_csv(path: Path, rows: list[list[str]], header: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header or EXPECTED_HEADER)
        w.writerows(rows)


def row(seq, facility, dt, title, status="완료", cause="기계 결함", state="가동", power="100 %", gen="1000 MWe",
        side="2차", trip="자동", grade="0"):
    return [str(seq), facility, dt, state, title, power, gen, side, cause, trip, grade, status]
