"""전처리 명령줄 진입점(로컬 전용, docs/3-architecture.md 5절).

    python3 -m scripts.preprocess.cli build                 # npm run data:build (CP-01~CP-04)
    python3 -m scripts.preprocess.cli extract               # CP-05 쪽별 텍스트 추출(보고서 링크 필요)
    python3 -m scripts.preprocess.cli verify [scenarioId]   # npm run data:verify -- <scenarioId> (CP-07)
    python3 -m scripts.preprocess.cli release               # npm run data:release (CP-08 검수 게이트 + CP-09 릴리스)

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
    return base_inputs(paths) + [
        (paths.exclusions_yaml, "사망사고 제외 기록 content/exclusions.yaml 을 만듭니다(BR-12, 도메인 OQ-14, 작업 11)."),
    ]


def base_inputs(paths: Paths) -> list[tuple[Path, str]]:
    """CP-01~CP-03 입력."""
    return [
        (paths.incidents_csv, "정본 사건 목록 CSV(472행)를 data-src/opis/ 에 둡니다(data-src/README.md)."),
        (paths.plants_csv, "도메인 문서 부록 A 를 옮긴 호기 CSV 를 data-src/opis/ 에 둡니다(작업 8)."),
        (paths.aliases_yaml, "별칭표 content/aliases.yaml 을 만듭니다(근거 필수, BR-08)."),
        (paths.principles_ref, "사용자 제공 한수원 10원칙·40속성 원문을 docs/ref-khnp-safety-culture-model.md 에 둡니다."),
        (paths.game_tiers_yaml, "속성 등급표 content/game-tiers.yaml 을 만듭니다(도메인 3.5절)."),
    ]


class BuildError(RuntimeError):
    """단계 검사 실패(허용값 밖, 매칭 실패, 근거 없음, 스키마 위반, 결정 안 된 제외 후보)."""


def load_extract_report(paths: Paths) -> dict | None:
    import json

    if not paths.extract_report.exists():
        return None
    return json.loads(paths.extract_report.read_text(encoding="utf-8"))


def run_exclusions(paths: Paths, incidents: list[dict], strict: bool):
    """CP-04. (ExclusionSet, 검색 리포트, 경고 목록). strict 이면 원문 전체 검색·근거 확인이 꼭 있어야 한다."""
    from scripts.preprocess import exclusions as exm

    extract_report = load_extract_report(paths)
    data = exm.load_exclusions_yaml(paths.exclusions_yaml)
    ex = exm.resolve(data, incidents)
    by_id = {i["incidentId"]: i for i in incidents}
    report = exm.scan(incidents, ex, paths.cache_dir, extract_report)
    problems = exm.unresolved_problems(report)
    warnings = []
    if extract_report is None:
        msg = "원문 전체 검색과 PDF 근거 확인을 하지 못했습니다(쪽별 텍스트 없음). 먼저 extract 를 실행합니다."
        if strict:
            problems.append(msg)
        else:
            warnings.append(msg)
            # PDF 근거는 캐시가 있어야 확인할 수 있다. CSV 근거만 확인한다
            ev_problems = [p for p in exm.check_evidence(ex, by_id, paths.cache_dir) if "캐시가 없어" not in p]
            problems.extend(ev_problems)
    else:
        problems.extend(exm.check_evidence(ex, by_id, paths.cache_dir))
    if problems:
        raise exm.ExclusionError(problems)
    return ex, report, warnings


def run_build(paths: Paths) -> dict:
    """CP-03, CP-02 → CP-01 → CP-04 순서로 실행하고 산출물을 쓴다. 결과 요약을 돌려준다."""
    from scripts.preprocess import exclusions as exm
    from scripts.preprocess import normalize as nz
    from scripts.preprocess import schemas
    from scripts.preprocess.jsonio import write_json
    from scripts.preprocess.pipeline import PipelineError, load_base

    try:
        base = load_base(paths)
        ex, scan_report, warnings = run_exclusions(paths, base.incidents, strict=False)
    except (PipelineError, exm.ExclusionError) as exc:
        raise BuildError(str(exc)) from exc

    schemas.write_valid_json(paths.public_data / "principles.json", "principles", base.principles_doc)
    schemas.write_valid_json(paths.public_data / "plants.json", "plants", base.plants_doc)
    # 사건 목록 초안(사망사고 제외 반영). 앱용 public/data/incidents.json 은 릴리스 빌드(CP-09, release 명령)만 쓴다(BR-33).
    kept = exm.apply(base.incidents, ex)
    schemas.write_valid_json(paths.incidents_draft, "incidents", nz.incidents_document(kept))
    write_json(paths.fatality_report, scan_report)
    if scan_report["fullTextSearched"]:
        paths.fatality_scan_md.write_text(exm.scan_markdown(scan_report), encoding="utf-8", newline="\n")
    summary = nz.normalize_summary(base.incidents)
    summary["plants"] = {"sites": len(base.registry.sites), "units": len(base.registry.units),
                         "aliases": sum(len(x["aliases"]) for x in [*base.registry.sites, *base.registry.units])}
    summary["principles"] = {"principles": len(base.principles_doc["principles"]),
                             "attributes": len(base.principles_doc["attributes"])}
    summary["exclusions"] = {"excluded": ex.excluded_ids, "kept": sorted(ex.kept),
                             "candidates": len(scan_report["candidates"]), "fullTextSearched": scan_report["fullTextSearched"]}
    summary["warnings"] = warnings
    write_json(paths.cache_reports / "normalize.json", summary)
    return summary


def cmd_build(paths: Paths, args: argparse.Namespace) -> int:
    require_inputs(paths, build_inputs(paths))
    try:
        summary = run_build(paths)
    except BuildError as exc:
        print(f"data:build 실패\n{exc}", file=sys.stderr)
        return EXIT_FAILED
    pr_ = summary["principles"]
    print(f"CP-03 원칙·속성: 원칙 {pr_['principles']}, 속성 {pr_['attributes']} → {paths.rel(paths.public_data / 'principles.json')}")
    p = summary["plants"]
    print(f"CP-02 호기: 발전소 {p['sites']}, 호기 {p['units']}, 별칭 {p['aliases']} → {paths.rel(paths.public_data / 'plants.json')}")
    print(
        f"CP-01 사건: {summary['incidents']}건(복수 호기 {summary['isMultiUnit']}, 원문 있음 {summary['hasSourceDocument']}, "
        f"조사중 {summary['status'].get('UNDER_INVESTIGATION', 0)})"
    )
    e = summary["exclusions"]
    print(
        f"CP-04 제외: {len(e['excluded'])}건 제외, 유지 결정 {len(e['kept'])}건, 키워드 후보 {e['candidates']}건 "
        f"(원문 전체 검색 {'함' if e['fullTextSearched'] else '안 함'}) → {paths.rel(paths.incidents_draft)}(초안, 제외 반영)"
    )
    for w in summary["warnings"]:
        print(f"  주의: {w}", file=sys.stderr)
    return EXIT_OK


def cmd_extract(paths: Paths, args: argparse.Namespace) -> int:
    from scripts.preprocess import extract as exm
    from scripts.preprocess import inventory as inv
    from scripts.preprocess.jsonio import write_json
    from scripts.preprocess.pipeline import PipelineError, load_base

    require_inputs(
        paths,
        base_inputs(paths)
        + [(paths.reports_dir, "보고서 저장소 opis-edu-data 를 data-src/opis/reports 에 링크합니다(data-src/README.md).")],
    )
    try:
        base = load_base(paths)
        result = inv.build_inventory(base.rows, inv.list_report_files(paths.reports_dir), inv.load_shortened_names(paths.data_src_readme))
        docs = exm.collect_documents(result.matches, base.row_ids)
        report = exm.run_extract(paths, docs, args.tool, args.jobs)
    except (PipelineError, exm.ExtractToolError) as exc:
        print(f"extract 실패\n{exc}", file=sys.stderr)
        return EXIT_FAILED
    write_json(paths.extract_report, report)
    paths.extraction_md.write_text(exm.extraction_markdown(report), encoding="utf-8", newline="\n")
    c = report["counts"]
    q = c["byQuality"]
    print(
        f"CP-05 추출({report['tool']['selected']}): PDF {c['pdfFiles']}개 {c['pages']}쪽 — OK {q['OK']}, LOW_TEXT {q['LOW_TEXT']}, "
        f"GARBLED {q['GARBLED']}, SCANNED {q['SCANNED']}, FAILED {q['FAILED']}; HWP 추출 안 함 {c['hwpSkipped']}"
    )
    print(f"  텍스트를 쓸 수 있는 사건 {c['incidentsTextUsable']}/{c['incidentsWithDocuments']}")
    print(f"  → {paths.rel(paths.pages_dir)}/, {paths.rel(paths.extract_report)}, {paths.rel(paths.extraction_md)}")
    return EXIT_OK


def cmd_release(paths: Paths, args: argparse.Namespace) -> int:
    """CP-08 검수 게이트 + CP-09 릴리스 빌드. 승인 항목만 public/data 에 쓴다."""
    from scripts.preprocess import exclusions as exm
    from scripts.preprocess import release as rl
    from scripts.preprocess import review as rv
    from scripts.preprocess import schemas
    from scripts.preprocess.pipeline import PipelineError

    require_inputs(paths, build_inputs(paths))
    out_dir = args.out.resolve() if args.out else None
    try:
        report = rl.run_release(paths, out_dir)
    except rl.ReleaseError as exc:
        _print_release(report=exc.report)
        print(f"release 실패 — public/data 는 바꾸지 않았습니다\n{exc}", file=sys.stderr)
        return EXIT_FAILED
    except (PipelineError, exm.ExclusionError, rv.ReviewError, schemas.SchemaValidationError) as exc:
        print(f"release 실패\n{exc}", file=sys.stderr)
        return EXIT_FAILED
    _print_release(report)
    try:
        target = paths.rel(out_dir or paths.public_data)
    except ValueError:  # 저장소 밖 폴더 — 절대경로는 출력에 남기지 않는다(BR-32)
        target = (out_dir or paths.public_data).name
    print(f"CP-09 릴리스: {report['contentVersion']} (G3_RELEASE {report['g3Release']['reviewId']}) → {target}/")
    return EXIT_OK


def _print_release(report: dict | None) -> None:
    if not report:
        return
    c = report["counts"]
    print(f"CP-08 검수 게이트: 시나리오 {c['scenarios']}/{len(report['scenarios'])}, 교훈 {c['lessons']}, "
          f"용어 {c['glossary']}/{len(report['glossary'])}, 사건 {c['incidents']}건(제외 {len(report['excludedIncidentIds'])}건)")
    for kind in ("scenarios", "glossary", "courses"):
        for e in report[kind]:
            if not e["included"]:
                key = e.get("scenarioId") or e.get("id")
                print(f"  제외됨 {key}: {'; '.join(e['reasons'])}")
    print(f"  후보 해시(G3_RELEASE contentHash): {report['candidateHash']}")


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
    """CP-07 근거 검증. 시나리오 ID 를 주면 그것만, 없으면 content/scenarios 전체를 검증한다."""
    from scripts.preprocess import exclusions as exm
    from scripts.preprocess import verify as vf
    from scripts.preprocess.pipeline import PipelineError, load_base

    require_inputs(paths, build_inputs(paths))
    try:
        files = vf.select_scenarios(paths, args.scenario_ids)
    except vf.VerifyInputError as exc:
        print(str(exc), file=sys.stderr)
        return EXIT_MISSING_INPUT
    if not files:
        print("검증할 시나리오가 없습니다(content/scenarios/*.yaml).")
        return EXIT_OK
    try:
        base = load_base(paths)
        ex = exm.resolve(exm.load_exclusions_yaml(paths.exclusions_yaml), base.incidents)
    except (PipelineError, exm.ExclusionError) as exc:
        print(f"verify 실패\n{exc}", file=sys.stderr)
        return EXIT_FAILED
    if not paths.extract_report.exists():
        print("  주의: 추출 품질 리포트가 없습니다. 먼저 extract 를 실행합니다(규칙 1·5가 실패합니다).", file=sys.stderr)
    reports = vf.run_verify(paths, vf.make_context(paths, base, set(ex.excluded_ids)), files)
    for rep in reports:
        stream = sys.stdout if rep["passed"] else sys.stderr
        for line in vf.summarize(rep):
            print(line, file=stream)
        print(f"  → {paths.rel(vf.report_path(paths, rep['scenarioId']))}", file=stream)
    failed = [r for r in reports if not r["passed"]]
    print(f"CP-07 근거 검증: {len(reports) - len(failed)}/{len(reports)} 통과")
    return EXIT_FAILED if failed else EXIT_OK


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python3 -m scripts.preprocess.cli", description="opis-edu-game 로컬 전처리")
    parser.add_argument("--root", type=Path, default=None, help="저장소 루트(기본: 이 파일 기준)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build", help="정적 JSON·사건 초안 만들기(CP-01~CP-04)")
    ext = sub.add_parser("extract", help="보고서 PDF 쪽별 텍스트 추출과 품질 리포트(CP-05, 작업 10)")
    ext.add_argument("--tool", choices=["auto", "pdftotext", "pypdf"], default="auto", help="추출 도구(기본: pdftotext, 없으면 pypdf)")
    ext.add_argument("--jobs", type=int, default=4, help="동시에 처리할 파일 수")
    ver = sub.add_parser("verify", help="시나리오 근거 검증(CP-07, 작업 12)")
    ver.add_argument("scenario_ids", nargs="*", metavar="scenarioId", help="검증할 시나리오 ID(없으면 전체)")
    rel = sub.add_parser("release", help="검수 게이트와 릴리스 빌드(CP-08·CP-09, 작업 13): 승인 항목만 public/data 에")
    rel.add_argument("--out", type=Path, default=None, help="출력 폴더(기본: public/data)")
    sub.add_parser("inventory", help="CSV ↔ 보고서 파일 인벤토리와 SHA256SUMS 만들기(작업 6)")
    ck = sub.add_parser("checksums", help="data-src/opis/SHA256SUMS 검증")
    ck.add_argument("--verify", action="store_true", default=True, help="검증(기본 동작)")
    return parser


COMMANDS = {
    "build": cmd_build,
    "extract": cmd_extract,
    "release": cmd_release,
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
