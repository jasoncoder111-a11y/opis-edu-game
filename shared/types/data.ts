// public/data/*.json 대응 타입(docs/3-architecture.md 4.2절).
// 스키마와 필드가 같은지는 tests/contract/types.test.ts 가 shared/types/fieldSpecs.ts 로 확인한다.
import type {
  AttributeCode,
  CauseCategory,
  Evidence,
  GameTier,
  Grade,
  OperatingStatus,
  PlantStateAtEvent,
  PlayerPerspective,
  PracticeTag,
  PrincipleCode,
  ReactorType,
  SourceRef,
  SystemSide,
  TripType,
  VersionedFile,
} from "./common";

// ---- manifest.json (ENT-17) ----
export interface ManifestCounts {
  incidents: number;
  scenarios: number;
  lessons: number;
  glossary: number;
}
export interface ManifestFileEntry {
  path: string;
  sha256: string;
  bytes: number;
}
export interface ManifestSource {
  label: string;
  url: string;
}
export interface DatasetManifest extends VersionedFile {
  builtAt: string;
  sourceSnapshotDate: string;
  masterSetId: "opis_30yrs_list.csv";
  counts: ManifestCounts;
  excludedIncidentIds: string[];
  files: ManifestFileEntry[];
  sources: ManifestSource[];
}

// ---- incidents.json (ENT-03) ----
export interface Incident {
  incidentId: string;
  eventDateTime: string;
  facilityLabel: string;
  unitIds: string[];
  isMultiUnit: boolean;
  plantStateAtEvent: PlantStateAtEvent;
  title: string;
  reactorPowerPct: number | null;
  generatorOutputMWe: number | null;
  systemSide: SystemSide;
  causeCategory: CauseCategory;
  tripType: TripType;
  grade: Grade;
  status: "CONFIRMED" | "UNDER_INVESTIGATION";
  sourceRef: SourceRef;
  hasSourceDocument: boolean;
  sourceDocumentFormat: "pdf" | "hwp" | null;
  scenarioId?: string;
}
export interface IncidentsFile extends VersionedFile {
  incidents: Incident[];
}

// ---- plants.json (ENT-01, ENT-02) ----
export interface AliasEvidence {
  kind: "OPIS_LIST_ROW" | "REPORT_PAGE" | "PUBLIC_URL";
  url?: string;
  eventDate?: string;
  facilityLabel?: string;
  title?: string;
  file?: string;
  page?: number;
  quote?: string;
  note?: string;
}
export interface PlantAlias {
  aliasKo: string;
  evidence: AliasEvidence;
}
export interface PlantsSource {
  label: string;
  url: string;
  verifiedAt: string;
}
export interface Site {
  siteId: string;
  nameKo: string;
  nameEn: string;
  aliases: PlantAlias[];
}
export interface Unit {
  unitId: string;
  siteId: string;
  unitNo: number;
  nameKo: string;
  nameEn: string;
  reactorType: ReactorType;
  grossMWe: number | null;
  netMWe: number | null;
  supplier: string | null;
  constructionStart: string;
  commercialOperation: string | null;
  shutdownDate: string | null;
  operatingStatus: OperatingStatus;
  verifiedAt: string;
  aliases: PlantAlias[];
}
export interface PlantsFile extends VersionedFile {
  source: PlantsSource;
  sites: Site[];
  units: Unit[];
}

// ---- principles.json (ENT-07, ENT-18) ----
export interface SafetyCulturePrinciple {
  principleCode: PrincipleCode;
  principleNo: number;
  statementKo: string;
  labelEn: string;
  attributeCodes: AttributeCode[];
}
export interface SafetyCultureAttribute {
  attributeCode: AttributeCode;
  principleCode: PrincipleCode;
  labelKo: string;
  statementKo: string;
  gameTier: GameTier;
}
export interface PrinciplesFile extends VersionedFile {
  source: "사용자 제공 한수원 모델 (2026-12-16), INPO 12-012 기반";
  principles: SafetyCulturePrinciple[];
  attributes: SafetyCultureAttribute[];
}

