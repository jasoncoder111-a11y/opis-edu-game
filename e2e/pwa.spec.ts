import { expect, test } from "@playwright/test";

// FR-44 홈 화면 설치. 설치 프롬프트 자체는 자동화할 수 없으므로 설치 조건(매니페스트·아이콘)을 확인한다.
test.describe("홈 화면 설치 (FR-44)", () => {
  test.skip(({ browserName }) => browserName !== "chromium", "chromium 프로젝트만");

  test("매니페스트 링크가 풀리고 아이콘이 받아지며 콘솔·CSP 오류가 없다", async ({ page, request }) => {
    const errors: string[] = [];
    page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
    page.on("pageerror", (e) => errors.push(e.message));

    await page.goto("/");
    const href = await page.locator('link[rel="manifest"]').getAttribute("href");
    expect(href).toBe("/manifest.webmanifest");

    const res = await request.get(href!);
    expect(res.status()).toBe(200);
    expect(res.headers()["content-type"]).toContain("application/manifest+json");
    const manifest = await res.json();
    expect(manifest.display).toBe("standalone");

    for (const icon of manifest.icons as { src: string }[]) {
      const r = await request.get(icon.src);
      expect(r.status(), icon.src).toBe(200);
      expect(r.headers()["content-type"]).toContain("image/png");
    }
    expect((await request.get("/icons/apple-touch-icon.png")).status()).toBe(200);

    await expect(page.locator('meta[name="theme-color"]')).toHaveAttribute("content", "#2A3D9C");
    await page.waitForLoadState("networkidle");
    expect(errors).toEqual([]);
  });

  test("body 에 overscroll-behavior: none 이 적용된다", async ({ page }) => {
    await page.goto("/");
    const ok = await page.evaluate(() => getComputedStyle(document.body).overscrollBehaviorY === "none");
    expect(ok).toBe(true);
  });
});
