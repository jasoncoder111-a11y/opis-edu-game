import { expect, test } from "@playwright/test";
import { expectNoSeriousA11yViolations } from "./helpers/a11y";

test.describe("골격 화면 스모크", () => {
  test("골격 화면이 뜨고 콘솔 오류(CSP 위반 포함)가 없다", async ({ page }) => {
    const errors: string[] = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") errors.push(msg.text());
    });
    page.on("pageerror", (err) => errors.push(err.message));

    const res = await page.goto("/");
    expect(res?.status()).toBe(200);
    // 프로덕션 서버에 대해 돌고 있는지 확인(CSP 가 있어야 한다)
    expect(res?.headers()["content-security-policy"]).toContain("default-src 'self'");

    await expect(page.getByRole("heading", { level: 1, name: "브레이크포인트" })).toBeVisible();
    await expect(page.getByText("opis-edu-game 골격")).toBeVisible();
    await expect(page.locator("html")).toHaveAttribute("lang", "ko");
    expect(errors).toEqual([]);
  });

  test("가로 스크롤이 생기지 않는다", async ({ page }) => {
    await page.goto("/");
    const overflow = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(overflow).toBeLessThanOrEqual(0);
  });

  test("SPA fallback: 깊은 경로도 같은 화면을 돌려준다", async ({ page }) => {
    await page.goto("/play/SCN-FIXTURE/briefing");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  });

  test("접근성: serious·critical 위반 0건", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    await expectNoSeriousA11yViolations(page);
  });
});
