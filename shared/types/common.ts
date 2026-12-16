// 공용 값 객체(도메인 4.2절). JSON Schema(shared/schemas)와 같은 값을 쓴다.

/** VO-10 */
export type PrincipleCode = "PA" | "QA" | "CO" | "LA" | "DM" | "WE" | "CL" | "PI" | "RC" | "WP";
/** VO-11 — 원칙 코드 + 숫자, 점 없음(예: QA2) */
export type AttributeCode = `${PrincipleCode}${number}`;
/** VO-14 */
export type GameTier = "CORE" | "SUPPORTING" | "ORGANIZATIONAL";
/** VO-03 사건 당시 원전 상태(OPIS 관찰값) */
export type PlantStateAtEvent = "가동" | "시운전" | "폐로";
/** VO-04 */
export type SystemSide = "1차" | "2차" | "기타" | "조사중";
/** VO-05 */
export type CauseCategory = "HUMAN" | "MECHANICAL" | "ELECTRICAL" | "I_AND_C" | "EXTERNAL" | "OTHER" | "UNDER_INVESTIGATION";
/** VO-06 */
export type TripType = "AUTO" | "MANUAL" | "NONE";
/** VO-07 — 문자열로 보관 */
export type Grade = "0" | "1" | "2" | "-" | "PENDING";
/** VO-01 */
export type ReactorType = "PWR" | "PHWR";
/** VO-02 현재 운영 상태(사건 당시 상태 VO-03 과 다른 어휘, BR-09) */
export type OperatingStatus = "건설" | "시운전" | "운영" | "정지" | "보류";
/** VO-19 */
export type PlayerPerspective = "operator" | "maintenance";
/** VO-12 */
export type PracticeTag =
  | "STAR"
  | "PEER_CHECK"
  | "THREE_WAY_COMM"
  | "PROCEDURE_USE"
  | "STOP_WHEN_UNSURE"
  | "REPORT"
  | "PRE_JOB_BRIEF";

/** 근거 인용(GL-78). 쪽 번호는 1부터 */
export interface Evidence {
  page: number;
  quote: string;
}

/** FM-12 원 출처 링크(OQ-04 기본값: 목록 URL + 일자·시설·제목) */
export interface SourceRef {
  listUrl: string;
  eventDate: string;
  facilityLabel: string;
  title: string;
  detailPopupId?: string;
}

/** 정적 JSON 공통 머리(docs/3-architecture.md 4.1절) */
export interface VersionedFile {
  schemaVersion: 1;
  contentVersion: string;
}
