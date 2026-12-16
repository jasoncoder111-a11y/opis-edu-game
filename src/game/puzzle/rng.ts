/** 시드 기반 난수(mulberry32). 상태가 숫자 하나라 GameState에 그대로 저장한다 */
export class Rng {
  state: number;
  constructor(seed: number) {
    this.state = seed | 0;
  }
  /** [0, 1) */
  next(): number {
    this.state = (this.state + 0x6d2b79f5) | 0;
    let t = Math.imul(this.state ^ (this.state >>> 15), 1 | this.state);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  /** [0, n) 정수 */
  int(n: number): number {
    return Math.floor(this.next() * n);
  }
}

/** URL 등에서 온 문자열을 시드 숫자로. 숫자가 아니면 null */
export function parseSeed(raw: string | null | undefined): number | null {
  if (raw == null || !/^-?\d{1,10}$/.test(raw)) return null;
  const n = Number(raw);
  return Number.isSafeInteger(n) ? n | 0 : null;
}
