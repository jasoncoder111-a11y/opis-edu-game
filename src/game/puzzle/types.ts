// 고리 끊기 퍼즐의 순수 타입. UI·저장소에 의존하지 않는다.
export const ROWS = 8;
export const COLS = 7;
export const KIND_COUNT = 5;

/** 점검 라인(가로/세로 한 줄) 또는 작업 중지(3×3) */
export type SpecialKind = "line-row" | "line-col" | "stop";

export interface Tile {
  id: number;
  /** 스테이지 kinds 배열의 인덱스(0~4) */
  kind: number;
  special?: SpecialKind;
}
export type Cell = Tile | null;
export type Board = Cell[][];
export interface Pos {
  r: number;
  c: number;
}

export interface Evidence {
  page: number;
  quote: string;
}

export interface BlockSpec {
  id: string;
  r: number;
  c: number;
  /** 부술 때 필요한 타일 종류(kinds 인덱스) */
  kind: number;
  hp: number;
  label: string;
  evidence: Evidence;
}
export interface Block extends BlockSpec {
  maxHp: number;
}

export interface StageParams {
  moveLimit: number;
  /** 이 횟수만큼 움직일 때마다 전조 블록이 한 줄 내려온다 */
  advanceEvery: number;
}

export type GameStatus = "playing" | "won" | "lost";
export type FailReason = "chain-complete" | "out-of-moves";

export interface GameState {
  board: Board;
  /** 부서진 블록도 hp 0으로 남는다(살아 있는 블록만 장애물) */
  blocks: Block[];
  params: StageParams;
  movesLeft: number;
  movesSinceAdvance: number;
  status: GameStatus;
  failReason?: FailReason;
  rngState: number;
  nextId: number;
}

export type FrameKind = "swap" | "clear" | "fall" | "advance" | "reshuffle";
export interface Frame {
  kind: FrameKind;
  board: Board;
  blocks: Block[];
  /** 이 프레임에서 지워지는 타일 id */
  clearing: number[];
  /** 이 프레임에서 부서지는 블록 id */
  breaking: string[];
  /** 연쇄 단계(1부터) */
  combo: number;
}

export type GameEvent =
  | { type: "damage"; blockId: string; hp: number }
  | { type: "break"; blockId: string }
  | { type: "special-created"; special: SpecialKind; at: Pos }
  | { type: "special-fired"; special: SpecialKind; at: Pos }
  | { type: "advance" }
  | { type: "reshuffle" };

export type RejectReason = "game-over" | "not-adjacent" | "not-tile" | "no-match";
export interface MoveResult {
  accepted: boolean;
  reason?: RejectReason;
  state: GameState;
  frames: Frame[];
  events: GameEvent[];
}

export interface StageDef {
  id: string;
  title: string;
  /** 가상 콘텐츠 여부(실제 사건 자료가 아님) */
  fictional: boolean;
  /** 이 스테이지에서 쓰는 원칙 코드 5종 */
  kinds: string[];
  params: StageParams;
  blocks: BlockSpec[];
  record: { heading: string; paragraphs: string[] };
  lesson: { heading: string; body: string; principleCodes: string[] };
}

export interface Move {
  from: Pos;
  to: Pos;
}
