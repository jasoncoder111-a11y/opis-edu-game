"""원천 자료 인벤토리(작업 6, 도메인 DS-03·DS-04·BR-35·BR-37·BR-41).

정본 CSV 행과 보고서 파일(data-src/opis/reports/, 별도 저장소 opis-edu-data 링크)을 일자·제목으로 대조한다.
- 파일 이름 `YYYY-MM-DD_사건제목[_N_문서명].pdf|hwp` 의 HTML 엔터티를 디코딩해 CSV 제목과 맞춘다
- 리눅스 파일 이름 길이 때문에 줄인 파일은 data-src/README.md 표(줄인 이름 → 원래 이름)로 되돌려 맞춘다
- 맞지 않는 파일·파일이 없는 사건은 추정으로 채우지 않고 목록으로 남긴다
출력은 결정적이다(정렬, 실행 시각 없음).
"""

from __future__ import annotations

import hashlib
import html
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from scripts.preprocess.opiscsv import STATUS_HWP, STATUS_NONE, STATUS_PDF, MasterRow

REPORT_EXTS = (".pdf", ".hwp")
NAME_RE = re.compile(r"^(?P<date>\d{4}-\d{2}-\d{2})_(?P<stem>.+)$")
PART_RE = re.compile(r"^_(?P<part>\d+)_.+$")
UNSAFE_FILENAME_CHARS = re.compile(r'[/\\:*?"<>|]')
SHORTENED_ROW_RE = re.compile(r"^\|\s*`reports/(?P<short>[^`]+)`\s*\|\s*`(?P<orig>[^`]+)`\s*\|\s*$")

METHOD_EXACT = "EXACT"  # 파일 제목 == CSV 제목
METHOD_PART = "PART"  # 한 사건의 여러 보고서: <제목>_<번호>_<문서명>
METHOD_SHORTENED = "SHORTENED_NAME"  # README 표로 원래 이름을 되살려 맞춤
METHOD_QUOTE_STRIPPED = "QUOTE_STRIPPED"  # 제목의 'C' 같은 따옴표 표기를 빼면 같음(검토 권장)


def match_key(text: str) -> str:
    """대조용 키: 엔터티 디코딩, NFC, 파일 이름에 못 쓰는 글자를 '_' 로, 공백 정리."""
    s = unicodedata.normalize("NFC", html.unescape(text))
    s = UNSAFE_FILENAME_CHARS.sub("_", s)
    return re.sub(r"\s+", " ", s).strip()


@dataclass(frozen=True)
class ReportFile:
    path: str  # reports/ 기준 상대 경로(POSIX, NFC)
    folder: str
    date: str | None
    stem: str | None  # 날짜와 확장자를 뺀 이름(원래 표기)
    ext: str

    @property
    def name(self) -> str:
        return self.path.rsplit("/", 1)[-1]


def parse_report_path(rel_path: str) -> ReportFile:
    rel_path = unicodedata.normalize("NFC", rel_path)
    folder, _, name = rel_path.rpartition("/")
    base, dot, ext = name.rpartition(".")
    ext = f".{ext.lower()}" if dot else ""
    m = NAME_RE.match(base if dot else name)
    if not m:
        return ReportFile(rel_path, folder, None, None, ext)
    return ReportFile(rel_path, folder, m.group("date"), m.group("stem"), ext)


def list_report_files(reports_dir: Path) -> list[ReportFile]:
    files = []
    for p in reports_dir.rglob("*"):
        if p.is_file() and not p.name.startswith("."):
            files.append(parse_report_path(p.relative_to(reports_dir).as_posix()))
    return sorted(files, key=lambda f: f.path)


def load_shortened_names(readme: Path) -> dict[str, str]:
    """data-src/README.md "이름을 줄인 파일" 표 → {줄인 파일 이름: 원래 파일 이름}."""
    if not readme.exists():
        return {}
    mapping = {}
    for line in readme.read_text(encoding="utf-8").splitlines():
        m = SHORTENED_ROW_RE.match(line.strip())
        if m:
            short_name = m.group("short").rsplit("/", 1)[-1]
            mapping[unicodedata.normalize("NFC", short_name)] = unicodedata.normalize("NFC", m.group("orig"))
    return mapping


@dataclass
class FileMatch:
    file: ReportFile
    row_no: int
    method: str
    part: int | None


