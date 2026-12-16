"""정적 JSON 출력 도우미.

같은 입력이면 바이트 단위로 같은 파일이 나오도록(결정적 출력) 직렬화 규칙을 한곳에 모은다.
- 키 정렬, 들여쓰기 2칸, 한글을 이스케이프하지 않음(UTF-8), 마지막 줄바꿈 1개
- NaN·Infinity 는 JSON 표준이 아니므로 거부한다
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def dumps_stable(data: Any) -> str:
    """data 를 결정적인 JSON 문자열로 바꾼다(끝에 줄바꿈 포함)."""
    return json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


def write_json(path: Path, data: Any) -> None:
    """dumps_stable 결과를 UTF-8(LF)로 쓴다. 상위 폴더가 없으면 만든다."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dumps_stable(data), encoding="utf-8", newline="\n")
