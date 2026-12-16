import { aliveBlockAt, cloneBoard, emptyBoard, swapCells } from "./board";
import { findMatches } from "./matches";
import type { Rng } from "./rng";
import { COLS, KIND_COUNT, ROWS, type Block, type Board, type Move, type Tile } from "./types";

/** 두 칸을 바꾸면 매치가 생기거나 특수 타일이 발동하는가 */
export function swapMakesEffect(board: Board, m: Move): boolean {
  const a = board[m.from.r][m.from.c];
  const b = board[m.to.r][m.to.c];
  if (!a || !b) return false;
  if (a.special || b.special) return true;
  const copy = cloneBoard(board);
  swapCells(copy, m.from, m.to);
  return findMatches(copy).length > 0;
}

/** 오른쪽·아래 이웃과의 교환만 나열한다(반대 방향은 같은 교환) */
export function listMoves(board: Board): Move[] {
  const out: Move[] = [];
  for (let r = 0; r < ROWS; r++)
    for (let c = 0; c < COLS; c++) {
      if (!board[r][c]) continue;
      for (const [dr, dc] of [[0, 1], [1, 0]]) {
        const nr = r + dr;
        const nc = c + dc;
        if (nr >= ROWS || nc >= COLS || !board[nr][nc]) continue;
        const m: Move = { from: { r, c }, to: { r: nr, c: nc } };
        if (swapMakesEffect(board, m)) out.push(m);
      }
    }
  return out;
}

export function hasMoves(board: Board): boolean {
  return listMoves(board).length > 0;
}

export function newTile(rng: Rng, nextId: { value: number }): Tile {
  return { id: nextId.value++, kind: rng.int(KIND_COUNT) };
}

/** 처음 판: 매치가 없고 움직일 곳이 있는 판을 만든다. 블록 칸은 비워 둔다 */
export function generateBoard(blocks: Block[], rng: Rng, nextId: { value: number }): Board {
  for (;;) {
    const board = emptyBoard();
    for (let r = 0; r < ROWS; r++)
      for (let c = 0; c < COLS; c++) {
        if (aliveBlockAt(blocks, r, c)) continue;
        const banned = new Set<number>();
        const kindAt = (rr: number, cc: number) => board[rr]?.[cc]?.kind;
        if (kindAt(r, c - 1) !== undefined && kindAt(r, c - 1) === kindAt(r, c - 2)) banned.add(kindAt(r, c - 1)!);
        if (kindAt(r - 1, c) !== undefined && kindAt(r - 1, c) === kindAt(r - 2, c)) banned.add(kindAt(r - 1, c)!);
        let kind = rng.int(KIND_COUNT);
        while (banned.has(kind)) kind = (kind + 1) % KIND_COUNT;
        board[r][c] = { id: nextId.value++, kind };
      }
    if (findMatches(board).length === 0 && hasMoves(board)) return board;
  }
}

/** 움직일 곳이 없을 때 타일을 섞는다. 매치 없음·이동 가능이 될 때까지 반복(특수 타일은 유지) */
export function reshuffle(board: Board, blocks: Block[], rng: Rng): Board {
  const tiles: Tile[] = [];
  const cells: Array<{ r: number; c: number }> = [];
  for (let r = 0; r < ROWS; r++)
    for (let c = 0; c < COLS; c++) {
      if (board[r][c]) {
        tiles.push(board[r][c]!);
        cells.push({ r, c });
      }
    }
  for (let attempt = 0; attempt < 500; attempt++) {
    const order = tiles.slice();
    for (let i = order.length - 1; i > 0; i--) {
      const j = rng.int(i + 1);
      [order[i], order[j]] = [order[j], order[i]];
    }
    const next = emptyBoard();
    cells.forEach((p, i) => (next[p.r][p.c] = order[i]));
    if (findMatches(next).length === 0 && hasMoves(next)) return next;
  }
  // 500번 안에 못 찾으면 종류를 다시 뽑는다(종류만 바뀌고 id·특수 타일은 유지)
  for (;;) {
    const next = emptyBoard();
    cells.forEach((p, i) => (next[p.r][p.c] = { ...tiles[i], kind: rng.int(KIND_COUNT) }));
    if (findMatches(next).length === 0 && hasMoves(next)) return next;
  }
}
