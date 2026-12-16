// TS 타입 ⇔ JSON Schema 일치 확인용 필드 명세.
//
// FieldSpec<T> 는 T 의 모든 키를 "required" | "optional" 로 적게 강제한다.
// - 타입에 필드를 더했는데 여기 안 적으면 → tsc(npm run lint) 실패
// - 여기 적힌 필드가 스키마 properties/required 와 다르면 → tests/contract/types.test.ts 실패
// 그래서 스키마나 타입 어느 한쪽만 바꾸면 테스트가 깨진다(작업 5 완료 조건).
import type { AudioCueEntry, AudioManifest, AudioReview } from "./audio";
import type { Evidence, SourceRef } from "./common";
import type {
  AliasEvidence,
  AttributeEffect,
  BreakpointKey,
  Briefing,
  Choice,
  Course,
  CoursesFile,
  DatasetManifest,
  DecisionPoint,
  Fact,
  GlossaryFile,
  GlossarySource,
  GlossaryTerm,
  Incident,
  IncidentPrincipleLink,
  IncidentsFile,
  Lesson,
  LessonsFile,
  ManifestCounts,
  ManifestFileEntry,
  ManifestSource,
  PrecursorBlock,
  PlantAlias,
  PlantsFile,
  PlantsSource,
  PrinciplesFile,
  RealityReveal,
  ReviewSummary,
  SafetyCultureAttribute,
  SafetyCulturePrinciple,
  Scenario,
  ScenarioIndexEntry,
  ScenariosIndexFile,
  Site,
  TimelineCard,
  Unit,
} from "./data";

export type FieldSpec<T> = { [K in keyof T]-?: {} extends Pick<T, K> ? "optional" : "required" };

export interface FieldSpecEntry {
  /** shared/schemas/<schema>.schema.json */
  schema: string;
  /** 스키마 안 객체 노드의 JSON Pointer */
  pointer: string;
  /** TS 타입 이름(보고용) */
  type: string;
  fields: Record<string, "required" | "optional">;
}

function spec<T>(schema: string, pointer: string, type: string, fields: FieldSpec<T>): FieldSpecEntry {
  return { schema, pointer, type, fields: fields as Record<string, "required" | "optional"> };
}

const R = "required" as const;
const O = "optional" as const;

const evidenceFields: FieldSpec<Evidence> = { page: R, quote: R };
const sourceRefFields: FieldSpec<SourceRef> = { listUrl: R, eventDate: R, facilityLabel: R, title: R, detailPopupId: O };
const factFields: FieldSpec<Fact> = { textKo: R, evidence: R };
const aliasFields: FieldSpec<PlantAlias> = { aliasKo: R, evidence: R };

