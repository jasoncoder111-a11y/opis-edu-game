import express, { type Express } from "express";
import path from "node:path";

export const CONTENT_VERSION = "skeleton";

/** API 라우트만 붙인 Express 앱. 정적 서빙과 Vite는 server.ts가 붙인다. */
export function createApp(): Express {
  const app = express();
  app.disable("x-powered-by");

  app.get("/api/health", (_req, res) => {
    res.json({ ok: true, contentVersion: CONTENT_VERSION });
  });
  app.use("/api", (_req, res) => {
    res.status(404).json({ error: "not_found" });
  });
  return app;
}

/** 프로덕션: dist/만 정적 서빙하고 그 밖의 GET은 index.html로 보낸다(SPA fallback). */
export function serveDist(app: Express, distDir: string): void {
  app.use(express.static(distDir, { index: false }));
  app.get("/{*splat}", (_req, res) => {
    res.sendFile(path.join(distDir, "index.html"));
  });
}
