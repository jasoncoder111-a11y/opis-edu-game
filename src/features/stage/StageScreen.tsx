import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router";
import type { PrinciplesFile } from "../../../shared/types/data";
import { usePageTitle } from "../../app/usePageTitle";
import { loadPrinciples } from "../../data/principles";
import { getStage } from "../../game/puzzle/stages";
import { parseSeed } from "../../game/puzzle/rng";
import { starsFor } from "../../game/puzzle/stars";
import { prefersReducedMotion } from "../../lib/feedback";
import { saveStars } from "../../lib/stageProgress";
import type { StageDef } from "../../game/puzzle/types";
import { PuzzleBoard } from "./Board";
import { FactCard } from "./FactCard";
import { Hud } from "./Hud";
import { ResultFlow } from "./ResultFlow";
import { TileGlyph } from "./TileGlyph";
import { useStageGame } from "./useStageGame";
import "./stage.css";

export interface StageScreenProps {
  /** 테스트용: 애니메이션 시간 배율(0이면 즉시) */
  stepScale?: number;
}

/** /stage/:stageId — 없는 스테이지는 안내만 보여 준다 */
export function StageScreen({ stepScale }: StageScreenProps) {
  const { stageId } = useParams();
  const stage = getStage(stageId);
  usePageTitle(stage ? stage.title : "스테이지를 찾을 수 없어요");
  if (!stage)
    return (
      <div className="flex max-w-[35rem] flex-col gap-4">
        <h1 className="font-serif text-headline font-semibold text-text">스테이지를 찾을 수 없어요</h1>
        <Link to="/map" className="text-primary underline">
          지도로 돌아가기
        </Link>
      </div>
    );
  return <StagePlay stage={stage} stepScale={stepScale} />;
}

const randomSeed = () => Math.floor(Math.random() * 2 ** 31);

function StagePlay({ stage, stepScale }: { stage: StageDef; stepScale?: number }) {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  // ?seed= 로 판을 고정할 수 있다(재현·테스트용). 없으면 무작위
  const fixedSeed = parseSeed(params.get("seed"));
  const [seed, setSeed] = useState(() => fixedSeed ?? randomSeed());
  const scale = stepScale ?? (prefersReducedMotion() ? 0.25 : 1);
  const g = useStageGame(stage, seed, scale);
  const [principles, setPrinciples] = useState<PrinciplesFile | null>(null);
  const [runKey, setRunKey] = useState(0);

  useEffect(() => {
    let live = true;
    loadPrinciples().then((p) => live && setPrinciples(p), () => undefined);
    return () => {
      live = false;
    };
  }, []);

  const status = g.game.status;
  const showResult = status !== "playing" && !g.busy && !g.card;
  useEffect(() => {
    if (status === "won") saveStars(stage.id, starsFor(g.game.movesLeft));
  }, [status, stage.id, g.game.movesLeft]);

  const restart = () => {
    const next = fixedSeed ?? randomSeed();
    setSeed(next);
    g.restart(next);
    setRunKey((k) => k + 1);
  };

  const modalOpen = showResult || !!g.card;
  const codes = stage.kinds;
  const legend = useMemo(() => codes.map((code, i) => ({ code, i, p: principles?.principles.find((x) => x.principleCode === code) })), [codes, principles]);

  return (
    <div className="stage" key={runKey}>
      <div className="stage-body" inert={modalOpen || undefined}>
        <div className="stage-layout">
        <div className="stage-main">
        <div className="stage-head">
          <Link to="/map" className="stage-back">
            ← 지도
          </Link>
          {stage.fictional && <span className="stage-fiction">가상 · 연습</span>}
          <span className="stage-count" data-testid="blocks-left">
            전조 {stage.blocks.length - g.aliveCount} / {stage.blocks.length} 해제
          </span>
        </div>
        <h1 className="stage-title">{stage.title}</h1>

        <Hud
          movesLeft={g.game.movesLeft}
          moveLimit={stage.params.moveLimit}
          untilAdvance={g.untilAdvance}
          advanceEvery={stage.params.advanceEvery}
        />

        <PuzzleBoard
          board={g.view.board}
          blocks={g.view.blocks}
          clearing={g.view.clearing}
          breaking={g.view.breaking}
          codes={codes}
          disabled={g.busy || status !== "playing"}
          hint={g.hint}
          onSwap={g.swap}
          onAnnounce={g.setMessage}
        />

        <div className="stage-actions">
          <button type="button" className="btn" onClick={() => g.showHint()} disabled={g.busy || status !== "playing"}>
            힌트
          </button>
          <button type="button" className="btn" onClick={restart}>
            처음부터
          </button>
        </div>

        <p className="stage-message" role="status" aria-live="polite">
          {g.message || "타일을 끌어서 이웃과 바꾸거나, 두 칸을 차례로 눌러 보세요."}
        </p>

        </div>
        <div className="stage-side">
        <section aria-labelledby="omens" className="stage-panel">
          <h2 id="omens" className="stage-h2">
            전조 블록
          </h2>
          <ul className="omen-list">
            {g.game.blocks.map((b) => (
              <li key={b.id} className={b.hp > 0 ? "omen" : "omen is-done"} data-code={codes[b.kind]}>
                <span className="omen-badge">{codes[b.kind]}</span>
                <span className="omen-label">{b.label}</span>
                <span className="omen-hp">{b.hp > 0 ? `${codes[b.kind]} 매치 ${b.hp}번 필요` : "해제됨"}</span>
              </li>
            ))}
          </ul>
        </section>

        <details className="stage-panel">
          <summary className="stage-summary">타일 범례</summary>
          <ul className="legend">
            {legend.map(({ code, i, p }) => (
              <li key={code} className="legend-item" data-code={code}>
                <span className="legend-tile tile-static" data-code={code}>
                  <TileGlyph shape={i} code={code} />
                </span>
                <span>
                  <strong>{code}</strong> {p ? `— ${p.statementKo}` : ""}
                </span>
              </li>
            ))}
          </ul>
        </details>
        </div>
        </div>
      </div>

      {g.card && <FactCard block={g.card} fictional={stage.fictional} remaining={g.cardsLeft} onClose={g.dismissCard} />}
      {showResult && (
        <ResultFlow stage={stage} game={g.game} principles={principles} onRetry={restart} onBackToMap={() => navigate("/map")} />
      )}
    </div>
  );
}
