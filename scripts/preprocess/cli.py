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


def cmd_inventory(paths: Paths, args: argparse.Namespace) -> int:
    from scripts.preprocess import inventory as inv
    from scripts.preprocess.jsonio import write_json
    from scripts.preprocess.opiscsv import read_master_rows

    require_inputs(
        paths,
        [
            (paths.incidents_csv, "정본 사건 목록 CSV 를 data-src/opis/ 에 둡니다."),
            (paths.reports_dir, "보고서 저장소 opis-edu-data 를 data-src/opis/reports 에 링크합니다(data-src/README.md)."),
        ],
    )
    rows = read_master_rows(paths.incidents_csv)
    files = inv.list_report_files(paths.reports_dir)
    result = inv.build_inventory(rows, files, inv.load_shortened_names(paths.data_src_readme))
    report = inv.inventory_report(result, paths.rel(paths.incidents_csv), paths.rel(paths.reports_dir))
    write_json(paths.cache_reports / "inventory.json", report)
    paths.inventory_md.write_text(inv.inventory_markdown(report), encoding="utf-8", newline="\n")
    rel_paths = [paths.rel(paths.incidents_csv)[len("data-src/opis/"):]] + [f"reports/{f.path}" for f in files]
    paths.checksums_file.write_text(inv.checksum_lines(paths.opis_dir, rel_paths), encoding="utf-8", newline="\n")
    c = report["counts"]
    print(
        f"인벤토리: CSV {c['csvRows']}행 {c['csvByDownloadStatus']}, 보고서 {c['reportFiles']}개, "
        f"맞춘 파일 {c['matchedFiles']}, 안 맞는 파일 {c['unmatchedFiles']}, 파일 못 찾은 사건 {c['rowsMissingFiles']}"
    )
    print(f"  → {paths.rel(paths.inventory_md)}, {paths.rel(paths.checksums_file)}, {paths.rel(paths.cache_reports / 'inventory.json')}")
    if c["unmatchedFiles"] or c["rowsMissingFiles"] or c["rowsUnexpectedFiles"] or c["formatMismatches"]:
        print("  주의: 맞지 않는 항목이 있습니다. INVENTORY.md 목록을 검토하세요.", file=sys.stderr)
    return EXIT_OK


def cmd_checksums(paths: Paths, args: argparse.Namespace) -> int:
    from scripts.preprocess import inventory as inv

    require_inputs(paths, [(paths.checksums_file, "먼저 inventory 명령으로 SHA256SUMS 를 만듭니다.")])
    results = inv.verify_checksums(paths.opis_dir, paths.checksums_file)
    bad = [(p, s) for p, s in results if s != "OK"]
    for p, s in bad:
        print(f"{p}: {s}", file=sys.stderr)
    print(f"체크섬 검증: {len(results) - len(bad)}/{len(results)} OK")
    return EXIT_FAILED if bad else EXIT_OK


def cmd_verify(paths: Paths, args: argparse.Namespace) -> int:
    print("verify(CP-07 근거 검증)는 아직 구현 전입니다(docs/5-plan.md 작업 12).", file=sys.stderr)
    return EXIT_NOT_IMPLEMENTED


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python3 -m scripts.preprocess.cli", description="opis-edu-game 로컬 전처리")
    parser.add_argument("--root", type=Path, default=None, help="저장소 루트(기본: 이 파일 기준)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build", help="정적 JSON 만들기(CP-01~CP-03)")
    sub.add_parser("verify", help="시나리오 근거 검증(CP-07, 작업 12)")
    sub.add_parser("inventory", help="CSV ↔ 보고서 파일 인벤토리와 SHA256SUMS 만들기(작업 6)")
    ck = sub.add_parser("checksums", help="data-src/opis/SHA256SUMS 검증")
    ck.add_argument("--verify", action="store_true", default=True, help="검증(기본 동작)")
    return parser


COMMANDS = {
    "build": cmd_build,
    "verify": cmd_verify,
    "inventory": cmd_inventory,
    "checksums": cmd_checksums,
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
