import { COLS, ROWS, type Block, type Board, type Pos, type Tile } from "./types";

export const inBounds = (r: number, c: number): boolean => r >= 0 && r < ROWS && c >= 0 && c < COLS;
export const posKey = (r: number, c: number): number => r * COLS + c;

export function emptyBoard(): Board {
  return Array.from({ length: ROWS }, () => Array.from({ length: COLS }, () => null));
}
export function cloneBoard(board: Board): Board {
  return board.map((row) => row.slice());
}
export function cloneBlocks(blocks: Block[]): Block[] {
  return blocks.map((b) => ({ ...b, evidence: { ...b.evidence } }));
}
export function aliveBlockAt(blocks: Block[], r: number, c: number): Block | undefined {
  return blocks.find((b) => b.hp > 0 && b.r === r && b.c === c);
}
export function isAdjacent(a: Pos, b: Pos): boolean {
  return Math.abs(a.r - b.r) + Math.abs(a.c - b.c) === 1;
}
export function tileAt(board: Board, p: Pos): Tile | null {
  return inBounds(p.r, p.c) ? board[p.r][p.c] : null;
}
export function swapCells(board: Board, a: Pos, b: Pos): void {
  const t = board[a.r][a.c];
  board[a.r][a.c] = board[b.r][b.c];
  board[b.r][b.c] = t;
}