@dataclass
class InventoryResult:
    rows: list[MasterRow]
    files: list[ReportFile]
    matches: list[FileMatch] = field(default_factory=list)
    unmatched: list[ReportFile] = field(default_factory=list)

    def files_by_row(self) -> dict[int, list[FileMatch]]:
        out: dict[int, list[FileMatch]] = {}
        for m in self.matches:
            out.setdefault(m.row_no, []).append(m)
        for lst in out.values():
            lst.sort(key=lambda m: m.file.path)
        return out

    def shared_files(self) -> dict[str, list[int]]:
        """여러 사건 행이 같은 파일을 쓰는 경우 {파일: [행 번호…]}."""
        by_file: dict[str, list[int]] = {}
        for m in self.matches:
            by_file.setdefault(m.file.path, []).append(m.row_no)
        return {k: sorted(v) for k, v in sorted(by_file.items()) if len(v) > 1}

    def rows_missing_files(self) -> list[MasterRow]:
        """원문 있음(완료·완료(HWP))인데 파일을 못 찾은 사건."""
        by_row = self.files_by_row()
        return [r for r in self.rows if r.download_status in (STATUS_PDF, STATUS_HWP) and r.row_no not in by_row]

    def rows_unexpected_files(self) -> list[MasterRow]:
        """원문 미등록인데 파일이 맞춰진 사건(검토 필요)."""
        by_row = self.files_by_row()
        return [r for r in self.rows if r.download_status == STATUS_NONE and r.row_no in by_row]

    def format_mismatches(self) -> list[tuple[MasterRow, FileMatch]]:
        """CSV 상태(완료=PDF, 완료(HWP)=HWP)와 파일 형식이 다른 경우."""
        expected = {STATUS_PDF: ".pdf", STATUS_HWP: ".hwp"}
        rows = {r.row_no: r for r in self.rows}
        out = []
        for m in self.matches:
            row = rows[m.row_no]
            want = expected.get(row.download_status)
            if want and m.file.ext != want:
                out.append((row, m))
        return out

    def cause_folder_mismatches(self) -> list[tuple[MasterRow, FileMatch]]:
        """폴더(원인 분류)와 CSV 원인 열이 다른 경우. 정본은 CSV(OPIS) 값이다(BR-04)."""
        rows = {r.row_no: r for r in self.rows}
        return [(rows[m.row_no], m) for m in self.matches if m.file.folder != rows[m.row_no].cause]


def _strip_quoted(key: str) -> str:
    """작은따옴표로 둘러싼 짧은 표기('C' 같은 계열·기기 기호)를 지운 키. OPIS 파일 이름에서 빠진 경우가 있다."""
    return re.sub(r"\s+", " ", re.sub(r"'[^'\s]{1,4}'", " ", key)).strip()


def _match_file(file: ReportFile, candidates: list[MasterRow], shortened: dict[str, str]) -> list[FileMatch]:
    """파일 하나에 맞는 CSV 행들. 같은 제목의 행이 여럿이면(예: 같은 사건의 두 호기) 모두 돌려준다."""
    if file.date is None or file.stem is None:
        return []
    attempts: list[tuple[str, str | None]] = [(file.stem, None)]
    if file.name in shortened:
        orig = parse_report_path(f"{file.folder}/{shortened[file.name]}")
        if orig.stem:
            attempts.append((orig.stem, METHOD_SHORTENED))
    for key_fn, fallback in ((match_key, None), (lambda t: _strip_quoted(match_key(t)), METHOD_QUOTE_STRIPPED)):
        for stem, forced in attempts:
            fkey = key_fn(stem)
            found: list[tuple[int, FileMatch]] = []
            for row in candidates:
                tkey = key_fn(row.title_raw)
                if fkey == tkey:
                    method, part = forced or fallback or METHOD_EXACT, None
                elif fkey.startswith(tkey) and (pm := PART_RE.match(fkey[len(tkey):])):
                    method, part = forced or fallback or METHOD_PART, int(pm.group("part"))
                else:
                    continue
                found.append((len(tkey), FileMatch(file, row.row_no, method, part)))
            if found:
                longest = max(n for n, _ in found)
                return [m for n, m in found if n == longest]
    return []


def build_inventory(rows: list[MasterRow], files: list[ReportFile], shortened: dict[str, str]) -> InventoryResult:
    by_date: dict[str, list[MasterRow]] = {}
    for r in rows:
        by_date.setdefault(r.event_date, []).append(r)
    result = InventoryResult(rows=rows, files=files)
    for f in files:
        found = _match_file(f, by_date.get(f.date or "", []), shortened)
        if found:
            result.matches.extend(found)
        else:
            result.unmatched.append(f)
    return result


