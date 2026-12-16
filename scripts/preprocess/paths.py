"""저장소 안의 입력·출력 경로를 한곳에 모은다.

테스트는 Paths(root=tmp_path) 로 가짜 저장소를 만들어 실제 data-src/ 나 별도 저장소의 보고서에 의존하지 않는다.
경로는 항상 저장소 기준 상대 경로로 기록하고, 사용자 PC 의 절대경로는 출력에 남기지 않는다(BR-32).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

# 데이터셋 버전(docs/3-architecture.md 4.1절). 같은 입력이면 같은 출력이 나오도록 실행 날짜가 아니라 고정값을 쓴다.
# 릴리스 빌드(CP-09, 작업 13)에서 manifest 와 함께 관리한다.
CONTENT_VERSION = "2026.12.16-1"
SCHEMA_VERSION = 1
# 원천 자료 스냅샷 날짜(manifest.sourceSnapshotDate). 정본 CSV 를 내려받은 날짜는 기록이 없어(data-src/README.md),
# 저장소로 복사해 고정한 날짜를 쓴다 [기본값 적용, 변경 가능]
SOURCE_SNAPSHOT_DATE = "2026-12-16"

OPIS_LIST_URL = "https://opis.kins.re.kr/accident/SearchAccidentFailPresent.do"
OPIS_OPERATION_URL = "https://opis.kins.re.kr/operation/SearchNationNuclearOperationPresent.do"


@dataclass(frozen=True)
class Paths:
    root: Path

    @classmethod
    def default(cls) -> "Paths":
        return cls(REPO_ROOT)

    # 입력
    @property
    def opis_dir(self) -> Path:
        return self.root / "data-src" / "opis"

    @property
    def incidents_csv(self) -> Path:
        return self.opis_dir / "opis_30yrs_list.csv"

    @property
    def plants_csv(self) -> Path:
        return self.opis_dir / "plants_opis_2026-12-16.csv"

    @property
    def reports_dir(self) -> Path:
        return self.opis_dir / "reports"

    @property
    def checksums_file(self) -> Path:
        return self.opis_dir / "SHA256SUMS"

    @property
    def inventory_md(self) -> Path:
        return self.opis_dir / "INVENTORY.md"

    @property
    def content_dir(self) -> Path:
        return self.root / "content"

    @property
    def aliases_yaml(self) -> Path:
        return self.content_dir / "aliases.yaml"

    @property
    def game_tiers_yaml(self) -> Path:
        return self.content_dir / "game-tiers.yaml"

    @property
    def principles_ref(self) -> Path:
        return self.root / "docs" / "ref-khnp-safety-culture-model.md"

    @property
    def domain_doc(self) -> Path:
        return self.root / "docs" / "1-domain-definition.md"

    @property
    def exclusions_yaml(self) -> Path:
        return self.content_dir / "exclusions.yaml"

    @property
    def scenarios_dir(self) -> Path:
        return self.content_dir / "scenarios"

    @property
    def reviews_dir(self) -> Path:
        return self.content_dir / "reviews"

    @property
    def glossary_yaml(self) -> Path:
        return self.content_dir / "glossary.yaml"

    @property
    def courses_yaml(self) -> Path:
        return self.content_dir / "courses.yaml"

    @property
    def extraction_md(self) -> Path:
        return self.opis_dir / "EXTRACTION.md"

    @property
    def fatality_scan_md(self) -> Path:
        return self.opis_dir / "FATALITY_SCAN.md"

    @property
    def data_src_readme(self) -> Path:
        return self.root / "data-src" / "README.md"

    @property
    def schemas_dir(self) -> Path:
        return self.root / "shared" / "schemas"

    # 출력
    @property
    def public_data(self) -> Path:
        return self.root / "public" / "data"

    @property
    def cache_dir(self) -> Path:
        return self.root / "scripts" / "preprocess" / ".cache"

    @property
    def cache_reports(self) -> Path:
        return self.cache_dir / "reports"

    @property
    def incidents_draft(self) -> Path:
        return self.cache_dir / "incidents.draft.json"

    @property
    def pages_dir(self) -> Path:
        return self.cache_dir / "pages"

    @property
    def extract_report(self) -> Path:
        return self.cache_reports / "extract.json"

    @property
    def fatality_report(self) -> Path:
        return self.cache_reports / "fatality-scan.json"

    @property
    def release_staging(self) -> Path:
        return self.cache_dir / "release"

    @property
    def release_report(self) -> Path:
        return self.cache_reports / "release.json"

    def rel(self, path: Path) -> str:
        """저장소 기준 상대 경로(POSIX 표기)."""
        if not path.is_absolute():
            return path.as_posix()
        # 심볼릭 링크(data-src/opis/reports → 별도 저장소)를 따라가지 않고 글자 그대로 상대 경로를 만든다
        return Path(os.path.abspath(path)).relative_to(Path(os.path.abspath(self.root))).as_posix()
