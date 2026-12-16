import { listMoves } from "./moves";
import { trySwap } from "./engine";
import type { GameState, Move } from "./types";

/** 시뮬레이션 점수가 가장 높은 교환(힌트·테스트용 봇). 같은 상태면 항상 같은 답 */
export function bestMove(state: GameState): Move | null {
  let best: Move | null = null;
  let bestScore = -Infinity;
  for (const m of listMoves(state.board)) {
    const res = trySwap(state, m.from, m.to);
    if (!res.accepted) continue;
    let score = 0;
    for (const b of state.blocks) {
      if (b.hp <= 0) continue;
      const after = res.state.blocks.find((x) => x.id === b.id)!;
      const dmg = b.hp - after.hp;
      // 아래쪽 블록일수록 급하다
      score += dmg * (100 + b.r * 20) + (after.hp <= 0 ? 150 : 0);
    }
    if (res.state.status === "won") score += 100000;
    if (res.state.status === "lost") score -= 100000;
    // 피해가 없을 때는 많이 지우는 쪽(후속 기회)
    score += res.frames.filter((f) => f.kind === "clear").reduce((n, f) => n + f.clearing.length, 0) * 0.1;
    if (score > bestScore) {
      bestScore = score;
      best = m;
    }
  }
  return best;
}
