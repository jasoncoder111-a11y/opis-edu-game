"""전처리 명령줄 진입점(로컬 전용, docs/3-architecture.md 5절).

    python3 -m scripts.preprocess.cli build      # npm run data:build
    python3 -m scripts.preprocess.cli verify     # CP-07 근거 검증(작업 12)

앱 빌드(npm run build)·실행(npm start)은 이 모듈을 부르지 않는다. AI Studio·Cloud Run 에는 Python 이 없을 수 있다.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from scripts.preprocess.paths import Paths

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_MISSING_INPUT = 2
EXIT_NOT_IMPLEMENTED = 3


class MissingInputError(RuntimeError):
    """필수 입력 파일이 없을 때. 원인과 해결 방법을 메시지에 담는다."""


def require_inputs(paths: Paths, required: Sequence[tuple[Path, str]]) -> None:
    missing = [(p, hint) for p, hint in required if not p.exists()]
    if missing:
        lines = ["입력 파일이 없어 전처리를 멈춥니다."]
        for p, hint in missing:
            lines.append(f"  - 없음: {paths.rel(p)}")
            lines.append(f"    해결: {hint}")
        raise MissingInputError("\n".join(lines))


def build_inputs(paths: Paths) -> list[tuple[Path, str]]:
    return [
        (paths.incidents_csv, "정본 사건 목록 CSV(472행)를 data-src/opis/ 에 둡니다(data-src/README.md)."),
    ]


def cmd_build(paths: Paths, args: argparse.Namespace) -> int:
    require_inputs(paths, build_inputs(paths))
    print("data:build 입력 확인 완료")
    return EXIT_OK


def cmd_verify(paths: Paths, args: argparse.Namespace) -> int:
    print("verify(CP-07 근거 검증)는 아직 구현 전입니다(docs/5-plan.md 작업 12).", file=sys.stderr)
    return EXIT_NOT_IMPLEMENTED


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python3 -m scripts.preprocess.cli", description="opis-edu-game 로컬 전처리")
    parser.add_argument("--root", type=Path, default=None, help="저장소 루트(기본: 이 파일 기준)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build", help="정적 JSON 만들기(CP-01~CP-03)")
    sub.add_parser("verify", help="시나리오 근거 검증(CP-07, 작업 12)")
    return parser


COMMANDS = {
    "build": cmd_build,
    "verify": cmd_verify,
}


def main(argv: Sequence[str] | None = None) -> int:
    args = make_parser().parse_args(argv)
    paths = Paths(args.root.resolve()) if args.root else Paths.default()
    try:
        return COMMANDS[args.command](paths, args)
    except MissingInputError as exc:
        print(str(exc), file=sys.stderr)
        return EXIT_MISSING_INPUT


if __name__ == "__main__":  # pragma: no cover - 모듈 실행 진입점
    sys.exit(main())
