import { COLS, ROWS, type Board, type Pos, type SpecialKind } from "./types";

export type MatchShape = "line3" | "line4" | "line5" | "lt";
export interface MatchGroup {
  kind: number;
  cells: Pos[];
  shape: MatchShape;
  /** 한 줄 매치의 방향. L/T는 null */
  orientation: "h" | "v" | null;
  /** 특수 타일이 생길 기본 위치 */
  pivot: Pos;
}

interface Run {
  kind: number;
  dir: "h" | "v";
  cells: Pos[];
}

function collectRuns(board: Board): Run[] {
  const runs: Run[] = [];
  const scan = (outer: number, inner: number, dir: "h" | "v") => {
    for (let o = 0; o < outer; o++) {
      let start = 0;
      for (let i = 1; i <= inner; i++) {
        const at = (k: number) => (dir === "h" ? board[o][k] : board[k][o]);
        const prev = at(i - 1);
        const cur = i < inner ? at(i) : null;
        if (prev && cur && prev.kind === cur.kind) continue;
        if (prev && i - start >= 3) {
          const cells: Pos[] = [];
          for (let k = start; k < i; k++) cells.push(dir === "h" ? { r: o, c: k } : { r: k, c: o });
          runs.push({ kind: prev.kind, dir, cells });
        }
        start = i;
      }
    }
  };
  scan(ROWS, COLS, "h");
  scan(COLS, ROWS, "v");
  return runs;
}

/** 3개 이상 이어진 줄을 찾고, 서로 겹치는 줄(L/T/십자)은 한 묶음으로 합친다 */
export function findMatches(board: Board): MatchGroup[] {
  const runs = collectRuns(board);
  const parent = runs.map((_, i) => i);
  const find = (i: number): number => (parent[i] === i ? i : (parent[i] = find(parent[i])));
  const owner = new Map<string, number>();
  runs.forEach((run, i) => {
    for (const p of run.cells) {
      const key = `${p.r},${p.c}`;
      const o = owner.get(key);
      if (o === undefined) owner.set(key, i);
      else parent[find(i)] = find(o);
    }
  });
  const buckets = new Map<number, Run[]>();
  runs.forEach((run, i) => {
    const root = find(i);
    buckets.set(root, [...(buckets.get(root) ?? []), run]);
  });
  const groups: MatchGroup[] = [];
  for (const rs of buckets.values()) {
    const seen = new Set<string>();
    const cells: Pos[] = [];
    for (const run of rs)
      for (const p of run.cells) {
        const key = `${p.r},${p.c}`;
        if (!seen.has(key)) {
          seen.add(key);
          cells.push(p);
        }
      }
    if (rs.length === 1) {
      const run = rs[0];
      const len = run.cells.length;
      groups.push({
        kind: run.kind,
        cells,
        shape: len === 3 ? "line3" : len === 4 ? "line4" : "line5",
        orientation: run.dir,
        pivot: run.cells[Math.floor(len / 2)],
      });
    } else {
      const hCells = new Set(rs.filter((x) => x.dir === "h").flatMap((x) => x.cells.map((p) => `${p.r},${p.c}`)));
      const cross = rs.filter((x) => x.dir === "v").flatMap((x) => x.cells).find((p) => hCells.has(`${p.r},${p.c}`));
      groups.push({ kind: rs[0].kind, cells, shape: "lt", orientation: null, pivot: cross ?? cells[0] });
    }
  }
  return groups;
}

/** 묶음이 만드는 특수 타일. 3개 매치는 없음 */
export function specialFor(group: MatchGroup): SpecialKind | null {
  if (group.shape === "line3") return null;
  if (group.shape === "line4") return group.orientation === "h" ? "line-row" : "line-col";
  return "stop";
}
