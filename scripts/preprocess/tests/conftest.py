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


def copy_principle_inputs(root: Path) -> None:
    """원칙·속성 입력(ref 원문, 등급표)은 정적 문서라 실제 파일을 가짜 저장소로 복사해 쓴다."""
    import shutil

    from scripts.preprocess.paths import REPO_ROOT

    for rel in ["docs/ref-khnp-safety-culture-model.md", "content/game-tiers.yaml"]:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO_ROOT / rel, root / rel)


def write_empty_exclusions(root: Path) -> None:
    """제외 기록이 없는 가상 저장소용 content/exclusions.yaml(작업 11부터 build 필수 입력)."""
    path = root / "content" / "exclusions.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("exclusions: []\nkept: []\n", encoding="utf-8")
