import type { Block } from "../../game/puzzle/types";
import { Modal } from "./Modal";

export interface FactCardProps {
  block: Block;
  fictional: boolean;
  remaining: number;
  onClose: () => void;
}

/** 전조 블록이 풀리면 나오는 작은 사실 카드: 라벨과 보고서 쪽수 */
export function FactCard({ block, fictional, remaining, onClose }: FactCardProps) {
  return (
    <Modal labelledBy="fact-title" onClose={onClose}>
      <p className="modal-kicker">사실 카드{fictional ? " · 가상 예시" : ""}</p>
      <h2 id="fact-title" className="modal-title">
        {block.label}
      </h2>
      <p className="fact-page">보고서 p.{block.evidence.page}</p>
      <blockquote className="fact-quote">{block.evidence.quote}</blockquote>
      <button type="button" className="btn btn-primary" onClick={onClose} data-autofocus>
        {remaining > 0 ? `확인 (카드 ${remaining}장 더)` : "확인"}
      </button>
    </Modal>
  );
}
