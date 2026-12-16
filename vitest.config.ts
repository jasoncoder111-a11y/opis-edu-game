import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

// 레이어별 커버리지 기준(CLAUDE.md 8장, docs/3-architecture.md 10절).
// 기준을 낮춰 통과시키지 않는다. 글롭에 맞는 파일이 아직 없으면 그 기준은 검사하지 않는다.
const LOGIC = { lines: 90 };
const SERVER = { lines: 80 };
const UI = { lines: 70 };

export default defineConfig({
  plugins: [react()],
  test: {
    environment: "jsdom",
    setupFiles: ["./tests/setup.ts"],
    include: ["tests/**/*.test.{ts,tsx}"],
    coverage: {
      provider: "v8",
      include: ["src/**/*.{ts,tsx}", "server/**/*.ts", "server.ts", "shared/**/*.ts"],
      exclude: ["src/main.tsx", "src/**/*.d.ts", "shared/**/*.d.ts"],
      reporter: ["text", "html", "json-summary"],
      thresholds: {
        // 게임 로직·데이터·공용: 디렉터리마다 90%
        "src/game/**": LOGIC,
        "src/data/**": LOGIC,
        "src/lib/**": LOGIC,
        "shared/**": LOGIC,
        // 서버: server.ts 와 server/ 를 한 레이어로 묶어 80%
        "{server.ts,server/**}": SERVER,
        // UI 컴포넌트·화면: 디렉터리마다 70%
        "src/components/**": UI,
        "src/features/**": UI,
        "src/app/**": UI,
      },
    },
  },
});
