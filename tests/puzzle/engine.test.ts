import { describe, expect, it } from "vitest";
import { advanceBlocks, allBroken, createGame, movesUntilAdvance, trySwap } from "../../src/game/puzzle/engine";
import { applyGravity } from "../../src/game/puzzle/cascade";
import { findMatches } from "../../src/game/puzzle/matches";
import { generateBoard, hasMoves, listMoves, reshuffle, swapMakesEffect } from "../../src/game/puzzle/moves";
import { Rng } from "../../src/game/puzzle/rng";
import { FIXTURE_STAGE, getStage } from "../../src/game/puzzle/stages";
import { bestMove } from "../../src/game/puzzle/solver";
import { starsFor } from "../../src/game/puzzle/stars";
import { COLS, ROWS, type GameState } from "../../src/game/puzzle/types";
import { mkBlock, mkBoard, mkState } from "./helpers";

const damageOf = (s: GameState, id: string) => s.blocks.find((b) => b.id === id)!.hp;
const kinds = (s: GameState) => s.board.flat().filter(Boolean).length;

describe("createGame", () => {
  it("같은 시드는 같은 판, 처음 판에는 매치가 없고 움직일 곳이 있다", () => {
    const a = createGame(FIXTURE_STAGE, 7);
    const b = createGame(FIXTURE_STAGE, 7);
    expect(a.board).toEqual(b.board);
    expect(createGame(FIXTURE_STAGE, 8).board).not.toEqual(a.board);
    expect(findMatches(a.board)).toEqual([]);
    expect(hasMoves(a.board)).toBe(true);
    expect(a.movesLeft).toBe(22);
    expect(a.status).toBe("playing");
    expect(movesUntilAdvance(a)).toBe(3);
  });
  it("블록 칸은 비어 있고 나머지는 모두 타일이다", () => {
    const s = createGame(FIXTURE_STAGE, 3);
    expect(s.board.length).toBe(ROWS);
    expect(s.board[0].length).toBe(COLS);
    expect(kinds(s)).toBe(ROWS * COLS - FIXTURE_STAGE.blocks.length);
    for (const b of s.blocks) expect(s.board[b.r][b.c]).toBeNull();
    expect(s.blocks.every((b) => b.maxHp === b.hp)).toBe(true);
  });
  it("스테이지 조회", () => {
    expect(getStage("STG-FIXTURE")).toBe(FIXTURE_STAGE);
    expect(getStage("nope")).toBeUndefined();
    expect(getStage(undefined)).toBeUndefined();
    expect(FIXTURE_STAGE.kinds).toHaveLength(5);
    expect(FIXTURE_STAGE.title).toContain("테스트용 가상 사건");
    for (const b of FIXTURE_STAGE.blocks) expect(b.label).toContain("[예시]");
  });
});

describe("trySwap 거절", () => {
  const blk = mkBlock("B", 3, 3, 0, 2);
  const s = mkState([], [blk]);
  it("이웃이 아니면", () => expect(trySwap(s, { r: 0, c: 0 }, { r: 0, c: 2 })).toMatchObject({ accepted: false, reason: "not-adjacent", frames: [] }));
  it("블록 칸이면", () => expect(trySwap(s, { r: 3, c: 2 }, { r: 3, c: 3 })).toMatchObject({ accepted: false, reason: "not-tile" }));
  it("매치가 없으면 상태를 그대로 둔다", () => {
    const r = trySwap(s, { r: 0, c: 0 }, { r: 0, c: 1 });
    expect(r).toMatchObject({ accepted: false, reason: "no-match" });
    expect(r.state).toBe(s);
  });
  it("끝난 게임이면", () => expect(trySwap({ ...s, status: "won" }, { r: 0, c: 0 }, { r: 0, c: 1 }).reason).toBe("game-over"));
});

