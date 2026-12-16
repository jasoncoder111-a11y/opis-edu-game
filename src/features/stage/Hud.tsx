import { starsFor } from "../../game/puzzle/stars";

export interface HudProps {
  movesLeft: number;
  moveLimit: number;
  untilAdvance: number;
  advanceEvery: number;
}

/** 이동 수 · 전조 하강 게이지 · 지금 끝내면 받는 별 */
export function Hud({ movesLeft, moveLimit, untilAdvance, advanceEvery }: HudProps) {
  const stars = starsFor(movesLeft);
  const filled = advanceEvery - untilAdvance;
  return (
    <div className="hud" aria-label="진행 상황" role="group">
      <div className="hud-cell">
        <span className="hud-label">남은 이동</span>
        <span className="hud-value" data-testid="moves-left">
          {movesLeft}
          <span className="hud-sub"> / {moveLimit}</span>
        </span>
      </div>
      <div className={untilAdvance === 1 ? "hud-cell hud-chain is-near" : "hud-cell hud-chain"}>
        <span className="hud-label">전조 하강까지</span>
        <span className="hud-pips" aria-hidden="true">
          {Array.from({ length: advanceEvery }, (_, i) => (
            <span key={i} className={i < filled ? "pip is-on" : "pip"} />
          ))}
        </span>
        <span className="hud-sub" data-testid="until-advance">
          {untilAdvance}수 뒤
        </span>
      </div>
      <div className="hud-cell hud-stars">
        <span className="hud-label">지금 끝내면</span>
        <span className="hud-star-row" role="img" aria-label={`별 ${stars}개`}>
          {[1, 2, 3].map((n) => (
            <span key={n} className={n <= stars ? "star is-on" : "star"} aria-hidden="true">
              {n <= stars ? "★" : "☆"}
            </span>
          ))}
        </span>
      </div>
    </div>
  );
}
