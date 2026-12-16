import { readFileSync } from "node:fs";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { loadPlants, resetPlantsCache } from "../../src/data/plants";
import { loadPrinciples, resetPrinciplesCache } from "../../src/data/principles";
import { playCue, prefersReducedMotion, vibrate } from "../../src/lib/feedback";
import { getStars, readStars, saveStars } from "../../src/lib/stageProgress";

describe("stageProgress", () => {
  beforeEach(() => localStorage.clear());
  it("처음엔 비어 있고 저장하면 읽힌다, 더 높은 별만 남긴다", () => {
    expect(readStars()).toEqual({});
    expect(getStars("S")).toBe(0);
    expect(saveStars("S", 2)).toBe(2);
    expect(saveStars("S", 1)).toBe(2);
    expect(saveStars("S", 3)).toBe(3);
    expect(getStars("S")).toBe(3);
  });
  it("깨진 값은 무시한다", () => {
    localStorage.setItem("opis.stageStars.v1", "{not json");
    expect(readStars()).toEqual({});
    localStorage.setItem("opis.stageStars.v1", "[1]");
    expect(readStars()).toEqual({});
    localStorage.setItem("opis.stageStars.v1", JSON.stringify({ a: 3, b: 9, c: "x" }));
    expect(readStars()).toEqual({ a: 3 });
  });
  it("저장소를 못 써도 던지지 않는다", () => {
    const spy = vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new Error("quota");
    });
    expect(saveStars("S", 1)).toBe(1);
    spy.mockRestore();
  });
});

describe("feedback", () => {
  afterEach(() => vi.unstubAllGlobals());
  it("진동: 지원하면 호출, 움직임 줄이기면 건너뜀, 미지원이면 false", () => {
    const vib = vi.fn(() => true);
    vi.stubGlobal("navigator", { vibrate: vib });
    vi.stubGlobal("matchMedia", () => ({ matches: false }));
    expect(vibrate(10)).toBe(true);
    expect(vib).toHaveBeenCalledWith(10);
    vi.stubGlobal("matchMedia", () => ({ matches: true }));
    expect(prefersReducedMotion()).toBe(true);
    expect(vibrate()).toBe(false);
    vi.stubGlobal("matchMedia", () => ({ matches: false }));
    vi.stubGlobal("navigator", {});
    expect(vibrate()).toBe(false);
  });
  it("matchMedia가 없으면 움직임 줄이기가 아니다", () => {
    vi.stubGlobal("matchMedia", undefined);
    expect(prefersReducedMotion()).toBe(false);
  });
  it("소리 큐는 아무 일도 하지 않는다", () => expect(playCue("match")).toBeUndefined());
});

describe("data 로더", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    resetPlantsCache();
    resetPrinciplesCache();
  });
  const json = (file: string) => JSON.parse(readFileSync(`public/data/${file}`, "utf-8"));
  it("plants/principles를 한 번만 받는다", async () => {
    const f = vi.fn(async (url: string) => ({ ok: true, json: async () => json(url.split("/").pop()!) }));
    vi.stubGlobal("fetch", f);
    const [a, b] = await Promise.all([loadPlants(), loadPlants()]);
    expect(a).toBe(b);
    expect(a.sites.length).toBe(8);
    expect((await loadPrinciples()).principles).toHaveLength(10);
    expect(f).toHaveBeenCalledTimes(2);
  });
  it("실패하면 다음에 다시 시도한다", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: false, status: 500 })));
    await expect(loadPlants()).rejects.toThrow("500");
    await expect(loadPrinciples()).rejects.toThrow("500");
    await Promise.resolve();
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, json: async () => json("plants.json") })));
    expect((await loadPlants()).units.length).toBeGreaterThan(0);
  });
});
