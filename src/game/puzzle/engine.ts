import { aliveBlockAt, cloneBlocks, cloneBoard, isAdjacent, swapCells } from "./board";
import { resolveCascade, snapshot, type Work } from "./cascade";
import { findMatches } from "./matches";
import { generateBoard, hasMoves, reshuffle } from "./moves";
import { Rng } from "./rng";
import type { Frame, GameEvent, GameState, MoveResult, Pos, StageDef } from "./types";

export const allBroken = (state: Pick<GameState, "blocks">): boolean => state.blocks.every((b) => b.hp <= 0);

export function createGame(stage: StageDef, seed: number): GameState {
  const rng = new Rng(seed);
  const nextId = { value: 1 };
  const blocks = stage.blocks.map((b) => ({ ...b, evidence: { ...b.evidence }, maxHp: b.hp }));
  const board = generateBoard(blocks, rng, nextId);
  return {
    board,
    blocks,
    params: { ...stage.params },
    movesLeft: stage.params.moveLimit,
    movesSinceAdvance: 0,
    status: "playing",
    rngState: rng.state,
    nextId: nextId.value,
  };
}

/** 살아 있는 블록을 한 줄 아래로 내린다(아래 타일과 자리를 바꾼다). 맨 아래 줄에 닿으면 true */
export function advanceBlocks(work: Work): boolean {
  const alive = work.blocks.filter((b) => b.hp > 0).sort((a, b) => b.r - a.r);
  for (const b of alive) {
    if (b.r + 1 >= work.board.length || aliveBlockAt(work.blocks, b.r + 1, b.c)) continue;
    swapCells(work.board, { r: b.r, c: b.c }, { r: b.r + 1, c: b.c });
    b.r += 1;
  }
  return work.blocks.some((b) => b.hp > 0 && b.r === work.board.length - 1);
}

/** 두 칸을 바꿔 본다. 매치도 특수 발동도 없으면 거절하고 상태를 바꾸지 않는다 */
export function trySwap(state: GameState, a: Pos, b: Pos): MoveResult {
  const reject = (reason: NonNullable<MoveResult["reason"]>): MoveResult => ({ accepted: false, reason, state, frames: [], events: [] });
  if (state.status !== "playing") return reject("game-over");
  if (!isAdjacent(a, b)) return reject("not-adjacent");
  if (!state.board[a.r]?.[a.c] || !state.board[b.r]?.[b.c]) return reject("not-tile");

  const work: Work = {
    board: cloneBoard(state.board),
    blocks: cloneBlocks(state.blocks),
    rng: new Rng(state.rngState),
    nextId: { value: state.nextId },
  };
  swapCells(work.board, a, b);
  // 교환 뒤 각 타일의 새 위치: a 자리에는 원래 b 타일, b 자리에는 원래 a 타일이 있다
  const forced = [a, b].filter((p) => work.board[p.r][p.c]?.special);
  if (findMatches(work.board).length === 0 && forced.length === 0) return reject("no-match");

  const events: GameEvent[] = [];
  const frames: Frame[] = [snapshot(work, "swap", 0)];
  frames.push(...resolveCascade(work, [a, b], forced, events));

  let movesLeft = state.movesLeft - 1;
  let since = state.movesSinceAdvance + 1;
  let status: GameState["status"] = allBroken(work) ? "won" : "playing";
  let failReason: GameState["failReason"];

  if (status === "playing" && since >= state.params.advanceEvery) {
    since = 0;
    const reachedBottom = advanceBlocks(work);
    events.push({ type: "advance" });
    frames.push(snapshot(work, "advance", 0));
    frames.push(...resolveCascade(work, [], [], events));
    if (allBroken(work)) status = "won";
    else if (reachedBottom && work.blocks.some((x) => x.hp > 0 && x.r === work.board.length - 1)) {
      status = "lost";
      failReason = "chain-complete";
    }
  }
  if (status === "playing" && movesLeft <= 0) {
    status = "lost";
    failReason = "out-of-moves";
  }
  if (status === "playing" && !hasMoves(work.board)) {
    work.board = reshuffle(work.board, work.blocks, work.rng);
    events.push({ type: "reshuffle" });
    frames.push(snapshot(work, "reshuffle", 0));
  }
  movesLeft = Math.max(0, movesLeft);

  return {
    accepted: true,
    frames,
    events,
    state: {
      board: work.board,
      blocks: work.blocks,
      params: state.params,
      movesLeft,
      movesSinceAdvance: since,
      status,
      failReason,
      rngState: work.rng.state,
      nextId: work.nextId.value,
    },
  };
}

/** 다음 전조 블록 하강까지 남은 이동 수(진행 게이지) */
export function movesUntilAdvance(state: GameState): number {
  return state.params.advanceEvery - state.movesSinceAdvance;
}