describe("매치와 피해", () => {
  const swap = { a: { r: 4, c: 3 }, b: { r: 5, c: 3 } };
  const puts: Parameters<typeof mkState>[0] = [[4, 1, 0], [4, 2, 0], [5, 3, 0]];

  it("필요한 종류의 매치가 블록 바로 옆이면 피해 1", () => {
    const s = mkState(puts, [mkBlock("B", 3, 3, 0, 2)]);
    const r = trySwap(s, swap.a, swap.b);
    expect(r.accepted).toBe(true);
    expect(damageOf(r.state, "B")).toBe(1);
    expect(r.events).toContainEqual({ type: "damage", blockId: "B", hp: 1 });
    expect(r.state.movesLeft).toBe(21);
    expect(r.state.movesSinceAdvance).toBe(1);
    expect(r.frames.map((f) => f.kind).slice(0, 3)).toEqual(["swap", "clear", "fall"]);
    expect(r.frames[1].clearing).toHaveLength(3);
    // 끝난 판은 가득 차 있고 줄이 없다
    expect(findMatches(r.state.board)).toEqual([]);
    expect(r.state.board[3][3]).toBeNull();
    expect(s.movesLeft).toBe(22); // 원래 상태는 바뀌지 않는다
  });

  it("다른 종류의 매치는 블록 옆이어도 피해가 없다", () => {
    const s = mkState(puts, [mkBlock("B", 3, 3, 4, 2)]);
    expect(damageOf(trySwap(s, swap.a, swap.b).state, "B")).toBe(2);
  });

  it("필요한 종류라도 옆에 닿지 않으면 피해가 없다", () => {
    const s = mkState([[7, 1, 0], [7, 2, 0], [6, 3, 0]], [mkBlock("B", 1, 5, 0, 2)]);
    const r = trySwap(s, { r: 7, c: 3 }, { r: 6, c: 3 });
    expect(r.accepted).toBe(true);
    expect(damageOf(r.state, "B")).toBe(2);
  });

  it("마지막 피해로 블록이 부서지고 이긴다", () => {
    const s = mkState(puts, [mkBlock("B", 3, 3, 0, 1)]);
    const r = trySwap(s, swap.a, swap.b);
    expect(r.events).toContainEqual({ type: "break", blockId: "B" });
    expect(r.frames[1].breaking).toEqual(["B"]);
    expect(r.state.status).toBe("won");
    expect(allBroken(r.state)).toBe(true);
    expect(r.state.board[3][3]).not.toBeNull(); // 빈 칸은 채워진다
    expect(trySwap(r.state, { r: 0, c: 0 }, { r: 0, c: 1 }).reason).toBe("game-over");
    expect(starsFor(r.state.movesLeft)).toBe(3);
  });

  it("연쇄(캐스케이드)가 이어진다", () => {
    const c = mkState([[4, 1, 2], [4, 2, 2], [5, 0, 2], [5, 1, 0], [5, 2, 0], [4, 3, 3], [6, 3, 0]], [mkBlock("B", 1, 5, 4, 2)]);
    const r = trySwap(c, { r: 5, c: 3 }, { r: 6, c: 3 });
    expect(r.accepted).toBe(true);
    expect(Math.max(...r.frames.map((f) => f.combo))).toBeGreaterThanOrEqual(2);
  });
});

describe("특수 타일", () => {
  it("4개 매치는 점검 라인(가로)을 만들고 그 타일은 남는다", () => {
    const s = mkState([[4, 0, 4], [4, 3, 4], [5, 2, 4]], [mkBlock("B", 1, 5, 0, 2)]);
    const r = trySwap(s, { r: 4, c: 2 }, { r: 5, c: 2 });
    expect(r.events).toContainEqual({ type: "special-created", special: "line-row", at: { r: 4, c: 2 } });
    const clear = r.frames[1];
    expect(clear.board[4][2]?.special).toBe("line-row");
    expect(clear.clearing).toHaveLength(3);
    expect(clear.clearing).not.toContain(clear.board[4][2]!.id);
    expect(r.state.board.flat().filter((t) => t?.special)).toHaveLength(1);
  });

  it("L/T 또는 5개 매치는 작업 중지를 만든다", () => {
    const s = mkState([[4, 0, 4], [4, 3, 4], [4, 4, 4], [5, 2, 4]], [mkBlock("B", 1, 5, 0, 2)]);
    const r = trySwap(s, { r: 4, c: 2 }, { r: 5, c: 2 });
    expect(r.events).toContainEqual({ type: "special-created", special: "stop", at: { r: 4, c: 2 } });
  });

  it("특수 타일은 교환만으로 발동하고 효과 범위의 블록에 피해를 준다", () => {
    const blk = mkBlock("B", 5, 4, 0, 1);
    const s = mkState([[5, 0, 2, "line-row"]], [blk]);
    const r = trySwap(s, { r: 5, c: 0 }, { r: 5, c: 1 });
    expect(r.accepted).toBe(true);
    expect(r.events).toContainEqual({ type: "special-fired", special: "line-row", at: { r: 5, c: 1 } });
    expect(r.state.status).toBe("won");
    expect(r.frames[1].clearing.length).toBe(COLS - 1); // 블록 칸은 타일이 아니다
  });

  it("점검 라인(세로)과 작업 중지(3×3)", () => {
    const col = trySwap(mkState([[2, 3, 1, "line-col"]], [mkBlock("B", 6, 4, 0, 1)]), { r: 2, c: 3 }, { r: 2, c: 4 });
    expect(col.frames[1].clearing.length).toBe(ROWS - 1); // 블록 칸 제외
    const stop = trySwap(mkState([[4, 3, 1, "stop"]], [mkBlock("B", 3, 5, 0, 1)]), { r: 4, c: 3 }, { r: 4, c: 4 });
    expect(stop.state.status).toBe("won");
    expect(stop.frames[1].clearing.length).toBe(8);
  });

  it("발동 범위 안의 다른 특수 타일도 이어서 발동한다", () => {
    const s = mkState([[5, 0, 2, "line-row"], [5, 6, 3, "line-col"]], [mkBlock("B", 1, 6, 0, 1)]);
    const r = trySwap(s, { r: 5, c: 0 }, { r: 5, c: 1 });
    expect(r.events.filter((e) => e.type === "special-fired")).toHaveLength(2);
    expect(r.state.status).toBe("won");
  });

  it("발동으로 지워질 칸에는 새 특수 타일을 만들지 않는다", () => {
    // 가로 4개 매치 안에 점검 라인이 있으면 그 줄을 먼저 발동한다
    const s = mkState([[4, 0, 4], [4, 1, 4, "line-row"], [4, 3, 4], [5, 2, 4]], [mkBlock("B", 1, 5, 0, 2)]);
    const r = trySwap(s, { r: 4, c: 2 }, { r: 5, c: 2 });
    expect(r.events.some((e) => e.type === "special-fired")).toBe(true);
    expect(r.events.some((e) => e.type === "special-created")).toBe(false);
  });
});

