// @vitest-environment node
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import request from "supertest";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { CONTENT_VERSION, createApp, serveDist } from "../server/app";
import { CONTENT_SECURITY_POLICY } from "../server/securityHeaders";
import { cacheControlFor } from "../server/staticCache";

// docs/3-architecture.md 11절의 CSP 원문. 서버 상수와 글자 단위로 같아야 한다.
const DOC_CSP =
  "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; media-src 'self' blob:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests";

let distDir: string;

/** 테스트용 가짜 dist/ (빌드 없이 정적 서빙·캐시 규칙만 확인한다) */
function makeFakeDist(): string {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "opis-dist-"));
  const write = (rel: string, body: string) => {
    const file = path.join(dir, rel);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, body);
  };
  write("index.html", "<!doctype html><title>골격</title><div id=root></div>");
  write("assets/index-abc123.js", "console.log(1)");
  write("data/manifest.json", "{}");
  write("audio/manifest.json", "{}");
  write("audio/sfx/click.mp3", "ID3");
  write("favicon.svg", "<svg/>");
  write("manifest.webmanifest", "{}");
  return dir;
}

function prodApp() {
  const app = createApp({ production: true });
  serveDist(app, distDir);
  return app;
}

beforeAll(() => {
  distDir = makeFakeDist();
});
afterAll(() => {
  fs.rmSync(distDir, { recursive: true, force: true });
});

describe("API", () => {
  it("GET /api/health 는 {ok: true, contentVersion} 을 돌려준다", async () => {
    const res = await request(createApp()).get("/api/health");
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ ok: true, contentVersion: CONTENT_VERSION });
  });

  it("모르는 /api 경로는 404 JSON", async () => {
    const res = await request(createApp()).get("/api/nope");
    expect(res.status).toBe(404);
    expect(res.headers["content-type"]).toMatch(/application\/json/);
    expect(res.body).toEqual({ error: "not_found" });
  });

  it("프로덕션에서도 모르는 /api 경로는 index.html 이 아니라 404 JSON", async () => {
    const res = await request(prodApp()).get("/api/missing/deep");
    expect(res.status).toBe(404);
    expect(res.body).toEqual({ error: "not_found" });
  });

  it("x-powered-by 헤더를 보내지 않는다", async () => {
    const res = await request(createApp()).get("/api/health");
    expect(res.headers["x-powered-by"]).toBeUndefined();
  });
});

describe("보안 헤더 (NFR-07, 11절)", () => {
  it("CSP 상수는 문서 11절 원문과 같고 frame-ancestors 가 없다", () => {
    expect(CONTENT_SECURITY_POLICY).toBe(DOC_CSP);
    expect(CONTENT_SECURITY_POLICY).not.toContain("frame-ancestors");
  });

  it("프로덕션 응답에 CSP·nosniff·Referrer-Policy·Permissions-Policy 가 있다", async () => {
    for (const url of ["/api/health", "/", "/assets/index-abc123.js"]) {
      const res = await request(prodApp()).get(url);
      expect(res.headers["content-security-policy"], url).toBe(DOC_CSP);
      expect(res.headers["x-content-type-options"], url).toBe("nosniff");
      expect(res.headers["referrer-policy"], url).toBe("strict-origin-when-cross-origin");
      expect(res.headers["permissions-policy"], url).toBe(
        "camera=(), microphone=(), geolocation=()",
      );
      expect(res.headers["x-frame-options"], url).toBeUndefined();
    }
  });

  it("개발 모드 응답에는 CSP 가 없다(Vite HMR 보호)", async () => {
    const res = await request(createApp({ production: false })).get("/api/health");
    expect(res.headers["content-security-policy"]).toBeUndefined();
  });

  it("옵션을 주지 않으면 개발 모드로 동작한다", async () => {
    const res = await request(createApp()).get("/api/health");
    expect(res.headers["content-security-policy"]).toBeUndefined();
  });
});

describe("정적 캐시 (8절)", () => {
  it.each([
    ["/assets/index-abc123.js", "public, max-age=31536000, immutable"],
    ["/data/manifest.json", "no-cache"],
    ["/audio/manifest.json", "no-cache"],
    ["/audio/sfx/click.mp3", "public, max-age=604800"],
    ["/", "no-cache"],
  ])("%s → %s", async (url, expected) => {
    const res = await request(prodApp()).get(url);
    expect(res.status).toBe(200);
    expect(res.headers["cache-control"]).toBe(expected);
  });

  it("규칙에 없는 파일은 express 기본값(max-age=0)을 유지한다", async () => {
    const res = await request(prodApp()).get("/favicon.svg");
    expect(res.status).toBe(200);
    expect(res.headers["cache-control"]).toBe("public, max-age=0");
  });

  it("매니페스트는 application/manifest+json, no-cache 로 서빙한다 (FR-44)", async () => {
    const res = await request(prodApp()).get("/manifest.webmanifest");
    expect(res.status).toBe(200);
    expect(res.headers["content-type"]).toMatch(/^application\/manifest\+json/);
    expect(res.headers["cache-control"]).toBe("no-cache");
    expect(cacheControlFor("/manifest.webmanifest")).toBe("no-cache");
  });

  it("cacheControlFor 경로 규칙", () => {
    expect(cacheControlFor("/assets/a.css")).toBe("public, max-age=31536000, immutable");
    expect(cacheControlFor("/data/scenarios/SCN-1.json")).toBe("no-cache");
    expect(cacheControlFor("/audio/manifest.json")).toBe("no-cache");
    expect(cacheControlFor("/audio/bgm/calm/loop.mp3")).toBe("public, max-age=604800");
    expect(cacheControlFor("/audio/sfx/readme.txt")).toBeUndefined();
    expect(cacheControlFor("/index.html")).toBe("no-cache");
    expect(cacheControlFor("/favicon.svg")).toBeUndefined();
    // Windows 경로 구분자도 같은 규칙으로 처리한다
    expect(cacheControlFor("\\assets\\a.js")).toBe("public, max-age=31536000, immutable");
  });
});

describe("SPA fallback", () => {
  it("알 수 없는 화면 경로는 index.html 을 돌려준다", async () => {
    const res = await request(prodApp()).get("/play/SCN-0001/briefing");
    expect(res.status).toBe(200);
    expect(res.headers["content-type"]).toMatch(/text\/html/);
    expect(res.text).toContain('<div id=root>');
    expect(res.headers["cache-control"]).toBe("no-cache");
  });

  it("dist/ 밖의 파일은 서빙하지 않는다", async () => {
    const res = await request(prodApp()).get("/../package.json");
    expect(res.text).not.toContain('"name": "opis-edu-game"');
  });
});
