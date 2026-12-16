import { mkdirSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "@playwright/test";
import { expectNoSeriousA11yViolations } from "./helpers/a11y";

const TABS = ["홈", "도감", "아카이브", "설정"];
const ROUTES = [
  "/", "/welcome", "/play/SCN-FIXTURE", "/collection", "/collection/PA", "/principles", "/principles/PA",
  "/archive", "/archive/INC-1", "/courses/C-1", "/settings", "/about",
];

async function noHorizontalScroll(page: import("@playwright/test").Page) {
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  expect(overflow).toBeLessThanOrEqual(0);
}

test.describe("360px: 하단 색인 탭", () => {
  test.use({ viewport: { width: 360, height: 780 } });

  test("탭 4개가 화면 아래에 글자로 보이고 누를 수 있다", async ({ page }) => {
    await page.goto("/");
    const nav = page.getByRole("navigation", { name: "주 메뉴" });
    await expect(nav).toBeVisible();
    const links = nav.getByRole("link");
    await expect(links).toHaveText(TABS);

    const navBox = (await nav.boundingBox())!;
    expect(navBox.width).toBeCloseTo(360, 0);
    expect(navBox.y + navBox.height).toBeCloseTo(780, 0);
    for (const link of await links.all()) {
      const b = (await link.boundingBox())!;
      expect(b.height).toBeGreaterThanOrEqual(44);
      expect(b.width).toBeGreaterThanOrEqual(44);
    }
    await expect(nav.getByRole("link", { name: "홈" })).toHaveAttribute("aria-current", "page");

    for (const [label, h1] of [["도감", "도감"], ["아카이브", "아카이브"], ["설정", "설정"], ["홈", "홈"]]) {
      await nav.getByRole("link", { name: label }).click();
      await expect(page.getByRole("heading", { level: 1, name: h1 })).toBeVisible();
      await expect(nav.getByRole("link", { name: label })).toHaveAttribute("aria-current", "page");
    }
    await noHorizontalScroll(page);
  });

  test("본문 마지막 줄이 고정 탭에 가려지지 않는다", async ({ page }) => {
    await page.goto("/");
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    const last = (await page.locator("main ol li").last().boundingBox())!;
    const nav = (await page.getByRole("navigation").boundingBox())!;
    expect(last.y + last.height).toBeLessThanOrEqual(nav.y);
  });

  test("접근성: 모든 경로 serious·critical 위반 0건", async ({ page }) => {
    for (const path of ROUTES) {
      await page.goto(path);
      await expect(page.getByRole("heading", { level: 1 })).toHaveCount(1);
      await expectNoSeriousA11yViolations(page);
      await noHorizontalScroll(page);
    }
  });

  test("플레이 중에는 탭이 없다", async ({ page }) => {
    await page.goto("/play/SCN-FIXTURE");
    await expect(page.getByRole("navigation")).toHaveCount(0);
  });
});

test.describe("1280px: 왼쪽 레일", () => {
  test.use({ viewport: { width: 1280, height: 800 } });

  test("탭이 왼쪽 레일로 세로 배치되고 본문은 오른쪽에 있다", async ({ page }) => {
    await page.goto("/");
    const nav = page.getByRole("navigation", { name: "주 메뉴" });
    await expect(nav.getByRole("link")).toHaveText(TABS);
    const navBox = (await nav.boundingBox())!;
    expect(navBox.x).toBe(0);
    expect(navBox.width).toBeLessThan(300);
    expect(navBox.height).toBeGreaterThanOrEqual(780);
    const ys = await Promise.all((await nav.getByRole("link").all()).map(async (l) => (await l.boundingBox())!.y));
    expect(ys).toEqual([...ys].sort((a, b) => a - b));
    expect(new Set(ys).size).toBe(4);
    const main = (await page.getByRole("main").boundingBox())!;
    expect(main.x).toBeGreaterThanOrEqual(navBox.x + navBox.width);
    await noHorizontalScroll(page);
  });

  test("접근성: 홈·도감·설정 serious·critical 위반 0건", async ({ page }) => {
    for (const path of ["/", "/collection", "/settings", "/archive/INC-1"]) {
      await page.goto(path);
      await expectNoSeriousA11yViolations(page);
    }
  });
});

test.describe("셸 공통", () => {
  test("키보드 포커스 링: 3px 먹색, 간격 2px", async ({ page }) => {
    await page.goto("/");
    await page.keyboard.press("Tab"); // 본문 건너뛰기
    await page.keyboard.press("Tab"); // 첫 탭(홈)
    const style = await page.evaluate(() => {
      const el = document.activeElement as HTMLElement;
      const cs = getComputedStyle(el);
      return { w: cs.outlineWidth, off: cs.outlineOffset, st: cs.outlineStyle, color: cs.outlineColor, tag: el.tagName };
    });
    expect(style.tag).toBe("A");
    expect(style).toMatchObject({ w: "3px", off: "2px", st: "solid", color: "rgb(26, 29, 33)" });
  });

  test("본문으로 건너뛰기 링크가 첫 Tab 에 나타난다", async ({ page }) => {
    await page.goto("/");
    await page.keyboard.press("Tab");
    const skip = page.getByRole("link", { name: "본문으로 건너뛰기" });
    await expect(skip).toBeFocused();
    await expect(skip).toBeVisible();
  });

  test("lang=ko, 랜드마크, 글꼴이 같은 출처에서 로드된다", async ({ page }) => {
    const external: string[] = [];
    const fontResponses: string[] = [];
    page.on("request", (r) => {
      if (!r.url().startsWith("http://127.0.0.1")) external.push(r.url());
    });
    page.on("response", (r) => {
      if (r.url().includes("/fonts/") && r.status() === 200) fontResponses.push(r.url().split("/").pop()!);
    });
    await page.goto("/");
    await expect(page.locator("html")).toHaveAttribute("lang", "ko");
    for (const role of ["banner", "navigation", "main"] as const) await expect(page.getByRole(role)).toHaveCount(1);
    await page.evaluate(() => document.fonts.ready);
    const loaded = await page.evaluate(() => ({
      sans: document.fonts.check('16px "Pretendard Variable"'),
      serif: document.fonts.check('600 20px "Noto Serif KR"'),
      mono: document.fonts.check('500 13px "IBM Plex Mono"'),
    }));
    expect(loaded).toEqual({ sans: true, serif: true, mono: true });
    expect(fontResponses).toEqual(expect.arrayContaining(["PretendardVariable-subset.woff2", "NotoSerifKR-SemiBold-subset.woff2"]));
    expect(external).toEqual([]);
  });

  test("prefers-reduced-motion: 전환이 꺼진다", async ({ browser, baseURL }) => {
    const normal = await browser.newContext({ baseURL, reducedMotion: "no-preference" });
    const reduced = await browser.newContext({ baseURL, reducedMotion: "reduce" });
    const read = async (ctx: typeof normal) => {
      const page = await ctx.newPage();
      await page.goto("/");
      const v = await page.getByRole("navigation").getByRole("link", { name: "도감" }).evaluate((el) => getComputedStyle(el).transitionDuration);
      await ctx.close();
      return parseFloat(v);
    };
    expect(await read(normal)).toBeCloseTo(0.12, 2);
    expect(await read(reduced)).toBeLessThanOrEqual(0.001);
  });

  test("그림자와 둥근 모서리가 없다(기록철: 괘선·직각)", async ({ page }) => {
    await page.goto("/");
    const bad = await page.evaluate(() =>
      [...document.querySelectorAll("main *, header, nav, nav *")].filter((el) => {
        const cs = getComputedStyle(el);
        return cs.boxShadow !== "none" || parseFloat(cs.borderTopLeftRadius) > 2;
      }).length,
    );
    expect(bad).toBe(0);
  });
});

// 스크린샷은 SCREENSHOT_DIR 이 있을 때만 저장한다(리뷰용, 14절 점검표)
test.describe("리뷰용 스크린샷", () => {
  test.skip(!process.env.SCREENSHOT_DIR, "SCREENSHOT_DIR 없음");
  for (const [name, width, height] of [["360", 360, 780], ["1280", 1280, 800]] as const) {
    test(`홈 ${name}px`, async ({ page }) => {
      await page.setViewportSize({ width, height });
      await page.goto("/");
      await page.evaluate(() => document.fonts.ready);
      const dir = process.env.SCREENSHOT_DIR!;
      mkdirSync(dir, { recursive: true });
      await page.screenshot({ path: join(dir, `task4-home-${name}.png`), fullPage: true });
    });
  }
});
