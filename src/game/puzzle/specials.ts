import { inBounds } from "./board";
import { COLS, ROWS, type Pos, type SpecialKind } from "./types";

/** 특수 타일이 발동할 때 덮는 칸 */
export function effectArea(at: Pos, special: SpecialKind): Pos[] {
  const out: Pos[] = [];
  if (special === "line-row") for (let c = 0; c < COLS; c++) out.push({ r: at.r, c });
  else if (special === "line-col") for (let r = 0; r < ROWS; r++) out.push({ r, c: at.c });
  else
    for (let dr = -1; dr <= 1; dr++)
      for (let dc = -1; dc <= 1; dc++) if (inBounds(at.r + dr, at.c + dc)) out.push({ r: at.r + dr, c: at.c + dc });
  return out;
}
