import path from "node:path";
import { fileURLToPath } from "node:url";
import { startServer } from "./server/start";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT) || 3000;
const HOST = "0.0.0.0";

async function main() {
  await startServer({
    port: PORT,
    host: HOST,
    // 프로덕션: 번들 후 dist/server.js 기준으로 dist/ 를 서빙하고 보안 헤더(CSP 등)를 붙인다
    // 개발: Vite 미들웨어 모드로 SPA 를 서빙한다(CSP 없음, docs/3-architecture.md 11절)
    production: process.env.NODE_ENV === "production",
    distDir: __dirname,
    // AI Studio가 관리하는 DISABLE_HMR 처리를 유지한다(CLAUDE.md 6장 8번)
    hmr: process.env.DISABLE_HMR !== "true",
  });
  console.log(`opis-edu-game: http://localhost:${PORT}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