describe("전조 블록 하강", () => {
  const harmless = [[7, 1, 4], [6, 2, 4]] as Parameters<typeof mkState>[0];
  const move = { a: { r: 7, c: 2 }, b: { r: 6, c: 2 } };

  it("이동 3번마다 블록이 한 줄 내려오고 아래 타일과 자리를 바꾼다", () => {
    const blk = mkBlock("B", 1, 1, 0, 2);
    const s = mkState(harmless, [blk], { movesSinceAdvance: 2 });
    const r = trySwap(s, move.a, move.b);
    expect(r.events).toContainEqual({ type: "advance" });
    const adv = r.frames.find((f) => f.kind === "advance")!;
    expect(adv.blocks[0].r).toBe(2);
    const before = r.frames[r.frames.indexOf(adv) - 1];
    expect(adv.board[1][1]?.id).toBe(before.board[2][1]?.id);
    expect(adv.board[2][1]).toBeNull();
    expect(r.state.movesSinceAdvance).toBe(0);
    expect(r.state.status).toBe("playing");
  });

  it("처음 두 번은 내려오지 않는다", () => {
    const s = mkState(harmless, [mkBlock("B", 1, 1, 0, 2)]);
    const r = trySwap(s, move.a, move.b);
    expect(r.events.some((e) => e.type === "advance")).toBe(false);
    expect(r.state.blocks[0].r).toBe(1);
    expect(movesUntilAdvance(r.state)).toBe(2);
  });

  it("맨 아래 줄에 닿으면 실패(고리가 이어졌다)", () => {
    const s = mkState(harmless, [mkBlock("B", 6, 1, 0, 2)], { movesSinceAdvance: 2 });
    const r = trySwap(s, move.a, move.b);
    expect(r.state.status).toBe("lost");
    expect(r.state.failReason).toBe("chain-complete");
  });

  it("이동 수가 바닥나면 실패", () => {
    const s = mkState(harmless, [mkBlock("B", 1, 1, 0, 2)], { movesLeft: 1 });
    const r = trySwap(s, move.a, move.b);
    expect(r.state.status).toBe("lost");
    expect(r.state.failReason).toBe("out-of-moves");
    expect(r.state.movesLeft).toBe(0);
  });

  it("마지막 이동으로 이기면 이동 수가 0이어도 승리", () => {
    const s = mkState([[4, 1, 0], [4, 2, 0], [5, 3, 0]], [mkBlock("B", 3, 3, 0, 1)], { movesLeft: 1 });
    expect(trySwap(s, { r: 4, c: 3 }, { r: 5, c: 3 }).state.status).toBe("won");
  });

  it("아래가 블록이면 내려가지 못한다(advanceBlocks 단독)", () => {
    const blocks = [mkBlock("A", 6, 2, 0, 1), mkBlock("B", 7, 2, 0, 1)];
    const work = { board: mkBoard([], blocks), blocks, rng: new Rng(1), nextId: { value: 1 } };
    expect(advanceBlocks(work)).toBe(true);
    expect(blocks.map((b) => b.r)).toEqual([6, 7]); // 아래가 막혀 그대로
  });
});

