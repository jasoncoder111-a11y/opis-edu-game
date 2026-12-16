"""작업 5: CLI 와 npm 연결 규칙."""

import json
import subprocess
import sys

import pytest

from scripts.preprocess import cli
from scripts.preprocess.paths import REPO_ROOT, Paths


def test_build_without_input_exits_with_reason(tmp_path, capsys):
    code = cli.main(["--root", str(tmp_path), "build"])
    err = capsys.readouterr().err
    assert code == cli.EXIT_MISSING_INPUT
    assert "data-src/opis/opis_30yrs_list.csv" in err
    assert "해결" in err
    assert str(tmp_path) not in err  # 절대경로를 남기지 않는다(BR-32)


def test_verify_without_input_exits_with_reason(tmp_path, capsys):
    # 작업 12 에서 구현됨(이전: 종료 코드 3 '구현 전'). 입력이 없으면 원인을 알리고 2로 끝난다
    assert cli.main(["--root", str(tmp_path), "verify"]) == cli.EXIT_MISSING_INPUT
    assert "해결" in capsys.readouterr().err


def test_command_is_required():
    with pytest.raises(SystemExit):
        cli.main([])


def test_module_runs_as_script(tmp_path):
    proc = subprocess.run(
        [sys.executable, "-m", "scripts.preprocess.cli", "--root", str(tmp_path), "build"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == cli.EXIT_MISSING_INPUT
    assert "입력 파일이 없어" in proc.stderr


def test_npm_data_build_calls_python_cli():
    scripts = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))["scripts"]
    assert scripts["data:build"] == "python3 -m scripts.preprocess.cli build"


@pytest.mark.parametrize("name", ["build", "start", "postinstall", "prepare", "dev"])
def test_app_scripts_do_not_call_python_or_data_src(name):
    scripts = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))["scripts"]
    value = scripts.get(name, "")
    assert "python" not in value
    assert "data-src" not in value


def test_no_python_config_at_repo_root():
    for name in ["requirements.txt", "pyproject.toml", "setup.py", "setup.cfg", "Pipfile"]:
        assert not (REPO_ROOT / name).exists(), f"루트에 {name} 가 있으면 안 된다(docs/3-architecture.md 3절)"


def test_requirements_list_runtime_dependencies():
    text = (REPO_ROOT / "scripts/preprocess/requirements.txt").read_text(encoding="utf-8")
    for dep in ["pyyaml", "jsonschema", "pytest", "pytest-cov"]:
        assert dep in text.lower()


def test_build_with_input_succeeds(tmp_path, capsys):
    from scripts.preprocess.opiscsv import EXPECTED_HEADER
    from scripts.preprocess.plants import PLANTS_HEADER, write_plants_csv

    from .conftest import copy_principle_inputs, write_csv, write_empty_exclusions

    p = Paths(tmp_path)
    write_csv(p.incidents_csv, [], header=EXPECTED_HEADER)
    write_plants_csv(p.plants_csv, PLANTS_HEADER, [["Fixture-1", "가상1호기", "PWR", "1", "1", "", "2000-01-01", "", "-", "운영"]])
    p.aliases_yaml.parent.mkdir(parents=True)
    p.aliases_yaml.write_text("aliases: []\n", encoding="utf-8")
    copy_principle_inputs(tmp_path)
    write_empty_exclusions(tmp_path)
    assert cli.main(["--root", str(tmp_path), "build"]) == cli.EXIT_OK
