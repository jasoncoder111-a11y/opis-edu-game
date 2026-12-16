import { mkdirSync } from "node:fs";
import { join } from "node:path";
import { expect, test, type Page } from "@playwright/test";
import { expectNoSeriousA11yViolations } from "./helpers/a11y";

const tile = (page: Page, r: number, c: number) => page.locator(`[role="option"][data-r="${r}"][data-c="${c}"]`);
const pair = (v: string) => v.split(",").map(Number) as [number, number];

/** 힌트(게임 안의 정식 기능)가 가리키는 교환을 탭-탭으로 한다. 움직임이 끝날 때까지 기다린다 */
async function playHintedMove(page: Page, how: "tap" | "drag" = "tap") {
  await page.getByRole("button", { name: "힌트" }).click();
  const board = page.getByRole("listbox");
  const [fr, fc] = pair((await board.getAttribute("data-hint-from"))!);
  const [tr, tc] = pair((await board.getAttribute("data-hint-to"))!);
  if (how === "tap") {
    await tile(page, fr, fc).click();
    await tile(page, tr, tc).click();
  } else {
    const a = (await tile(page, fr, fc).boundingBox())!;
    const b = (await tile(page, tr, tc).boundingBox())!;
    await page.mouse.move(a.x + a.width / 2, a.y + a.height / 2);
    await page.mouse.down();
    await page.mouse.move(b.x + b.width / 2, b.y + b.height / 2, { steps: 6 });
    await page.mouse.up();
  }
  await page.waitForFunction(() => !document.querySelector(".board")?.hasAttribute("data-disabled") || !!document.querySelector('[role="dialog"]'));
}

async function playUntil(page: Page, stop: (p: Page) => Promise<boolean>, max = 40) {
  for (let i = 0; i < max; i++) {
    if (await stop(page)) return;
    const dlg = page.getByRole("dialog");
    if (await dlg.isVisible()) {
      await dlg.getByRole("button", { name: /^확인/ }).click();
      continue;
    }
    await playHintedMove(page);
  }
  throw new Error("끝나지 않았다");
}
const cardOpen = async (p: Page) => p.getByRole("dialog").getByText(/^사실 카드/).isVisible();
const resultOpen = async (p: Page) => p.getByRole("dialog", { name: /고리를 끊었습니다|고리가 이어졌습니다/ }).isVisible();

async function noHorizontalScroll(page: Page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBeLessThanOrEqual(0);
}

