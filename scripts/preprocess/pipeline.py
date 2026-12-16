"""CP-01~CP-03 공통 입력 묶음. build·extract·verify·release 가 같은 방식으로 사건·호기·원칙을 만든다."""

from __future__ import annotations

from dataclasses import dataclass, field

from scripts.preprocess.opiscsv import MasterRow
from scripts.preprocess.paths import Paths


class PipelineError(RuntimeError):
    """단계 검사 실패(허용값 밖, 매칭 실패, 근거 없음, 스키마 위반)."""


@dataclass
class Base:
    principles_doc: dict
    plants_doc: dict
    rows: list[MasterRow]
    incidents: list[dict]  # 제외 반영 전 전체(CP-01)
    row_ids: dict[int, str] = field(default_factory=dict)  # CSV 행 번호 → incidentId
    registry: object = None

    def incident_by_id(self) -> dict[str, dict]:
        return {i["incidentId"]: i for i in self.incidents}


def load_base(paths: Paths) -> Base:
    from scripts.preprocess import normalize as nz
    from scripts.preprocess import plants as pl
    from scripts.preprocess import principles as pr
    from scripts.preprocess import schemas
    from scripts.preprocess.opiscsv import CsvFormatError, read_master_rows

    try:
        principles_doc = pr.build_principles(paths.principles_ref, paths.game_tiers_yaml)
        schemas.validate("principles", principles_doc)
        rows = read_master_rows(paths.incidents_csv)
        registry = pl.load_registry(paths.plants_csv, paths.aliases_yaml, rows)
        row_ids: dict[int, str] = {}
        incidents = nz.normalize_rows(rows, registry.resolver(), row_ids)
        plants_doc = registry.document()
        schemas.validate("plants", plants_doc)
        schemas.validate("incidents", nz.incidents_document(incidents))
    except (CsvFormatError, pr.PrinciplesError, pl.PlantsError, nz.NormalizeError, schemas.SchemaValidationError) as exc:
        raise PipelineError(str(exc)) from exc
    return Base(principles_doc, plants_doc, rows, incidents, row_ids, registry)
