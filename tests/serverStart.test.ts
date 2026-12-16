// @vitest-environment node
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { afterAll, describe, expect, it } from "vitest";
import { startServer, type RunningServer } from "../server/start";

const running: RunningServer[] = [];
const tmp: string[] = [];
afterAll(async () => {
  for (const r of running) await r.close();
  for (const d of tmp) fs.rmSync(d, { recursive: true, force: true });
});

describe("startServer", () => {
  it("프로덕션: dist/ 를 서빙하고 보안 헤더를 붙인다", async () => {
    const distDir = fs.mkdtempSync(path.join(os.tmpdir(), "opis-start-"));
    tmp.push(distDir);
    fs.writeFileSync(path.join(distDir, "index.html"), "<!doctype html><p>prod-index</p>");
    const r = await startServer({ port: 0, host: "127.0.0.1", production: true, distDir, hmr: false });
    running.push(r);

    const health = await fetch(`${r.url}/api/health`);
    expect(health.status).toBe(200);
    expect(health.headers.get("content-security-policy")).toContain("default-src 'self'");

    const page = await fetch(`${r.url}/archive`);
    expect(await page.text()).toContain("prod-index");
  });

  it("개발: Vite 미들웨어로 index.html 을 서빙하고 CSP 를 붙이지 않는다", async () => {
    const r = await startServer({
      port: 0,
      host: "127.0.0.1",
      production: false,
      distDir: "unused",
      hmr: false,
    });
    running.push(r);

    const page = await fetch(`${r.url}/`);
    expect(page.status).toBe(200);
    expect(page.headers.get("content-security-policy")).toBeNull();
    const html = await page.text();
    expect(html).toContain('<div id="root"></div>');
    expect(html).toContain("/@vite/client");

    const health = await fetch(`${r.url}/api/health`);
    expect((await health.json()).ok).toBe(true);
  }, 30_000);

  it("포트를 쓸 수 없으면 오류로 끝난다", async () => {
    const first = await startServer({ port: 0, host: "127.0.0.1", production: true, distDir: os.tmpdir(), hmr: false });
    running.push(first);
    const port = Number(new URL(first.url).port);
    await expect(
      startServer({ port, host: "127.0.0.1", production: true, distDir: os.tmpdir(), hmr: false }),
    ).rejects.toThrow(/EADDRINUSE/);
  });
});
