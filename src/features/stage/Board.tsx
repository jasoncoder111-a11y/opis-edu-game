import { useMemo, useRef, useState, type CSSProperties } from "react";
import { COLS, ROWS, type Block, type Board as BoardData, type Move, type Pos, type Tile } from "../../game/puzzle/types";
import { playCue } from "../../lib/feedback";
import { SPECIAL_LABEL, TileGlyph } from "./TileGlyph";

export interface BoardProps {
  board: BoardData;
  blocks: Block[];
  clearing: number[];
  breaking: string[];
  /** 스테이지의 원칙 코드 5종(종류 인덱스 → 코드) */
  codes: string[];
  disabled: boolean;
  hint: Move | null;
  onSwap: (a: Pos, b: Pos) => void;
  onAnnounce?: (message: string) => void;
}

const DIRS: Record<string, Pos> = {
  ArrowUp: { r: -1, c: 0 },
  ArrowDown: { r: 1, c: 0 },
  ArrowLeft: { r: 0, c: -1 },
  ArrowRight: { r: 0, c: 1 },
};
const clamp = (p: Pos): Pos => ({ r: Math.min(ROWS - 1, Math.max(0, p.r)), c: Math.min(COLS - 1, Math.max(0, p.c)) });
const same = (a: Pos | null, b: Pos | null) => !!a && !!b && a.r === b.r && a.c === b.c;
const posStyle = (r: number, c: number, drop?: number) => ({ "--r": r, "--c": c, ...(drop ? { "--drop": drop } : {}) }) as CSSProperties;

interface Placed {
  tile: Tile;
  r: number;
  c: number;
}

