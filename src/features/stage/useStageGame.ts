import { useCallback, useEffect, useRef, useState } from "react";
import { bestMove } from "../../game/puzzle/solver";
import { allBroken, createGame, movesUntilAdvance, trySwap } from "../../game/puzzle/engine";
import { SPECIAL_LABEL } from "./TileGlyph";
import type { Block, Board, Frame, FrameKind, GameEvent, GameState, Move, Pos, StageDef } from "../../game/puzzle/types";
import { playCue, vibrate } from "../../lib/feedback";

/** 프레임 종류별 보여 주는 시간(ms) */
const STEP_MS: Record<FrameKind, number> = { swap: 150, clear: 270, fall: 300, advance: 420, reshuffle: 480 };

export interface View {
  board: Board;
  blocks: Block[];
  clearing: number[];
  breaking: string[];
}

const viewOf = (s: GameState): View => ({ board: s.board, blocks: s.blocks, clearing: [], breaking: [] });
const sleep = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

function describeEvents(events: GameEvent[], stage: StageDef): string {
  const parts: string[] = [];
  const broken = events.filter((e) => e.type === "break");
  const dmg = events.filter((e) => e.type === "damage").length - broken.length;
  if (broken.length) parts.push(`전조 블록 ${broken.length}개를 풀었습니다`);
  if (dmg > 0) parts.push(`전조 블록 ${dmg}개에 한 칸씩 금이 갔습니다`);
  for (const e of events) if (e.type === "special-created") parts.push(`${SPECIAL_LABEL[e.special]} 타일이 생겼습니다`);
  if (events.some((e) => e.type === "advance")) parts.push("전조 블록이 한 줄 내려왔습니다");
  if (events.some((e) => e.type === "reshuffle")) parts.push("움직일 곳이 없어 판을 섞었습니다");
  return parts.length ? parts.join(". ") : `${stage.kinds.length}종 타일을 정리했습니다`;
}

/**
 * 한 스테이지의 진행 상태. 게임 규칙은 src/game/puzzle 이 정하고, 여기서는
 * 계산된 프레임을 시간 순서대로 화면에 보여 주기만 한다.
 */
export function useStageGame(stage: StageDef, seed: number, stepScale: number) {
  const [game, setGame] = useState<GameState>(() => createGame(stage, seed));
  const gameRef = useRef(game);
  const [view, setView] = useState<View>(() => viewOf(game));
  const [busy, setBusy] = useState(false);
  const busyRef = useRef(false);
  const [cards, setCards] = useState<Block[]>([]);
  const [hint, setHint] = useState<Move | null>(null);
  const [message, setMessage] = useState("");
  const alive = useRef(true);
  const run = useRef(0);

  useEffect(() => {
    alive.current = true;
    return () => {
      alive.current = false;
    };
  }, []);

  const wait = useCallback((ms: number) => (ms * stepScale <= 0 ? Promise.resolve() : sleep(ms * stepScale)), [stepScale]);

  const commit = (state: GameState) => {
    gameRef.current = state;
    setGame(state);
    setView(viewOf(state));
  };

  const swap = useCallback(
    async (a: Pos, b: Pos): Promise<boolean> => {
      if (busyRef.current || gameRef.current.status !== "playing") return false;
      busyRef.current = true;
      setBusy(true);
      setHint(null);
      const current = gameRef.current;
      const mine = run.current;
      const res = trySwap(current, a, b);
      if (!res.accepted) {
        // 되돌아오는 움직임: 바꿔 보였다가 제자리로
        if (res.reason !== "not-tile" && res.reason !== "not-adjacent") {
          const flipped = current.board.map((row) => row.slice());
          [flipped[a.r][a.c], flipped[b.r][b.c]] = [flipped[b.r][b.c], flipped[a.r][a.c]];
          setView({ ...viewOf(current), board: flipped });
          playCue("reject");
          await wait(STEP_MS.swap);
          if (alive.current && run.current === mine) setView(viewOf(current));
          await wait(STEP_MS.swap);
          if (alive.current) setMessage("매치가 만들어지지 않아 제자리로 돌아왔습니다");
        }
        busyRef.current = false;
        if (alive.current) setBusy(false);
        return false;
      }
      setGame({ ...current, movesLeft: res.state.movesLeft });
      for (const f of res.frames as Frame[]) {
        if (!alive.current || run.current !== mine) return true;
        setView({ board: f.board, blocks: f.blocks, clearing: f.clearing, breaking: f.breaking });
        if (f.kind === "clear") {
          vibrate(10);
          playCue(f.breaking.length ? "break" : "match");
        } else if (f.kind === "advance") playCue("advance");
        await wait(STEP_MS[f.kind]);
      }
      if (!alive.current || run.current !== mine) return true;
      commit(res.state);
      setMessage(describeEvents(res.events, stage));
      const broken = res.events.filter((e) => e.type === "break").map((e) => res.state.blocks.find((x) => x.id === e.blockId)!);
      if (broken.length) setCards((q) => [...q, ...broken]);
      if (res.state.status === "won") playCue("win");
      if (res.state.status === "lost") playCue("fail");
      busyRef.current = false;
      setBusy(false);
      return true;
    },
    [stage, wait],
  );

  const showHint = useCallback((): Move | null => {
    if (busyRef.current) return null;
    const m = bestMove(gameRef.current);
    setHint(m);
    if (m) setMessage(`힌트: ${m.from.r + 1}행 ${m.from.c + 1}열과 ${m.to.r + 1}행 ${m.to.c + 1}열을 바꿔 보세요`);
    return m;
  }, []);

  const restart = useCallback((nextSeed: number) => {
    run.current += 1;
    const fresh = createGame(stage, nextSeed);
    busyRef.current = false;
    setBusy(false);
    setCards([]);
    setHint(null);
    setMessage("새로 시작했습니다");
    commit(fresh);
  }, [stage]);

  const dismissCard = useCallback(() => setCards((q) => q.slice(1)), []);

  return {
    game,
    view,
    busy,
    hint,
    message,
    setMessage,
    card: cards[0] ?? null,
    cardsLeft: Math.max(0, cards.length - 1),
    swap,
    showHint,
    restart,
    dismissCard,
    untilAdvance: movesUntilAdvance(game),
    aliveCount: game.blocks.filter((b) => b.hp > 0).length,
    cleared: allBroken(game),
  };
}
