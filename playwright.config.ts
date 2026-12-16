import { defineConfig, devices } from "@playwright/test";

// E2E 는 프로덕션 빌드(npm run build && npm start)에 대해 돈다.
// 그래야 보안 헤더(CSP)가 실제로 붙은 상태에서 화면이 깨지지 않는지 함께 확인할 수 있다(docs/3-architecture.md 10·11절).
const PORT = Number(process.env.E2E_PORT) || 4173;
const BASE_URL = `http://127.0.0.1:${PORT}`;

// 로컬 전용 우회: Playwright 가 받은 브라우저 대신 설치된 Chromium/Chrome 실행 파일을 쓰려면 경로를 넣는다.
// (예: 브라우저 내려받기가 막힌 컨테이너). 값이 없으면 Playwright 기본 브라우저를 쓴다.
const chromiumExecutable = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE;
const chromiumLaunch = chromiumExecutable ? { launchOptions: { executablePath: chromiumExecutable } } : {};

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [["list"], ["html", { open: "never" }]] : "list",
  use: {
    baseURL: BASE_URL,
    trace: "retain-on-failure",
    locale: "ko-KR",
  },
  projects: [
    { name: "mobile-chrome", use: { ...devices["Pixel 7"], ...chromiumLaunch } },
    { name: "mobile-safari", use: { ...devices["iPhone 13"] } },
    {
      name: "desktop-chrome",
      use: { ...devices["Desktop Chrome"], viewport: { width: 1280, height: 800 }, ...chromiumLaunch },
    },
  ],
  webServer: {
    command: `npm run build && PORT=${PORT} npm start`,
    url: `${BASE_URL}/api/health`,
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
  },
});
