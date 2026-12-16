import { useState } from "react";
import type { PrinciplesFile } from "../../../shared/types/data";
import { starsFor } from "../../game/puzzle/stars";
import type { GameState, StageDef } from "../../game/puzzle/types";
import { Modal } from "./Modal";

export interface ResultFlowProps {
  stage: StageDef;
  game: GameState;
  principles: PrinciplesFile | null;
  onRetry: () => void;
  onBackToMap: () => void;
}

type Phase = "result" | "record" | "lesson";

/** 결과(별) → 실제 기록 보기 → 배움 카드 → 지도로. 순서를 건너뛰지 않는다 */
export function ResultFlow({ stage, game, principles, onRetry, onBackToMap }: ResultFlowProps) {
  const [phase, setPhase] = useState<Phase>("result");
  const won = game.status === "won";
  const stars = won ? starsFor(game.movesLeft) : 0;

  if (phase === "result")
    return (
      <Modal labelledBy="result-title" variant="center">
        <p className="modal-kicker">{stage.fictional ? "가상 연습 스테이지" : "스테이지 결과"}</p>
        <h2 id="result-title" className="modal-title">
          {won ? "고리를 끊었습니다" : "고리가 이어졌습니다"}
        </h2>
        {won ? (
          <>
            <p className="result-stars" role="img" aria-label={`별 ${stars}개`}>
              {[1, 2, 3].map((n) => (
                <span key={n} className={n <= stars ? "star is-on" : "star"} aria-hidden="true">
                  {n <= stars ? "★" : "☆"}
                </span>
              ))}
            </p>
            <p className="modal-text">
              이동 {stage.params.moveLimit - game.movesLeft}번 사용, {game.movesLeft}번 남았습니다.
            </p>
          </>
        ) : (
          <p className="modal-text">
            {game.failReason === "out-of-moves"
              ? "이동 횟수를 모두 썼습니다. 전조가 남아 있어도 괜찮아요. 기록을 보고 다시 도전해 보세요."
              : "전조 블록이 맨 아래까지 내려왔습니다. 괜찮아요. 기록을 보고 다시 도전해 보세요."}
          </p>
        )}
        <div className="modal-actions">
          <button type="button" className="btn btn-primary" data-autofocus onClick={() => setPhase("record")}>
            실제 기록 보기
          </button>
        </div>
      </Modal>
    );

  if (phase === "record")
    return (
      <Modal labelledBy="record-title" variant="center">
        <p className="modal-kicker">{stage.fictional ? "가상 예시 · 실제 사건이 아닙니다" : "기록"}</p>
        <h2 id="record-title" className="modal-title">
          {stage.record.heading}
        </h2>
        {stage.record.paragraphs.map((p) => (
          <p key={p} className="modal-text">
            {p}
          </p>
        ))}
        <ul className="record-list">
          {stage.blocks.map((b) => (
            <li key={b.id} className="record-item">
              <span className="record-page">p.{b.evidence.page}</span>
              <span>
                <strong>{b.label}</strong>
                <span className="record-quote">{b.evidence.quote}</span>
              </span>
            </li>
          ))}
        </ul>
        <div className="modal-actions">
          <button type="button" className="btn btn-primary" data-autofocus onClick={() => setPhase("lesson")}>
            배움 카드 보기
          </button>
        </div>
      </Modal>
    );

  return (
    <Modal labelledBy="lesson-title" variant="center">
      <p className="modal-kicker">배움 카드</p>
      <h2 id="lesson-title" className="modal-title">
        {stage.lesson.heading}
      </h2>
      <p className="modal-text">{stage.lesson.body}</p>
      <ul className="lesson-codes">
        {stage.lesson.principleCodes.map((code) => {
          const p = principles?.principles.find((x) => x.principleCode === code);
          return (
            <li key={code} className="lesson-code" data-code={code}>
              <span className="lesson-badge">{code}</span>
              <span>{p ? p.statementKo : code}</span>
            </li>
          );
        })}
      </ul>
      <div className="modal-actions">
        <button type="button" className="btn btn-primary" data-autofocus onClick={onBackToMap}>
          지도로 돌아가기
        </button>
        <button type="button" className="btn" onClick={onRetry}>
          다시 도전
        </button>
      </div>
    </Modal>
  );
}