describe("판 보조 함수", () => {
  it("중력: 블록이 장애물이라 위쪽 타일은 블록 위에 쌓인다", () => {
    const blk = mkBlock("B", 4, 2, 0, 1);
    const board = mkBoard([], [blk]);
    board[1][2] = null;
    board[2][2] = null;
    const work = { board, blocks: [blk], rng: new Rng(5), nextId: { value: 500 } };
    applyGravity(work);
    expect(board[4][2]).toBeNull();
    for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) if (!(r === 4 && c === 2)) expect(board[r][c]).not.toBeNull();
  });

  it("바탕 무늬는 움직일 곳이 없고 섞으면 생긴다(타일 집합은 같다)", () => {
    const dead = mkBoard([]);
    expect(hasMoves(dead)).toBe(false);
    expect(listMoves(dead)).toEqual([]);
    const ids = dead.flat().map((t) => t!.id).sort((a, b) => a - b);
    const mixed = reshuffle(dead, [], new Rng(9));
    expect(findMatches(mixed)).toEqual([]);
    expect(hasMoves(mixed)).toBe(true);
    expect(mixed.flat().map((t) => t!.id).sort((a, b) => a - b)).toEqual(ids);
  });

  it("swapMakesEffect: 빈 칸이나 매치 없는 교환은 false, 특수 타일은 true", () => {
    const b = mkBoard([[0, 0, 1, "stop"]]);
    expect(swapMakesEffect(b, { from: { r: 0, c: 0 }, to: { r: 0, c: 1 } })).toBe(true);
    b[0][1] = null;
    expect(swapMakesEffect(b, { from: { r: 3, c: 3 }, to: { r: 3, c: 4 } })).toBe(false);
    expect(swapMakesEffect(b, { from: { r: 0, c: 0 }, to: { r: 0, c: 1 } })).toBe(false);
  });

  it("generateBoard는 블록 자리를 비운다", () => {
    const blk = mkBlock("B", 2, 2, 0, 1);
    const b = generateBoard([blk], new Rng(3), { value: 1 });
    expect(b[2][2]).toBeNull();
  });

  it("이동이 막히면 판을 섞는다(시드 탐색)", () => {
    let found = false;
    for (let seed = 1; seed <= 400 && !found; seed++) {
      const s = mkState([[4, 1, 0], [4, 2, 0], [5, 3, 0]], [mkBlock("B", 1, 5, 4, 2)], { rngState: seed });
      const r = trySwap(s, { r: 4, c: 3 }, { r: 5, c: 3 });
      if (r.events.some((e) => e.type === "reshuffle")) {
        found = true;
        expect(r.frames.at(-1)!.kind).toBe("reshuffle");
        expect(hasMoves(r.state.board)).toBe(true);
      }
    }
    expect(found).toBe(true);
  });
});

describe("봇(힌트)", () => {
  it("같은 상태에서 같은 수를 고르고, 끝난 게임에서는 쓸 수 있는 수만 반환한다", () => {
    const s = createGame(FIXTURE_STAGE, 4);
    expect(bestMove(s)).toEqual(bestMove(s));
    expect(trySwap(s, bestMove(s)!.from, bestMove(s)!.to).accepted).toBe(true);
    expect(bestMove(mkState([], []))).toBeNull(); // 움직일 곳이 없는 판
    expect(bestMove({ ...s, status: "won" })).toBeNull();
  });

  it("시드 4로 연습 스테이지를 봇이 끝까지 풀어 승리한다(E2E와 같은 시드)", () => {
    let s = createGame(FIXTURE_STAGE, 4);
    let n = 0;
    while (s.status === "playing" && n++ < 30) {
      const m = bestMove(s)!;
      s = trySwap(s, m.from, m.to).state;
    }
    expect(s.status).toBe("won");
    expect(s.movesLeft).toBeGreaterThan(0);
  });

  it("여러 시드에서 대부분 이기고, 어떤 경우에도 끝난다", () => {
    let wins = 0;
    for (let seed = 1; seed <= 20; seed++) {
      let s = createGame(FIXTURE_STAGE, seed);
      let n = 0;
      while (s.status === "playing" && n++ < 40) {
        const m = bestMove(s);
        if (!m) break;
        s = trySwap(s, m.from, m.to).state;
      }
      expect(s.status).not.toBe("playing");
      if (s.status === "won") wins++;
    }
    expect(wins).toBeGreaterThanOrEqual(12);
  });
});