export const FIELD_SPECS: FieldSpecEntry[] = [
  // manifest
  spec<DatasetManifest>("manifest", "", "DatasetManifest", {
    schemaVersion: R, contentVersion: R, builtAt: R, sourceSnapshotDate: R, masterSetId: R, counts: R,
    excludedIncidentIds: R, files: R, sources: R,
  }),
  spec<ManifestCounts>("manifest", "/properties/counts", "ManifestCounts", { incidents: R, scenarios: R, lessons: R, glossary: R }),
  spec<ManifestFileEntry>("manifest", "/properties/files/items", "ManifestFileEntry", { path: R, sha256: R, bytes: R }),
  spec<ManifestSource>("manifest", "/properties/sources/items", "ManifestSource", { label: R, url: R }),

  // incidents
  spec<IncidentsFile>("incidents", "", "IncidentsFile", { schemaVersion: R, contentVersion: R, incidents: R }),
  spec<Incident>("incidents", "/properties/incidents/items", "Incident", {
    incidentId: R, eventDateTime: R, facilityLabel: R, unitIds: R, isMultiUnit: R, plantStateAtEvent: R, title: R,
    reactorPowerPct: R, generatorOutputMWe: R, systemSide: R, causeCategory: R, tripType: R, grade: R, status: R,
    sourceRef: R, hasSourceDocument: R, sourceDocumentFormat: R, scenarioId: O,
  }),
  spec<SourceRef>("incidents", "/properties/incidents/items/properties/sourceRef", "SourceRef", sourceRefFields),

  // plants
  spec<PlantsFile>("plants", "", "PlantsFile", { schemaVersion: R, contentVersion: R, source: R, sites: R, units: R }),
  spec<PlantsSource>("plants", "/properties/source", "PlantsSource", { label: R, url: R, verifiedAt: R }),
  spec<Site>("plants", "/properties/sites/items", "Site", { siteId: R, nameKo: R, nameEn: R, aliases: R }),
  spec<Unit>("plants", "/properties/units/items", "Unit", {
    unitId: R, siteId: R, unitNo: R, nameKo: R, nameEn: R, reactorType: R, grossMWe: R, netMWe: R, supplier: R,
    constructionStart: R, commercialOperation: R, shutdownDate: R, operatingStatus: R, verifiedAt: R, aliases: R,
  }),
  spec<PlantAlias>("plants", "/definitions/alias", "PlantAlias", aliasFields),
  spec<AliasEvidence>("plants", "/definitions/evidence", "AliasEvidence", {
    kind: R, url: O, eventDate: O, facilityLabel: O, title: O, file: O, page: O, quote: O, note: O,
  }),

  // principles
  spec<PrinciplesFile>("principles", "", "PrinciplesFile", {
    schemaVersion: R, contentVersion: R, source: R, principles: R, attributes: R,
  }),
  spec<SafetyCulturePrinciple>("principles", "/properties/principles/items", "SafetyCulturePrinciple", {
    principleCode: R, principleNo: R, statementKo: R, labelEn: R, attributeCodes: R,
  }),
  spec<SafetyCultureAttribute>("principles", "/properties/attributes/items", "SafetyCultureAttribute", {
    attributeCode: R, principleCode: R, labelKo: R, statementKo: R, gameTier: R,
  }),

  // scenarios/index
  spec<ScenariosIndexFile>("scenarios-index", "", "ScenariosIndexFile", { schemaVersion: R, contentVersion: R, scenarios: R }),
  spec<ScenarioIndexEntry>("scenarios-index", "/properties/scenarios/items", "ScenarioIndexEntry", {
    scenarioId: R, incidentId: R, titleKo: R, difficulty: R, role: R, principleCodes: R, estMinutes: R, courseIds: R,
  }),

  // scenario
  spec<Scenario>("scenario", "", "Scenario", {
    schemaVersion: R, contentVersion: R, scenarioId: R, incidentId: R, titleKo: R, difficulty: R, role: R, briefing: R,
    timeline: R, decisionPoints: R, breakpoint: R, reveal: R, links: R, lessonIds: R, reviewSummary: R, precursorBlocks: O,
  }),
  spec<Evidence>("scenario", "/definitions/evidence", "Evidence", evidenceFields),
  spec<Fact>("scenario", "/definitions/fact", "Fact", factFields),
  spec<SourceRef>("scenario", "/definitions/sourceRef", "SourceRef", sourceRefFields),
  spec<Briefing>("scenario", "/properties/briefing", "Briefing", {
    facilityLabel: R, unitIds: R, eventDateTime: R, plantStateAtEvent: R, reactorPowerPct: R, systemSide: R,
  }),
  spec<TimelineCard>("scenario", "/properties/timeline/items", "TimelineCard", { cardId: R, textKo: R, evidence: R, glossaryIds: R }),
  spec<DecisionPoint>("scenario", "/properties/decisionPoints/items", "DecisionPoint", {
    decisionPointId: R, promptKo: R, contextFacts: R, choices: R,
  }),
  spec<Choice>("scenario", "/properties/decisionPoints/items/properties/choices/items", "Choice", {
    choiceId: R, textKo: R, isFictional: R, attributeEffects: R, practiceTags: R, feedbackKo: R,
  }),
  spec<AttributeEffect>(
    "scenario",
    "/properties/decisionPoints/items/properties/choices/items/properties/attributeEffects/items",
    "AttributeEffect",
    { attributeCode: R, delta: R },
  ),
  spec<BreakpointKey>("scenario", "/properties/breakpoint", "BreakpointKey", {
    validCardIds: R, validPrincipleCodes: R, validAttributeCodes: R, explanationKo: R, evidence: R,
  }),
  spec<RealityReveal>("scenario", "/properties/reveal", "RealityReveal", {
    summaryKo: R, causeCategory: R, tripType: R, grade: R, sourceRef: R,
  }),
  spec<IncidentPrincipleLink>("scenario", "/properties/links/items", "IncidentPrincipleLink", {
    principleCode: R, attributeCode: R, rationaleKo: R, evidence: R,
  }),
  spec<ReviewSummary>("scenario", "/properties/reviewSummary", "ReviewSummary", { selfCheckedAt: R, crossCheckedAt: R }),
  spec<PrecursorBlock>("scenario", "/properties/precursorBlocks/items", "PrecursorBlock", {
    blockId: R, textKo: R, evidence: R, requiredCode: R, hp: R,
  }),

  // lessons
  spec<LessonsFile>("lessons", "", "LessonsFile", { schemaVersion: R, contentVersion: R, lessons: R }),
  spec<Lesson>("lessons", "/properties/lessons/items", "Lesson", {
    lessonId: R, scenarioId: R, incidentId: R, principleCodes: R, attributeCodes: R, titleKo: R, textKo: R, evidenceRefs: R,
  }),
  spec<Evidence>("lessons", "/properties/lessons/items/properties/evidenceRefs/items", "Evidence", evidenceFields),

  // glossary
  spec<GlossaryFile>("glossary", "", "GlossaryFile", { schemaVersion: R, contentVersion: R, terms: R }),
  spec<GlossaryTerm>("glossary", "/properties/terms/items", "GlossaryTerm", {
    id: R, termKo: R, definitionKo: R, sourceKind: R, source: R,
  }),
  spec<GlossarySource>("glossary", "/properties/terms/items/properties/source", "GlossarySource", { scenarioId: O, page: O, url: O }),

  // courses
  spec<CoursesFile>("courses", "", "CoursesFile", { schemaVersion: R, contentVersion: R, courses: R }),
  spec<Course>("courses", "/properties/courses/items", "Course", {
    id: R, titleKo: R, descriptionKo: R, scenarioIds: R, unlockRule: R,
  }),

  // audio manifest
  spec<AudioManifest>("audio-manifest", "", "AudioManifest", { schemaVersion: R, audioVersion: R, generatedBy: R, cues: R }),
  spec<AudioCueEntry>("audio-manifest", "/properties/cues/items", "AudioCueEntry", {
    cueId: R, kind: R, file: R, format: R, bytes: R, durationMs: R, loop: R, loudnessLufs: R, truePeakDbtp: R,
    defaultGainDb: R, provider: R, endpoint: R, modelId: R, params: R, prompt: R, generatedAt: R, plan: R,
    licenseNote: R, review: R,
  }),
  spec<AudioReview>("audio-manifest", "/properties/cues/items/properties/review", "AudioReview", {
    selfCheck: R, crossCheck: R, ownerListening: R,
  }),
];
