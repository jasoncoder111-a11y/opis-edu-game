import { findMatches } from "../../src/game/puzzle/matches";
import { COLS, ROWS, type Block, type Board, type GameState, type SpecialKind } from "../../src/game/puzzle/types";

export type Put = [r: number, c: number, kind: number, special?: SpecialKind];

export function mkBlock(id: string, r: number, c: number, kind: number, hp: number): Block {
  return { id, r, c, kind, hp, maxHp: hp, label: `블록 ${id}`, evidence: { page: 1, quote: "[예시]" } };
}

/** 아무 줄도 만들지 않는 바탕 무늬 (c + 2r) % 5 위에 칸을 덮어쓴 판 */
export function mkBoard(puts: Put[], blocks: Block[] = [], allowMatches = false): Board {
  let id = 1;
  const board: Board = Array.from({ length: ROWS }, (_, r) =>
    Array.from({ length: COLS }, (_, c) => ({ id: id++, kind: (c + 2 * r) % 5 })),
  );
  for (const [r, c, kind, special] of puts) board[r][c] = { id: board[r][c]?.id ?? id++, kind, ...(special ? { special } : {}) };
  for (const b of blocks) if (b.hp > 0) board[b.r][b.c] = null;
  if (!allowMatches && findMatches(board).length) throw new Error("테스트 판에 의도하지 않은 매치가 있다");
  return board;
}

export function mkState(puts: Put[], blocks: Block[], extra: Partial<GameState> = {}): GameState {
  return {
    board: mkBoard(puts, blocks),
    blocks,
    params: { moveLimit: 22, advanceEvery: 3 },
    movesLeft: 22,
    movesSinceAdvance: 0,
    status: "playing",
    rngState: 12345,
    nextId: 1000,
    ...extra,
  };
}
