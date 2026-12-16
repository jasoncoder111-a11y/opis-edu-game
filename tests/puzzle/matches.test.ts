import { describe, expect, it } from "vitest";
import { findMatches, specialFor } from "../../src/game/puzzle/matches";
import { effectArea } from "../../src/game/puzzle/specials";
import { starsFor } from "../../src/game/puzzle/stars";
import { Rng, parseSeed } from "../../src/game/puzzle/rng";
import { mkBoard } from "./helpers";

describe("Rng·시드", () => {
  it("같은 시드는 같은 수열을 낸다", () => {
    const a = new Rng(42);
    const b = new Rng(42);
    expect([a.next(), a.next(), a.int(5)]).toEqual([b.next(), b.next(), b.int(5)]);
    expect(new Rng(43).next()).not.toBe(new Rng(42).next());
  });
  it("int는 0 이상 n 미만", () => {
    const r = new Rng(7);
    for (let i = 0; i < 200; i++) {
      const v = r.int(5);
      expect(v).toBeGreaterThanOrEqual(0);
      expect(v).toBeLessThan(5);
    }
  });
  it.each([["12", 12], ["-3", -3], ["0", 0]])("parseSeed(%s)", (raw, v) => expect(parseSeed(raw)).toBe(v));
  it.each([[null], [undefined], [""], ["abc"], ["1.5"], ["12345678901234"]])("parseSeed(%s) = null", (raw) =>
    expect(parseSeed(raw as string | null | undefined)).toBeNull(),
  );
});

describe("findMatches", () => {
  it("바탕 무늬에는 매치가 없다", () => expect(findMatches(mkBoard([]))).toEqual([]));

  it("가로 3개", () => {
    const g = findMatches(mkBoard([[0, 0, 4], [0, 1, 4], [0, 2, 4]], [], true)).find((m) => m.kind === 4)!;
    expect(g.shape).toBe("line3");
    expect(g.orientation).toBe("h");
    expect(g.cells).toHaveLength(3);
    expect(specialFor(g)).toBeNull();
  });

  it("세로 4개는 점검 라인(세로)을 만든다", () => {
    const g = findMatches(mkBoard([[2, 0, 4], [3, 0, 4], [4, 0, 4], [5, 0, 4]], [], true)).find((m) => m.cells.length === 4)!;
    expect(g.shape).toBe("line4");
    expect(g.orientation).toBe("v");
    expect(specialFor(g)).toBe("line-col");
  });

  it("가로 4개는 점검 라인(가로)", () => {
    const g = findMatches(mkBoard([[7, 0, 1], [7, 1, 1], [7, 2, 1], [7, 3, 1]], [], true)).find((m) => m.cells.length === 4)!;
    expect(specialFor(g)).toBe("line-row");
  });

  it("5개 줄은 작업 중지", () => {
    const g = findMatches(mkBoard([[0, 0, 4], [0, 1, 4], [0, 2, 4], [0, 3, 4], [0, 4, 4]], [], true)).find((m) => m.kind === 4)!;
    expect(g.shape).toBe("line5");
    expect(specialFor(g)).toBe("stop");
  });

  it("L자와 T자와 십자는 한 묶음이며 작업 중지, 겹친 칸이 기준점", () => {
    const L = findMatches(mkBoard([[3, 3, 4], [3, 4, 4], [3, 5, 4], [4, 3, 4], [5, 3, 4]], [], true)).find((m) => m.kind === 4)!;
    expect(L.shape).toBe("lt");
    expect(L.cells).toHaveLength(5);
    expect(L.pivot).toEqual({ r: 3, c: 3 });
    expect(specialFor(L)).toBe("stop");
    const T = findMatches(mkBoard([[3, 2, 4], [3, 3, 4], [3, 4, 4], [4, 3, 4], [5, 3, 4]], [], true)).find((m) => m.kind === 4)!;
    expect(T.shape).toBe("lt");
    expect(T.pivot).toEqual({ r: 3, c: 3 });
    const X = findMatches(mkBoard([[3, 2, 4], [3, 3, 4], [3, 4, 4], [2, 3, 4], [4, 3, 4]], [], true)).find((m) => m.kind === 4)!;
    expect(X.cells).toHaveLength(5);
  });

  it("서로 다른 종류와 떨어진 줄은 따로 센다", () => {
    const gs = findMatches(mkBoard([[0, 0, 4], [0, 1, 4], [0, 2, 4], [7, 4, 3], [7, 5, 3], [7, 6, 3]], [], true));
    expect(gs.filter((g) => g.shape === "line3").length).toBeGreaterThanOrEqual(2);
  });

  it("빈 칸(블록 자리)에서는 줄이 끊긴다", () => {
    const b = mkBoard([[0, 0, 4], [0, 1, 4], [0, 3, 4]], [], true);
    b[0][2] = null;
    expect(findMatches(b)).toEqual([]);
  });
});

describe("특수 효과 범위·별", () => {
  it("점검 라인은 한 줄 전체", () => {
    expect(effectArea({ r: 2, c: 3 }, "line-row")).toHaveLength(7);
    expect(effectArea({ r: 2, c: 3 }, "line-col")).toHaveLength(8);
  });
  it("작업 중지는 3×3이고 모서리에서는 잘린다", () => {
    expect(effectArea({ r: 3, c: 3 }, "stop")).toHaveLength(9);
    expect(effectArea({ r: 0, c: 0 }, "stop")).toHaveLength(4);
  });
  it.each([[22, 3], [8, 3], [7, 2], [4, 2], [3, 1], [0, 1]])("남은 이동 %i → 별 %i", (left, stars) => expect(starsFor(left)).toBe(stars));
});
