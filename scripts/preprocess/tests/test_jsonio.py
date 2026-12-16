import math

import pytest

from scripts.preprocess.jsonio import dumps_stable, write_json


def test_dumps_stable_sorts_keys_and_keeps_korean():
    text = dumps_stable({"b": 1, "a": "고리 1호기"})
    assert text == '{\n  "a": "고리 1호기",\n  "b": 1\n}\n'


def test_dumps_stable_is_deterministic_regardless_of_insertion_order():
    assert dumps_stable({"x": 1, "y": [2, 3]}) == dumps_stable({"y": [2, 3], "x": 1})


def test_dumps_stable_rejects_nan():
    with pytest.raises(ValueError):
        dumps_stable({"v": math.nan})


def test_write_json_creates_parent_and_uses_lf(tmp_path):
    target = tmp_path / "nested" / "out.json"
    write_json(target, {"k": "값"})
    raw = target.read_bytes()
    assert raw == '{\n  "k": "값"\n}\n'.encode("utf-8")
    assert b"\r\n" not in raw
