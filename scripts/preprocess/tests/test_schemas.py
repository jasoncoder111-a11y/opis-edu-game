"""작업 5: shared/schemas 의 JSON Schema 를 유효·무효 표본으로 검증한다(NFR-11).

표본은 tests/fixtures/schema-samples.json 하나를 Vitest 계약 테스트와 함께 쓴다.
"""

import copy
import json

import pytest

from scripts.preprocess import schemas
from scripts.preprocess.paths import Paths

PATHS = Paths.default()
SAMPLES = json.loads((PATHS.root / "tests/fixtures/schema-samples.json").read_text(encoding="utf-8"))["samples"]

EXPECTED = [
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
]


def apply_patch(doc, patch):
    out = copy.deepcopy(doc)
    for op in patch:
        parts = op["path"].split("/")
        parent = out
        for part in parts[:-1]:
            parent = parent[int(part)] if isinstance(parent, list) else parent[part]
        last = parts[-1]
        if op["op"] == "remove":
            if isinstance(parent, list):
                del parent[int(last)]
            else:
                del parent[last]
        else:
            if isinstance(parent, list):
                parent[int(last)] = op["value"]
            else:
                parent[last] = op["value"]
    return out


def test_all_ten_schemas_exist_and_have_samples():
    assert sorted(schemas.SCHEMA_NAMES) == sorted(EXPECTED)
    for name in EXPECTED:
        assert (PATHS.schemas_dir / f"{name}.schema.json").is_file()
        assert name in SAMPLES, f"{name} 표본 없음"
        assert SAMPLES[name]["invalid"], f"{name} 무효 표본 없음"


@pytest.mark.parametrize("name", EXPECTED)
def test_schema_itself_is_valid_draft7(name):
    schemas.check_schema(name)


@pytest.mark.parametrize("name", EXPECTED)
def test_valid_sample_passes(name):
    assert schemas.errors(name, SAMPLES[name]["valid"]) == []


@pytest.mark.parametrize(
    "name,case",
    [(name, case) for name in EXPECTED for case in SAMPLES[name]["invalid"]],
    ids=lambda v: v if isinstance(v, str) else v["why"],
)
def test_invalid_sample_fails(name, case):
    doc = apply_patch(SAMPLES[name]["valid"], case["patch"])
    assert schemas.errors(name, doc), f"{name}: '{case['why']}' 이(가) 통과하면 안 된다"


def test_validate_raises_with_readable_message():
    with pytest.raises(schemas.SchemaValidationError) as exc:
        schemas.validate("courses", {"schemaVersion": 1})
    assert "courses" in str(exc.value)
    assert "contentVersion" in str(exc.value)


def test_validate_returns_none_on_success():
    assert schemas.validate("courses", SAMPLES["courses"]["valid"]) is None


def test_unknown_schema_name_is_rejected():
    with pytest.raises(KeyError):
        schemas.load_schema("nope")


def test_schema_for_public_path_maps_files():
    assert schemas.schema_for_public_path("plants.json") == "plants"
    assert schemas.schema_for_public_path("scenarios/index.json") == "scenarios-index"
    assert schemas.schema_for_public_path("scenarios/SCN-20000101-0930-fixture-1.json") == "scenario"
    assert schemas.schema_for_public_path("unknown.json") is None


def test_write_valid_json_writes_only_valid(tmp_path):
    target = tmp_path / "courses.json"
    with pytest.raises(schemas.SchemaValidationError):
        schemas.write_valid_json(target, "courses", {"schemaVersion": 1})
    assert not target.exists()
    schemas.write_valid_json(target, "courses", SAMPLES["courses"]["valid"])
    assert json.loads(target.read_text(encoding="utf-8")) == SAMPLES["courses"]["valid"]


def test_long_error_list_is_truncated():
    bad = {"schemaVersion": 1, "contentVersion": "2026.12.16-1", "courses": [{"id": "x"}] * 30}
    with pytest.raises(schemas.SchemaValidationError) as exc:
        schemas.validate("courses", bad)
    assert "외" in str(exc.value)