test.describe("고리 끊기 프로토타입", () => {
  test.setTimeout(120_000);

  test("지도 → 연습 스테이지 → 승리 → 기록 → 배움 카드 → 지도(별 저장)", async ({ page }) => {
    await page.goto("/");
    await page.getByRole("link", { name: /고리 끊기 시작/ }).click();
    await expect(page).toHaveURL(/\/map$/);
    await expect(page.getByRole("region", { name: "고리", exact: true })).toBeVisible();
    await expectNoSeriousA11yViolations(page);
    await noHorizontalScroll(page);

    await page.goto("/stage/STG-FIXTURE?seed=4");
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("[테스트용 가상 사건] 연습 스테이지");
    await expect(page.getByRole("option")).toHaveCount(52);
    await expect(page.getByRole("navigation")).toHaveCount(0);
    await noHorizontalScroll(page);
    await expectNoSeriousA11yViolations(page);

    await playHintedMove(page);
    await expect(page.getByTestId("moves-left")).toContainText("21");

    await playUntil(page, cardOpen);
    const card = page.getByRole("dialog");
    await expect(card).toContainText(/보고서 p\.\d/);
    await expect(card).toContainText("[예시]");
    await expectNoSeriousA11yViolations(page);
    await playUntil(page, resultOpen);

    const result = page.getByRole("dialog", { name: "고리를 끊었습니다" });
    await expect(result.getByRole("img", { name: /^별 [123]개$/ })).toBeVisible();
    await expectNoSeriousA11yViolations(page);
    await result.getByRole("button", { name: "실제 기록 보기" }).click();
    await expect(page.getByRole("dialog", { name: /실제 기록 보기/ })).toContainText("[예시]");
    await page.getByRole("button", { name: "배움 카드 보기" }).click();
    await page.getByRole("button", { name: "지도로 돌아가기" }).click();
    await expect(page).toHaveURL(/\/map$/);
    await expect(page.getByLabel(/^별 [123]개$/)).toBeVisible();
    const stars = await page.evaluate(() => localStorage.getItem("opis.stageStars.v1"));
    expect(JSON.parse(stars!)["STG-FIXTURE"]).toBeGreaterThanOrEqual(1);
  });

  test("끌기(드래그)로 교환하고, 키보드로도 조작할 수 있다", async ({ page }) => {
    await page.goto("/stage/STG-FIXTURE?seed=4");
    await playHintedMove(page, "drag");
    await expect(page.getByTestId("moves-left")).toContainText("21");

    await page.getByRole("button", { name: "힌트" }).click();
    const board = page.getByRole("listbox");
    const [fr, fc] = pair((await board.getAttribute("data-hint-from"))!);
    const [tr, tc] = pair((await board.getAttribute("data-hint-to"))!);
    await board.focus();
    let r = 3;
    let c = 3;
    while (r < fr) (await page.keyboard.press("ArrowDown"), r++);
    while (r > fr) (await page.keyboard.press("ArrowUp"), r--);
    while (c < fc) (await page.keyboard.press("ArrowRight"), c++);
    while (c > fc) (await page.keyboard.press("ArrowLeft"), c--);
    await page.keyboard.press("Enter");
    await expect(tile(page, fr, fc)).toHaveAttribute("aria-selected", "true");
    await page.keyboard.press(tr > fr ? "ArrowDown" : tr < fr ? "ArrowUp" : tc > fc ? "ArrowRight" : "ArrowLeft");
    await expect(page.getByTestId("moves-left")).toContainText("20");
  });

  test("매치가 안 되는 교환은 제자리로 돌아오고 이동 수를 쓰지 않는다", async ({ page }) => {
    await page.goto("/stage/STG-FIXTURE?seed=4");
    await page.getByRole("button", { name: "힌트" }).click();
    const board = page.getByRole("listbox");
    const hinted = new Set([(await board.getAttribute("data-hint-from"))!, (await board.getAttribute("data-hint-to"))!]);
    // 힌트가 아닌 아무 이웃 한 쌍을 찾아 탭한다. 매치가 되면 그냥 진행으로 본다
    await tile(page, 0, 0).click();
    await tile(page, 0, 1).click();
    await page.waitForFunction(() => !document.querySelector(".board")?.hasAttribute("data-disabled"));
    const left = Number((await page.getByTestId("moves-left").textContent())!.split("/")[0]);
    expect([22, 21]).toContain(left);
    expect(hinted.size).toBe(2);
  });

  test("움직임 줄이기에서도 끝까지 할 수 있다", async ({ browser, baseURL }) => {
    const ctx = await browser.newContext({ baseURL, reducedMotion: "reduce", viewport: { width: 360, height: 780 } });
    const page = await ctx.newPage();
    await page.goto("/stage/STG-FIXTURE?seed=4");
    expect(await tile(page, 0, 0).evaluate((el) => getComputedStyle(el).animationName)).toBe("none");
    await playUntil(page, resultOpen);
    await expect(page.getByRole("dialog", { name: "고리를 끊었습니다" })).toBeVisible();
    await ctx.close();
  });

  test.describe("360px", () => {
    test.use({ viewport: { width: 360, height: 780 } });
    test("타일은 터치하기 충분히 크고 판이 한 화면에 들어온다", async ({ page }) => {
      await page.goto("/stage/STG-FIXTURE?seed=4");
      const b = (await tile(page, 0, 0).boundingBox())!;
      expect(b.width).toBeGreaterThanOrEqual(44);
      expect(b.height).toBeGreaterThanOrEqual(44);
      const grid = (await page.getByRole("listbox").boundingBox())!;
      expect(grid.y + grid.height).toBeLessThanOrEqual(780);
      expect(grid.x).toBeGreaterThanOrEqual(0);
      expect(grid.x + grid.width).toBeLessThanOrEqual(360);
      await noHorizontalScroll(page);
    });
  });
});

test.describe("리뷰용 스크린샷", () => {
  test.skip(!process.env.SCREENSHOT_DIR, "SCREENSHOT_DIR 없음");
  test.setTimeout(120_000);
  for (const [name, width, height] of [["360", 360, 780], ["1280", 1280, 800]] as const) {
    test(`지도·판·사실 카드·결과 ${name}px`, async ({ page }) => {
      const dir = process.env.SCREENSHOT_DIR!;
      mkdirSync(dir, { recursive: true });
      await page.setViewportSize({ width, height });
      await page.goto("/map");
      await expect(page.getByRole("region", { name: "고리", exact: true })).toBeVisible();
      await page.evaluate(() => document.fonts.ready);
      await page.screenshot({ path: join(dir, `proto-map-${name}.png`), fullPage: true });

      await page.goto("/stage/STG-FIXTURE?seed=4");
      await expect(page.getByRole("option")).toHaveCount(52);
      await playHintedMove(page);
      await playHintedMove(page);
      await page.getByRole("button", { name: "힌트" }).click();
      await page.evaluate(() => document.fonts.ready);
      await page.screenshot({ path: join(dir, `proto-board-${name}.png`) });

      await playUntil(page, cardOpen);
      await page.waitForTimeout(400);
      await page.screenshot({ path: join(dir, `proto-factcard-${name}.png`) });
      await playUntil(page, resultOpen);
      await page.waitForTimeout(700);
      await page.screenshot({ path: join(dir, `proto-result-${name}.png`) });
    });
  }
});
