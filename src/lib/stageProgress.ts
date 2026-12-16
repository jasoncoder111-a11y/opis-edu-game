/** 스테이지별 최고 별 개수를 기기(localStorage)에 저장한다. 저장소를 못 쓰면 조용히 건너뛴다 */
const KEY = "opis.stageStars.v1";

export type Stars = 1 | 2 | 3;

export function readStars(): Record<string, Stars> {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return {};
    const parsed: unknown = JSON.parse(raw);
    if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) return {};
    const out: Record<string, Stars> = {};
    for (const [id, v] of Object.entries(parsed)) if (v === 1 || v === 2 || v === 3) out[id] = v;
    return out;
  } catch {
    return {};
  }
}

export function getStars(stageId: string): number {
  return readStars()[stageId] ?? 0;
}

/** 더 높은 별만 남긴다. 저장된 최종 별 개수를 돌려준다 */
export function saveStars(stageId: string, stars: Stars): Stars {
  const all = readStars();
  const best = Math.max(all[stageId] ?? 0, stars) as Stars;
  try {
    localStorage.setItem(KEY, JSON.stringify({ ...all, [stageId]: best }));
  } catch {
    /* 저장 실패는 게임 진행을 막지 않는다 */
  }
  return best;
}