def inventory_report(result: InventoryResult, csv_rel: str, reports_rel: str) -> dict:
    by_row = result.files_by_row()
    status_counts = Counter(r.download_status for r in result.rows)
    ext_counts = Counter(f.ext for f in result.files)
    method_counts = Counter(m.method for m in result.matches)
    rows_by_no = {r.row_no: r for r in result.rows}

    def row_ref(r: MasterRow) -> dict:
        return {
            "rowNo": r.row_no,
            "eventDateTime": r.event_datetime_raw,
            "facilityLabel": r.facility_label,
            "title": r.title,
            "downloadStatus": r.download_status,
            "cause": r.cause,
        }

    return {
        "inputs": {"csv": csv_rel, "reportsDir": reports_rel},
        "counts": {
            "csvRows": len(result.rows),
            "csvByDownloadStatus": dict(sorted(status_counts.items())),
            "reportFiles": len(result.files),
            "reportFilesByExt": dict(sorted(ext_counts.items())),
            "matchedFiles": len({m.file.path for m in result.matches}),
            "fileRowLinks": len(result.matches),
            "sharedFiles": len(result.shared_files()),
            "fileRowLinksByMethod": dict(sorted(method_counts.items())),
            "unmatchedFiles": len(result.unmatched),
            "rowsWithFiles": len(by_row),
            "rowsWithMultipleFiles": sum(1 for v in by_row.values() if len(v) > 1),
            "rowsMissingFiles": len(result.rows_missing_files()),
            "rowsUnexpectedFiles": len(result.rows_unexpected_files()),
            "formatMismatches": len(result.format_mismatches()),
            "causeFolderMismatches": len(result.cause_folder_mismatches()),
        },
        "rows": [
            {
                **row_ref(r),
                "files": [
                    {"path": m.file.path, "ext": m.file.ext, "method": m.method, "part": m.part}
                    for m in by_row.get(r.row_no, [])
                ],
            }
            for r in result.rows
        ],
        "rowsMissingFiles": [row_ref(r) for r in result.rows_missing_files()],
        "rowsUnexpectedFiles": [row_ref(r) for r in result.rows_unexpected_files()],
        "unmatchedFiles": [f.path for f in result.unmatched],
        "sharedFiles": [
            {"path": path, "rows": [row_ref(rows_by_no[n]) for n in nos]} for path, nos in result.shared_files().items()
        ],
        "needsReview": [
            {**row_ref(rows_by_no[m.row_no]), "path": m.file.path, "method": m.method}
            for m in sorted(result.matches, key=lambda m: (m.file.path, m.row_no))
            if m.method == METHOD_QUOTE_STRIPPED
        ],
        "formatMismatches": [{**row_ref(r), "path": m.file.path} for r, m in result.format_mismatches()],
        "causeFolderMismatches": [
            {**row_ref(r), "path": m.file.path, "folder": m.file.folder} for r, m in result.cause_folder_mismatches()
        ],
    }


def _md_escape(text: str) -> str:
    return text.replace("|", "\\|")