// ---- scenarios/index.json (ENT-10 일부) ----
export interface ScenarioIndexEntry {
  scenarioId: string;
  incidentId: string;
  titleKo: string;
  difficulty: number;
  role: PlayerPerspective;
  principleCodes: PrincipleCode[];
  estMinutes: number;
  courseIds: string[];
}
export interface ScenariosIndexFile extends VersionedFile {
  scenarios: ScenarioIndexEntry[];
}

// ---- scenarios/<scenarioId>.json (ENT-10~12, ENT-22, ENT-23, ENT-08) ----
export interface Fact {
  textKo: string;
  evidence: Evidence;
}
export interface Briefing {
  facilityLabel: string;
  unitIds: string[];
  eventDateTime: string;
  plantStateAtEvent: PlantStateAtEvent;
  reactorPowerPct: number | null;
  systemSide: SystemSide;
}
export interface TimelineCard {
  cardId: string;
  textKo: string;
  evidence: Evidence;
  glossaryIds: string[];
}
export interface AttributeEffect {
  attributeCode: AttributeCode;
  delta: number;
}
export interface Choice {
  choiceId: string;
  textKo: string;
  isFictional: boolean;
  attributeEffects: AttributeEffect[];
  practiceTags: PracticeTag[];
  feedbackKo: string;
}
export interface DecisionPoint {
  decisionPointId: string;
  promptKo: string;
  contextFacts: Fact[];
  choices: Choice[];
}
export interface BreakpointKey {
  validCardIds: string[];
  validPrincipleCodes: PrincipleCode[];
  validAttributeCodes: AttributeCode[];
  explanationKo: string;
  evidence: Evidence[];
}
export interface RealityReveal {
  summaryKo: Fact[];
  causeCategory: CauseCategory;
  tripType: TripType;
  grade: Grade;
  sourceRef: SourceRef;
}
export interface IncidentPrincipleLink {
  principleCode: PrincipleCode;
  attributeCode: AttributeCode;
  rationaleKo: string;
  evidence: Evidence;
}
export interface ReviewSummary {
  selfCheckedAt: string;
  crossCheckedAt: string;
}
/** 전조 블록(타일 매칭 퍼즐, 선택). 근거가 있는 사실 문장 + 요구 코드(원칙 "PA" 또는 속성 "PA1") + hp */
export interface PrecursorBlock {
  blockId: string;
  textKo: string;
  evidence: Evidence;
  requiredCode: PrincipleCode | AttributeCode;
  hp: number;
}
export interface Scenario extends VersionedFile {
  scenarioId: string;
  incidentId: string;
  titleKo: string;
  difficulty: number;
  role: PlayerPerspective;
  briefing: Briefing;
  timeline: TimelineCard[];
  decisionPoints: DecisionPoint[];
  breakpoint: BreakpointKey;
  reveal: RealityReveal;
  links: IncidentPrincipleLink[];
  lessonIds: string[];
  reviewSummary: ReviewSummary;
  precursorBlocks?: PrecursorBlock[];
}

// ---- lessons.json (ENT-09) ----
export interface Lesson {
  lessonId: string;
  scenarioId: string;
  incidentId: string;
  principleCodes: PrincipleCode[];
  attributeCodes: AttributeCode[];
  titleKo: string;
  textKo: string;
  evidenceRefs: Evidence[];
}
export interface LessonsFile extends VersionedFile {
  lessons: Lesson[];
}

// ---- glossary.json (ENT-24) ----
export interface GlossarySource {
  scenarioId?: string;
  page?: number;
  url?: string;
}
export interface GlossaryTerm {
  id: string;
  termKo: string;
  definitionKo: string;
  sourceKind: "REPORT_QUOTE" | "GENERAL";
  source: GlossarySource;
}
export interface GlossaryFile extends VersionedFile {
  terms: GlossaryTerm[];
}

// ---- courses.json (ENT-25) ----
export interface Course {
  id: string;
  titleKo: string;
  descriptionKo: string;
  scenarioIds: string[];
  unlockRule: "SEQUENTIAL";
}
export interface CoursesFile extends VersionedFile {
  courses: Course[];
}