/** 7×8 판. 타일은 id 순서로 그려 DOM 이 바뀌지 않게 하고, 위치는 transform 으로만 움직인다 */
export function PuzzleBoard({ board, blocks, clearing, breaking, codes, disabled, hint, onSwap, onAnnounce }: BoardProps) {
  const gridRef = useRef<HTMLDivElement>(null);
  const [cursor, setCursor] = useState<Pos>({ r: 3, c: 3 });
  const [selected, setSelected] = useState<Pos | null>(null);
  const [focused, setFocused] = useState(false);
  const drag = useRef<{ x: number; y: number; at: Pos; done: boolean } | null>(null);

  const placed = useMemo(() => {
    const out: Placed[] = [];
    board.forEach((row, r) => row.forEach((tile, c) => tile && out.push({ tile, r, c })));
    return out.sort((a, b) => a.tile.id - b.tile.id);
  }, [board]);
  const clearingSet = useMemo(() => new Set(clearing), [clearing]);
  const shownBlocks = blocks.filter((b) => b.hp > 0 || breaking.includes(b.id));

  const describe = (p: Pos): string => {
    const blk = blocks.find((b) => b.hp > 0 && b.r === p.r && b.c === p.c);
    if (blk) return `${p.r + 1}행 ${p.c + 1}열, 전조 블록: ${blk.label}, ${codes[blk.kind]} 매치 필요, 남은 ${blk.hp}`;
    const t = board[p.r][p.c];
    if (!t) return `${p.r + 1}행 ${p.c + 1}열, 빈칸`;
    return `${p.r + 1}행 ${p.c + 1}열, ${codes[t.kind]}${t.special ? `, ${SPECIAL_LABEL[t.special]}` : ""}`;
  };

  const trySwapWith = (from: Pos, to: Pos) => {
    setSelected(null);
    if (disabled) return;
    playCue("swap");
    onSwap(from, to);
  };

  /** 탭: 첫 탭은 선택, 이웃을 탭하면 교환, 이웃이 아니면 선택 이동, 같은 칸이면 선택 해제 */
  const tapAt = (p: Pos) => {
    setCursor(p);
    if (disabled || !board[p.r][p.c]) return;
    if (!selected || same(selected, p)) {
      setSelected(same(selected, p) ? null : p);
      if (!same(selected, p)) playCue("select");
      return;
    }
    if (Math.abs(selected.r - p.r) + Math.abs(selected.c - p.c) === 1) trySwapWith(selected, p);
    else setSelected(p);
  };

  const cellOf = (target: EventTarget | null): Pos | null => {
    const el = (target as Element | null)?.closest?.("[data-r]") as HTMLElement | null;
    return el ? { r: Number(el.dataset.r), c: Number(el.dataset.c) } : null;
  };

  const onPointerDown = (e: React.PointerEvent) => {
    const at = cellOf(e.target);
    if (!at) return;
    drag.current = { x: e.clientX, y: e.clientY, at, done: false };
    try {
      gridRef.current?.setPointerCapture?.(e.pointerId);
    } catch {
      /* 합성 이벤트 등 캡처할 수 없는 포인터는 무시 */
    }
    gridRef.current?.focus({ preventScroll: true });
  };
  const onPointerMove = (e: React.PointerEvent) => {
    const d = drag.current;
    if (!d || d.done) return;
    const size = (gridRef.current?.clientWidth ?? 0) / COLS;
    const dx = e.clientX - d.x;
    const dy = e.clientY - d.y;
    if (Math.max(Math.abs(dx), Math.abs(dy)) <= size * 0.3) return;
    d.done = true;
    const horizontal = Math.abs(dx) >= Math.abs(dy);
    const to = { r: d.at.r + (horizontal ? 0 : Math.sign(dy)), c: d.at.c + (horizontal ? Math.sign(dx) : 0) };
    if (to.r < 0 || to.r >= ROWS || to.c < 0 || to.c >= COLS) return;
    setCursor(to);
    if (board[d.at.r][d.at.c] && board[to.r][to.c]) trySwapWith(d.at, to);
  };
  const onPointerUp = () => {
    const d = drag.current;
    drag.current = null;
    if (d && !d.done) tapAt(d.at);
  };

  const onKeyDown = (e: React.KeyboardEvent) => {
    const dir = DIRS[e.key];
    if (dir) {
      e.preventDefault();
      if (selected) {
        const to = { r: selected.r + dir.r, c: selected.c + dir.c };
        if (to.r < 0 || to.r >= ROWS || to.c < 0 || to.c >= COLS) return;
        setCursor(to);
        if (board[to.r][to.c]) trySwapWith(selected, to);
        return;
      }
      const next = clamp({ r: cursor.r + dir.r, c: cursor.c + dir.c });
      setCursor(next);
      onAnnounce?.(describe(next));
    } else if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      if (disabled || !board[cursor.r][cursor.c]) return;
      if (selected) setSelected(null);
      else {
        setSelected(cursor);
        playCue("select");
        onAnnounce?.(`${describe(cursor)} 선택. 방향키로 바꿀 이웃을 고르세요`);
      }
    } else if (e.key === "Escape" && selected) {
      e.stopPropagation();
      setSelected(null);
    }
  };

  const cursorTile = board[cursor.r][cursor.c];
  const isHint = (p: Pos) => !!hint && (same(hint.from, p) || same(hint.to, p));

  return (
    <div className="board" data-disabled={disabled || undefined}>
      <span className="board-clip" aria-hidden="true" />
      <div
        ref={gridRef}
        className="board-grid"
        role="listbox"
        aria-label="퍼즐판. 방향키로 칸을 옮기고 Enter 로 고른 뒤 방향키로 바꿉니다"
        aria-orientation="horizontal"
        aria-activedescendant={cursorTile ? `tile-${cursorTile.id}` : undefined}
        tabIndex={0}
        data-hint-from={hint ? `${hint.from.r},${hint.from.c}` : undefined}
        data-hint-to={hint ? `${hint.to.r},${hint.to.c}` : undefined}
        onFocus={() => {
          setFocused(true);
          onAnnounce?.(describe(cursor));
        }}
        onBlur={() => setFocused(false)}
        onKeyDown={onKeyDown}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={onPointerUp}
        onPointerCancel={() => (drag.current = null)}
      >
        {placed.map(({ tile, r, c }) => {
          const cls = ["tile"];
          if (tile.special) cls.push("is-special");
          if (clearingSet.has(tile.id)) cls.push("is-clearing");
          if (same(selected, { r, c })) cls.push("is-selected");
          if (isHint({ r, c })) cls.push("is-hint");
          return (
            <div
              key={tile.id}
              id={`tile-${tile.id}`}
              role="option"
              aria-selected={same(selected, { r, c })}
              aria-label={describe({ r, c })}
              className={cls.join(" ")}
              data-r={r}
              data-c={c}
              data-code={codes[tile.kind]}
              data-special={tile.special}
              style={posStyle(r, c, Math.min(r + 1, 4))}
            >
              <TileGlyph shape={tile.kind} code={codes[tile.kind]} special={tile.special} />
            </div>
          );
        })}
        {shownBlocks.map((b) => (
          <div
            key={b.id}
            className={breaking.includes(b.id) ? "block is-breaking" : "block"}
            data-r={b.r}
            data-c={b.c}
            data-block={b.id}
            data-code={codes[b.kind]}
            data-hp={b.hp}
            aria-hidden="true"
            style={posStyle(b.r, b.c)}
          >
            <TileGlyph shape={b.kind} code={codes[b.kind]} outline />
            <span className="block-pips">
              {Array.from({ length: b.maxHp }, (_, i) => (
                <span key={i} className={i < b.hp ? "pip is-on" : "pip"} />
              ))}
            </span>
          </div>
        ))}
        {focused && <span className="cursor" aria-hidden="true" style={posStyle(cursor.r, cursor.c)} />}
      </div>
    </div>
  );
}
