/** 움직임 줄이기 설정을 따른다(prefers-reduced-motion) */
export function prefersReducedMotion(): boolean {
  return typeof window !== "undefined" && typeof window.matchMedia === "function" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

/** 짧은 진동. 지원하지 않거나 움직임 줄이기가 켜져 있으면 아무것도 하지 않는다 */
export function vibrate(ms = 10): boolean {
  if (prefersReducedMotion() || typeof navigator === "undefined" || typeof navigator.vibrate !== "function") return false;
  return navigator.vibrate(ms);
}

export type SoundCue = "select" | "swap" | "reject" | "match" | "special" | "break" | "advance" | "win" | "fail";

/** 소리 재생 자리(작업 38 이후 연결). 지금은 아무 일도 하지 않는다. 첫 사용자 동작 전 무음 원칙을 지킨다 */
export function playCue(cue: SoundCue): void {
  void cue;
}
