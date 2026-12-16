import { aliveBlockAt, cloneBlocks, cloneBoard, inBounds } from "./board";
import { findMatches, specialFor } from "./matches";
import { newTile } from "./moves";
import type { Rng } from "./rng";
import { effectArea } from "./specials";
import { COLS, ROWS, type Block, type Board, type Frame, type FrameKind, type GameEvent, type Pos } from "./types";

/** 한 번의 이동을 처리하는 동안 바뀌는 작업 상태 */
export interface Work {
  board: Board;
  blocks: Block[];
  rng: Rng;
  nextId: { value: number };
}

const key = (p: Pos) => `${p.r},${p.c}`;

export function snapshot(work: Work, kind: FrameKind, combo: number, clearing: number[] = [], breaking: string[] = []): Frame {
  return { kind, board: cloneBoard(work.board), blocks: cloneBlocks(work.blocks), clearing, breaking, combo };
}

/** 살아 있는 블록을 장애물로 보고 열마다 타일을 아래로 떨어뜨린 뒤 빈칸을 새 타일로 채운다 */
export function applyGravity(work: Work): void {
  const { board, blocks } = work;
  for (let c = 0; c < COLS; c++) {
    let segEnd = ROWS - 1;
    for (let r = ROWS - 1; r >= -1; r--) {
      if (r === -1 || aliveBlockAt(blocks, r, c)) {
        let write = segEnd;
        for (let k = segEnd; k > r; k--) {
          const t = board[k][c];
          if (t) {
            board[write][c] = t;
            if (write !== k) board[k][c] = null;
            write--;
          }
        }
        for (let k = write; k > r; k--) board[k][c] = null;
        segEnd = r - 1;
      }
    }
  }
  for (let r = 0; r < ROWS; r++)
    for (let c = 0; c < COLS; c++) if (!board[r][c] && !aliveBlockAt(blocks, r, c)) board[r][c] = newTile(work.rng, work.nextId);
}

/**
 * 매치가 없어질 때까지 지우기 → 피해 → 중력 → 채우기를 반복한다.
 * preferred: 특수 타일이 생길 우선 위치(방금 옮긴 칸), forced: 교환만으로 발동하는 특수 타일 위치.
 */
export function resolveCascade(work: Work, preferred: Pos[], forced: Pos[], events: GameEvent[]): Frame[] {
  const frames: Frame[] = [];
  let pref = preferred;
  let force = forced;
  let combo = 0;
  for (;;) {
    const groups = findMatches(work.board);
    if (groups.length === 0 && force.length === 0) break;
    combo++;

    const clear = new Map<string, Pos>();
    for (const g of groups) for (const p of g.cells) clear.set(key(p), p);

    // 특수 타일 발동(연쇄 포함)
    const effectCells = new Set<string>();
    const hitBlocks = new Set<string>();
    const fired = new Set<string>();
    const queue: Pos[] = [...force, ...[...clear.values()].filter((p) => work.board[p.r][p.c]?.special)];
    for (const f of force) clear.set(key(f), f);
    while (queue.length) {
      const p = queue.pop()!;
      const t = work.board[p.r][p.c];
      if (!t?.special || fired.has(key(p))) continue;
      fired.add(key(p));
      events.push({ type: "special-fired", special: t.special, at: p });
      for (const q of effectArea(p, t.special)) {
        const blk = aliveBlockAt(work.blocks, q.r, q.c);
        if (blk) {
          hitBlocks.add(blk.id);
          continue;
        }
        if (!work.board[q.r][q.c]) continue;
        clear.set(key(q), q);
        effectCells.add(key(q));
        if (work.board[q.r][q.c]!.special) queue.push(q);
      }
    }

    // 특수 타일 생성(발동으로 지워지는 칸·이미 특수인 칸에는 만들지 않는다)
    const created: Array<{ p: Pos; special: NonNullable<ReturnType<typeof specialFor>> }> = [];
    for (const g of groups) {
      const special = specialFor(g);
      if (!special) continue;
      const p = pref.find((x) => g.cells.some((c) => c.r === x.r && c.c === x.c)) ?? g.pivot;
      const t = work.board[p.r][p.c]!;
      if (effectCells.has(key(p)) || t.special) continue;
      created.push({ p, special });
    }
    for (const { p, special } of created) {
      clear.delete(key(p));
      work.board[p.r][p.c] = { ...work.board[p.r][p.c]!, special };
      events.push({ type: "special-created", special, at: p });
    }

    // 피해: 필요한 종류의 매치가 옆에 닿았거나, 특수 효과가 덮은 블록
    const breaking: string[] = [];
    for (const b of work.blocks) {
      if (b.hp <= 0) continue;
      const touched =
        hitBlocks.has(b.id) ||
        groups.some(
          (g) =>
            g.kind === b.kind &&
            g.cells.some((p) => Math.abs(p.r - b.r) + Math.abs(p.c - b.c) === 1),
        );
      if (!touched) continue;
      b.hp -= 1;
      events.push({ type: "damage", blockId: b.id, hp: b.hp });
      if (b.hp <= 0) {
        breaking.push(b.id);
        events.push({ type: "break", blockId: b.id });
      }
    }

    const clearing: number[] = [];
    for (const p of clear.values()) {
      const t = work.board[p.r][p.c];
      if (t) clearing.push(t.id);
    }
    frames.push(snapshot(work, "clear", combo, clearing, breaking));
    for (const p of clear.values()) if (inBounds(p.r, p.c)) work.board[p.r][p.c] = null;
    applyGravity(work);
    frames.push(snapshot(work, "fall", combo));
    pref = [];
    force = [];
  }
  return frames;
}
