/** 남은 이동 수로 별 계산: 8 이상 3개, 4 이상 2개, 그 외 1개(승리했을 때만 쓴다) */
export function starsFor(movesLeft: number): 1 | 2 | 3 {
  if (movesLeft >= 8) return 3;
  if (movesLeft >= 4) return 2;
  return 1;
}
