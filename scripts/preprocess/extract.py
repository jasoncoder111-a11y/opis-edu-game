"""CP-05 텍스트 추출(작업 10, PRD CP-05·PQ-04·RSK-03, 도메인 BR-37, docs/3-architecture.md 5.1절).

보고서 PDF → 쪽별 텍스트 캐시(scripts/preprocess/.cache/pages/<incidentId>.json, 커밋 안 함) + 추출 품질 리포트.
- 도구: poppler `pdftotext -layout` 우선, 없거나 실패하면 pypdf (PyMuPDF 는 AGPL 이라 쓰지 않는다)
- 쪽 번호는 PDF 쪽 순서(1부터) 그대로 보존한다
- 품질 판정은 쪽당 글자 수(공백 제외)와 한글 비율로 한다. 스캔본·깨진 글꼴은 시나리오 후보에서 뺀다(PQ-04 기본값)
- HWP 는 추출하지 않고 "추출 안 함"으로 목록만 남긴다(BR-37)
출력은 결정적이다(정렬, 실행 시각 없음). 도구 버전만 환경에 따라 달라진다.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

TOOL_PDFTOTEXT = "pdftotext"
TOOL_PYPDF = "pypdf"
TOOLS = ("auto", TOOL_PDFTOTEXT, TOOL_PYPDF)

# 품질 기준 [기본값 적용, 변경 가능]
TEXT_PAGE_MIN_CHARS = 50  # 공백을 뺀 글자가 이보다 적으면 "글자 없는 쪽"(스캔 이미지·빈 쪽)
READABLE_HANGUL_RATIO = 0.2  # 글자 있는 쪽 중 한글 비율이 이보다 낮으면 글꼴 인코딩이 깨진 쪽으로 본다
OK_READABLE_PAGE_RATIO = 0.5  # 읽을 수 있는 쪽이 전체의 이 비율 이상이면 OK

Q_OK = "OK"  # 텍스트로 쓸 수 있음
Q_LOW_TEXT = "LOW_TEXT"  # 일부 쪽만 읽힘(부분 스캔본)
Q_GARBLED = "GARBLED"  # 글자는 나오지만 한글이 깨짐(글꼴 인코딩 문제)
Q_SCANNED = "SCANNED"  # 텍스트 층이 없음(스캔본 의심)
Q_FAILED = "FAILED"  # 추출 오류·쪽 없음
QUALITIES = (Q_OK, Q_LOW_TEXT, Q_GARBLED, Q_SCANNED, Q_FAILED)
HWP_STATUS = "추출 안 함"

_WS = re.compile(r"\s")
_HANGUL = re.compile(r"[가-힣]")


class ExtractToolError(RuntimeError):
    """쓸 수 있는 추출 도구가 없을 때."""


# ---- 도구 ----


def find_pdftotext() -> str | None:
    return shutil.which("pdftotext")


def pypdf_available() -> bool:
    try:
        import pypdf  # noqa: F401
    except ImportError:
        return False
    return True


def tool_versions(pdftotext_exe: str | None) -> dict:
    out: dict = {}
    if pdftotext_exe:
        proc = subprocess.run([pdftotext_exe, "-v"], capture_output=True, text=True)
        first = (proc.stderr or proc.stdout).strip().splitlines()
        out[TOOL_PDFTOTEXT] = first[0] if first else "unknown"
    if pypdf_available():
        import pypdf

        out[TOOL_PYPDF] = f"pypdf {pypdf.__version__}"
    return out


def resolve_tool(prefer: str = "auto") -> tuple[str, str | None]:
    """(쓸 도구, pdftotext 경로). auto 는 pdftotext 가 있으면 그것, 없으면 pypdf."""
    if prefer not in TOOLS:
        raise ExtractToolError(f"알 수 없는 도구: {prefer}")
    exe = find_pdftotext()
    if prefer in ("auto", TOOL_PDFTOTEXT) and exe:
        return TOOL_PDFTOTEXT, exe
    if prefer == TOOL_PDFTOTEXT:
        raise ExtractToolError("pdftotext 가 없습니다. poppler 를 설치하거나 --tool pypdf 를 씁니다.")
    if pypdf_available():
        return TOOL_PYPDF, None
    raise ExtractToolError(
        "PDF 추출 도구가 없습니다. poppler(pdftotext)를 설치하거나 "
        "python3 -m pip install -r scripts/preprocess/requirements.txt 로 pypdf 를 설치합니다."
    )


def extract_pdftotext(path: Path, exe: str) -> list[str]:
    """`pdftotext -layout` 결과를 쪽 구분 문자(\\f)로 나눈다. 쪽마다 \\f 가 하나씩 붙는다."""
    proc = subprocess.run(
        [exe, "-layout", "-enc", "UTF-8", str(path), "-"], capture_output=True, timeout=300, check=True
    )
    text = proc.stdout.decode("utf-8", errors="replace")
    pages = text.split("\f")
    if pages and pages[-1].strip() == "":
        pages = pages[:-1]
    return pages


def extract_pypdf(path: Path) -> list[str]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    return [(page.extract_text() or "") for page in reader.pages]


@dataclass
class Extraction:
    tool: str
    pages: list[str]
    error: str | None = None
    fallback_from: str | None = None


def extract_pdf(path: Path, tool: str, exe: str | None) -> Extraction:
    """한 파일 추출. pdftotext 가 실패하면 pypdf 로 한 번 더 시도한다."""
    first_error = None
    if tool == TOOL_PDFTOTEXT:
        try:
            return Extraction(TOOL_PDFTOTEXT, extract_pdftotext(path, exe or "pdftotext"))
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as exc:
            first_error = f"pdftotext: {type(exc).__name__}"
            if not pypdf_available():
                return Extraction(TOOL_PDFTOTEXT, [], first_error)
    try:
        ext = Extraction(TOOL_PYPDF, extract_pypdf(path))
    except Exception as exc:  # pypdf 는 손상 파일에서 여러 종류의 예외를 낸다
        msg = f"pypdf: {type(exc).__name__}"
        return Extraction(TOOL_PYPDF, [], f"{first_error}; {msg}" if first_error else msg, TOOL_PDFTOTEXT if first_error else None)
    if first_error:
        ext.fallback_from = TOOL_PDFTOTEXT
    return ext


# ---- 품질 ----


def page_stats(text: str) -> dict:
    chars = len(_WS.sub("", text))
    hangul = len(_HANGUL.findall(text))
    has_text = chars >= TEXT_PAGE_MIN_CHARS
    readable = has_text and hangul / chars >= READABLE_HANGUL_RATIO
    return {"chars": chars, "hangul": hangul, "hasText": has_text, "readable": readable}


def classify(pages: list[str], error: str | None = None) -> tuple[str, list[dict]]:
    stats = [page_stats(t) for t in pages]
    if error or not pages:
        return Q_FAILED, stats
    text_pages = sum(1 for s in stats if s["hasText"])
    readable = sum(1 for s in stats if s["readable"])
    if text_pages == 0:
        return Q_SCANNED, stats
    if readable == 0:
        return Q_GARBLED, stats
    if readable / len(pages) < OK_READABLE_PAGE_RATIO:
        return Q_LOW_TEXT, stats
    return Q_OK, stats


# ---- 실행 ----


@dataclass
class ReportDoc:
    rel_path: str  # reports/ 기준(인벤토리 표기)
    ext: str
    incident_ids: list[str]


def collect_documents(matches, row_ids: dict[int, str]) -> list[ReportDoc]:
    """인벤토리 매칭(FileMatch 목록) → 파일별 사건 ID 목록."""
    by_path: dict[str, tuple[str, set[str]]] = {}
    for m in matches:
        ext, ids = by_path.setdefault(m.file.path, (m.file.ext, set()))
        ids.add(row_ids[m.row_no])
    return [ReportDoc(p, ext, sorted(ids)) for p, (ext, ids) in sorted(by_path.items())]


def file_record(doc: ReportDoc, repo_rel: str, ext: Extraction) -> dict:
    quality, stats = classify(ext.pages, ext.error)
    chars = [s["chars"] for s in stats]
    rec = {
        "path": repo_rel,
        "format": "pdf",
        "incidentIds": doc.incident_ids,
        "tool": ext.tool,
        "pageCount": len(ext.pages),
        "charsPerPage": chars,
        "meanCharsPerPage": round(sum(chars) / len(chars), 1) if chars else 0,
        "textPages": sum(1 for s in stats if s["hasText"]),
        "readablePages": [i for i, s in enumerate(stats, 1) if s["readable"]],
        "quality": quality,
        "scannedSuspected": quality == Q_SCANNED,
    }
    if ext.error:
        rec["error"] = ext.error
    if ext.fallback_from:
        rec["fallbackFrom"] = ext.fallback_from
    return rec


def run_extract(paths, docs: list[ReportDoc], prefer: str = "auto", jobs: int = 4) -> dict:
    """PDF 를 추출해 쪽별 캐시를 쓰고 품질 리포트(dict)를 돌려준다."""
    from scripts.preprocess.jsonio import write_json

    tool, exe = resolve_tool(prefer)
    pdfs = [d for d in docs if d.ext == ".pdf"]
    hwps = [d for d in docs if d.ext == ".hwp"]

    def work(doc: ReportDoc) -> Extraction:
        return extract_pdf(paths.reports_dir / doc.rel_path, tool, exe)

    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        results = list(pool.map(work, pdfs))

    files = []
    by_incident: dict[str, list[dict]] = {}
    for doc, ext in zip(pdfs, results):
        repo_rel = paths.rel(paths.reports_dir / doc.rel_path)
        rec = file_record(doc, repo_rel, ext)
        files.append(rec)
        cached = {
            "path": repo_rel,
            "format": "pdf",
            "tool": rec["tool"],
            "quality": rec["quality"],
            "pageCount": rec["pageCount"],
            "pages": [{"page": i, "text": t} for i, t in enumerate(ext.pages, 1)],
        }
        for iid in doc.incident_ids:
            by_incident.setdefault(iid, []).append(cached)

    pages_dir = paths.cache_dir / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)
    keep = set()
    for iid, documents in sorted(by_incident.items()):
        name = f"{iid}.json"
        keep.add(name)
        write_json(pages_dir / name, {"incidentId": iid, "documents": sorted(documents, key=lambda d: d["path"])})
    for stale in pages_dir.glob("*.json"):
        if stale.name not in keep:
            stale.unlink()

    hwp_list = [
        {"path": paths.rel(paths.reports_dir / d.rel_path), "format": "hwp", "incidentIds": d.incident_ids, "status": HWP_STATUS}
        for d in hwps
    ]
    incidents = []
    all_ids = sorted({i for d in docs for i in d.incident_ids})
    for iid in all_ids:
        docs_for = by_incident.get(iid, [])
        qualities = sorted({d["quality"] for d in docs_for}, key=QUALITIES.index)
        incidents.append(
            {
                "incidentId": iid,
                "pdfDocuments": len(docs_for),
                "hwpDocuments": sum(1 for h in hwp_list if iid in h["incidentIds"]),
                "bestQuality": qualities[0] if qualities else None,
                "textUsable": Q_OK in qualities,  # PQ-04: OK 문서가 하나 이상일 때만 시나리오 후보
            }
        )
    counts = {q: sum(1 for f in files if f["quality"] == q) for q in QUALITIES}
    return {
        "tool": {"selected": tool, "versions": tool_versions(exe)},
        "thresholds": {
            "textPageMinChars": TEXT_PAGE_MIN_CHARS,
            "readableHangulRatio": READABLE_HANGUL_RATIO,
            "okReadablePageRatio": OK_READABLE_PAGE_RATIO,
        },
        "counts": {
            "pdfFiles": len(files),
            "byQuality": counts,
            "byTool": {t: sum(1 for f in files if f["tool"] == t) for t in (TOOL_PDFTOTEXT, TOOL_PYPDF)},
            "hwpSkipped": len(hwp_list),
            "incidentsWithDocuments": len(all_ids),
            "incidentsTextUsable": sum(1 for i in incidents if i["textUsable"]),
            "pages": sum(f["pageCount"] for f in files),
        },
        "files": files,
        "hwpSkipped": hwp_list,
        "incidents": incidents,
    }


def text_usable_ids(report: dict) -> set[str]:
    """시나리오 후보가 될 수 있는(OK 품질 PDF 가 있는) 사건 ID."""
    return {i["incidentId"] for i in report.get("incidents", []) if i["textUsable"]}


def load_pages(cache_dir: Path, incident_id: str) -> dict | None:
    import json

    p = cache_dir / "pages" / f"{incident_id}.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def extraction_markdown(report: dict) -> str:
    c = report["counts"]
    q = c["byQuality"]
    t = report["thresholds"]
    lines = [
        "# 보고서 텍스트 추출 품질 (CP-05)",
        "",
        "`python3 -m scripts.preprocess.cli extract`가 만든 요약이다(작업 10). 손으로 고치지 않는다.",
        "쪽별 텍스트와 파일별 전체 결과(쪽 수·쪽당 글자 수·도구·스캔본 의심)는 `scripts/preprocess/.cache/`(커밋 안 함)에 있다.",
        "",
        f"- 추출 도구: {report['tool']['selected']} (" + ", ".join(sorted(report["tool"]["versions"].values())) + ")",
        f"- 판정 기준: 공백 뺀 글자 {t['textPageMinChars']}자 미만 쪽 = 글자 없음, 한글 비율 {t['readableHangulRatio']} 미만 쪽 = 깨짐, "
        f"읽히는 쪽 {int(t['okReadablePageRatio'] * 100)}% 이상 = OK [기본값 적용, 변경 가능]",
        "- OK 가 아닌 문서만 있는 사건은 시나리오 후보에서 뺀다(PRD `PQ-04` 기본값). OCR 은 Next",
        "",
        "## 건수",
        "",
        "| 항목 | 값 |",
        "|---|---|",
        f"| PDF 파일 | {c['pdfFiles']} (쪽 {c['pages']}) |",
        f"| OK | {q[Q_OK]} |",
        f"| LOW_TEXT (일부 쪽만 읽힘) | {q[Q_LOW_TEXT]} |",
        f"| GARBLED (한글 깨짐) | {q[Q_GARBLED]} |",
        f"| SCANNED (텍스트 없음, 스캔본 의심) | {q[Q_SCANNED]} |",
        f"| FAILED (추출 실패) | {q[Q_FAILED]} |",
        f"| HWP (추출 안 함, BR-37) | {c['hwpSkipped']} |",
        f"| 보고서가 있는 사건 | {c['incidentsWithDocuments']} |",
        f"| 텍스트를 쓸 수 있는 사건(OK 문서 있음) | {c['incidentsTextUsable']} |",
        "",
        "## HWP (추출 안 함)",
        "",
    ]
    lines += [f"- `{h['path']}` — {', '.join(h['incidentIds'])}" for h in report["hwpSkipped"]] or ["없음"]
    lines += ["", "## OK 가 아닌 PDF", "", "| 품질 | 쪽 | 글자 있는 쪽 | 파일 |", "|---|---|---|---|"]
    bad = [f for f in report["files"] if f["quality"] != Q_OK]
    for f in sorted(bad, key=lambda f: (QUALITIES.index(f["quality"]), f["path"])):
        name = f["path"].split("/", 3)[-1].replace("|", "\\|")
        lines.append(f"| {f['quality']} | {f['pageCount']} | {f['textPages']} | `{name}` |")
    if not bad:
        lines.append("| - | - | - | 없음 |")
    lines.append("")
    return "\n".join(lines)