def inventory_markdown(report: dict) -> str:
    c = report["counts"]
    lines = [
        "# 원천 자료 인벤토리",
        "",
        "`python3 -m scripts.preprocess.cli inventory`가 만든 요약이다(작업 6). 손으로 고치지 않는다.",
        f"전체 결과(사건별 파일 목록)는 `scripts/preprocess/.cache/reports/inventory.json`(커밋 안 함)에 있다.",
        "",
        f"- 정본 CSV: `{report['inputs']['csv']}`",
        f"- 보고서 폴더: `{report['inputs']['reportsDir']}` (별도 저장소 opis-edu-data 링크, `data-src/README.md`)",
        "- 체크섬: `data-src/opis/SHA256SUMS` — 검증: `cd data-src/opis && sha256sum -c SHA256SUMS` 또는 "
        "`python3 -m scripts.preprocess.cli checksums --verify`",
        "",
        "## CSV 상태별 건수",
        "",
        "| 다운로드 완료 여부 | 건수 |",
        "|---|---|",
    ]
    for k, v in c["csvByDownloadStatus"].items():
        lines.append(f"| {k} | {v} |")
    lines += [f"| 합계 | {c['csvRows']} |", "", "## 파일 매칭 결과", "", "| 항목 | 값 |", "|---|---|"]
    ext_text = ", ".join(f"{k} {v}" for k, v in c["reportFilesByExt"].items())
    method_text = ", ".join(f"{k} {v}" for k, v in c["fileRowLinksByMethod"].items())
    lines += [
        f"| 보고서 파일 | {c['reportFiles']} ({ext_text}) |",
        f"| 사건에 맞춘 파일 | {c['matchedFiles']} |",
        f"| 사건–파일 연결 | {c['fileRowLinks']} ({method_text}) |",
        f"| 여러 사건이 같이 쓰는 파일 | {c['sharedFiles']} |",
        f"| 사건에 안 맞는 파일 | {c['unmatchedFiles']} |",
        f"| 파일이 있는 사건 | {c['rowsWithFiles']} |",
        f"| 파일이 2개 이상인 사건 | {c['rowsWithMultipleFiles']} |",
        f"| 원문 있음인데 파일을 못 찾은 사건 | {c['rowsMissingFiles']} |",
        f"| 미등록인데 파일이 있는 사건 | {c['rowsUnexpectedFiles']} |",
        f"| CSV 상태와 파일 형식이 다른 경우 | {c['formatMismatches']} |",
        f"| 폴더(원인)와 CSV 원인이 다른 경우 | {c['causeFolderMismatches']} |",
        "",
        "매칭 방법: `EXACT` = 파일 이름의 제목이 CSV 제목과 같음(HTML 엔터티 디코딩, 파일 이름에 못 쓰는 글자 `/ \\ : * ? \" < > |`는 `_`로 보고 비교), "
        "`PART` = 한 사건의 여러 보고서(`<제목>_<번호>_<문서명>`), `SHORTENED_NAME` = `data-src/README.md`의 이름 줄인 파일 표로 원래 이름을 되살려 맞춤, "
        "`QUOTE_STRIPPED` = CSV 제목의 `'C'` 같은 따옴표 기호를 빼야 같아짐(파일 이름에서 빠진 경우, 검토 권장).",
        "",
    ]

    def section(title: str, items: list[str], empty: str = "없음") -> None:
        lines.extend([f"## {title}", ""])
        lines.extend(items if items else [empty])
        lines.append("")

    section(
        "원문 있음인데 파일을 못 찾은 사건",
        [f"- {r['eventDateTime']} {r['facilityLabel']} — {r['title']} ({r['downloadStatus']})" for r in report["rowsMissingFiles"]],
        "없음(0건)",
    )
    section("사건에 안 맞는 파일", [f"- `{p}`" for p in report["unmatchedFiles"]], "없음(0건)")
    section(
        "규칙으로 맞춘 파일(검토 권장)",
        [f"- {r['eventDateTime']} {r['facilityLabel']} — {r['title']} ↔ `{r['path']}` ({r['method']})" for r in report["needsReview"]],
        "없음(0건)",
    )
    section(
        "여러 사건이 같이 쓰는 파일",
        [
            f"- `{s['path']}` ↔ " + "; ".join(f"{r['eventDateTime']} {r['facilityLabel']}" for r in s["rows"])
            for s in report["sharedFiles"]
        ],
    )
    section(
        "미등록인데 파일이 있는 사건",
        [f"- {r['eventDateTime']} {r['facilityLabel']} — {r['title']}" for r in report["rowsUnexpectedFiles"]],
        "없음(0건)",
    )
    section(
        "CSV 상태와 파일 형식이 다른 경우",
        [f"- {r['eventDateTime']} {r['facilityLabel']} ({r['downloadStatus']}) — `{r['path']}`" for r in report["formatMismatches"]],
        "없음(0건)",
    )
    multi = [r for r in report["rows"] if len(r["files"]) > 1]
    section(
        "파일이 2개 이상인 사건",
        [
            f"- {r['eventDateTime']} {r['facilityLabel']} — {r['title']}: " + ", ".join(f"`{f['path'].rsplit('/', 1)[-1]}`" for f in r["files"])
            for r in multi
        ],
    )
    mism = report["causeFolderMismatches"]
    lines.extend(
        [
            "## 폴더(원인)와 CSV 원인이 다른 경우",
            "",
            "정본 원인 값은 CSV(OPIS) 표기다(도메인 `BR-04`). 폴더는 정리용이다.",
            "",
        ]
    )
    if mism:
        lines += ["| 일자 | 시설 | CSV 원인 | 폴더 | 파일 |", "|---|---|---|---|---|"]
        for r in mism:
            lines.append(
                f"| {r['eventDateTime']} | {r['facilityLabel']} | {r['cause']} | {r['folder']} | `{_md_escape(r['path'].rsplit('/', 1)[-1])}` |"
            )
    else:
        lines.append("없음(0건)")
    lines.append("")
    return "\n".join(lines)


# ---- 체크섬 ----


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def checksum_lines(base: Path, rel_paths: list[str]) -> str:
    """sha256sum 형식(`<hash>  <path>`) 문자열. base 기준 상대 경로, 경로 순 정렬."""
    out = []
    for rel in sorted(rel_paths):
        if "\n" in rel or "\\" in rel:
            raise ValueError(f"체크섬 파일에 쓸 수 없는 경로: {rel!r}")
        out.append(f"{sha256_file(base / rel)}  {rel}")
    return "\n".join(out) + "\n"


def verify_checksums(base: Path, sums_file: Path) -> list[tuple[str, str]]:
    """[(경로, OK|FAILED|MISSING)]. sha256sum -c 와 같은 판정."""
    results = []
    for line in sums_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        target = base / rel
        if not target.is_file():
            results.append((rel, "MISSING"))
        elif sha256_file(target) == digest:
            results.append((rel, "OK"))
        else:
            results.append((rel, "FAILED"))
    return results
