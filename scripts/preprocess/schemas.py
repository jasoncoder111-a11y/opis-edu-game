"""shared/schemas/*.schema.json 을 읽고 검증한다(Python 쪽 계약, docs/3-architecture.md 4.1절).

Vitest 계약 테스트(tests/contract/)는 같은 스키마 파일을 ajv 로 다시 검증한다.
"""

from __future__ import annotations

import json
from pathlib import Path
from functools import lru_cache
from typing import Any

from jsonschema import Draft7Validator

from scripts.preprocess.paths import Paths

SCHEMA_NAMES = (
    "manifest",
    "incidents",
    "plants",
    "principles",
    "scenarios-index",
    "scenario",
    "lessons",
    "glossary",
    "courses",
    "audio-manifest",
)


# 사람이 쓰는 콘텐츠 소스(YAML)의 형식. Python 전처리만 읽으므로 shared/schemas(앱 계약) 밖,
# scripts/preprocess/content_schemas/ 에 둔다(작업 11~13).
CONTENT_SCHEMA_NAMES = ("exclusions", "scenario-source", "review-records", "glossary-source", "courses-source")
CONTENT_SCHEMA_DIR = Path(__file__).resolve().parent / "content_schemas"


class SchemaValidationError(ValueError):
    """스키마 검증 실패. 메시지에 스키마 이름과 위치별 오류를 담는다."""


@lru_cache(maxsize=None)
def load_schema(name: str) -> dict[str, Any]:
    if name in SCHEMA_NAMES:
        path = Paths.default().schemas_dir / f"{name}.schema.json"
    elif name in CONTENT_SCHEMA_NAMES:
        path = CONTENT_SCHEMA_DIR / f"{name}.schema.json"
    else:
        raise KeyError(f"알 수 없는 스키마: {name}")
    return json.loads(path.read_text(encoding="utf-8"))


def check_schema(name: str) -> None:
    Draft7Validator.check_schema(load_schema(name))


def errors(name: str, data: Any) -> list[str]:
    validator = Draft7Validator(load_schema(name))
    found = sorted(validator.iter_errors(data), key=lambda e: (list(map(str, e.absolute_path)), e.message))
    return [f"/{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in found]


def validate(name: str, data: Any) -> None:
    problems = errors(name, data)
    if problems:
        head = "\n  ".join(problems[:20])
        more = f"\n  … 외 {len(problems) - 20}건" if len(problems) > 20 else ""
        raise SchemaValidationError(f"{name} 스키마 검증 실패({len(problems)}건):\n  {head}{more}")


def schema_for_public_path(rel_path: str) -> str | None:
    """public/data 기준 상대 경로 → 스키마 이름. 대응이 없으면 None."""
    fixed = {
        "manifest.json": "manifest",
        "incidents.json": "incidents",
        "plants.json": "plants",
        "principles.json": "principles",
        "scenarios/index.json": "scenarios-index",
        "lessons.json": "lessons",
        "glossary.json": "glossary",
        "courses.json": "courses",
    }
    if rel_path in fixed:
        return fixed[rel_path]
    if rel_path.startswith("scenarios/SCN-") and rel_path.endswith(".json"):
        return "scenario"
    return None


def write_valid_json(path, name: str, data: Any) -> None:
    """스키마로 검증한 뒤에만 결정적 JSON 으로 쓴다(검증 실패 시 파일을 만들지 않는다)."""
    from scripts.preprocess.jsonio import write_json

    validate(name, data)
    write_json(path, data)
