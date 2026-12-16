import path from "node:path";
import { fileURLToPath } from "node:url";
import { createApp, serveDist } from "./server/app";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT) || 3000;
const HOST = "0.0.0.0";

async function main() {
  const app = createApp();

  if (process.env.NODE_ENV === "production") {
    // 번들 후 dist/server.js 기준으로 dist/ 를 서빙한다
    serveDist(app, __dirname);
  } else {
    const { createServer } = await import("vite");
    const vite = await createServer({
      server: { middlewareMode: true, hmr: process.env.DISABLE_HMR !== "true" },
      appType: "spa",
    });
    app.use(vite.middlewares);
  }

  app.listen(PORT, HOST, () => {
    console.log(`opis-edu-game: http://localhost:${PORT}`);
  });
}

main();
