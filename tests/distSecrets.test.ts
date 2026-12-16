// @vitest-environment node
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { build as viteBuild } from "vite";
import { build as esbuild } from "esbuild";
import { findSecrets, SECRET_PATTERNS } from "../scripts/check-dist-secrets";

// 실제 키처럼 보이는 문자열을 저장소에 남기지 않도록 조각을 이어 붙여 만든다.
const fakeGoogleKey = "AI" + "za" + "X".repeat(35);
const fakeElevenKey = "s" + "k_" + "0123456789abcdef".repeat(3);

const tmpDirs: string[] = [];
function tmpDir(prefix: string): string {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), prefix));
  tmpDirs.push(dir);
  return dir;
}
afterAll(() => {
  for (const d of tmpDirs) fs.rmSync(d, { recursive: true, force: true });
});

describe("findSecrets (키 패턴 검사기)", () => {
  it("다섯 가지 패턴을 정의한다", () => {
    expect(SECRET_PATTERNS.map((p) => p.name)).toEqual([
      "AIza",
      "sk_",
      "xi-api-key",
      "GEMINI_API_KEY=",
      "ELEVENLABS_API_KEY=",
    ]);
  });

  it.each([
    ["google.js", `const k="${fakeGoogleKey}"`, "AIza"],
    ["eleven.js", `fetch(u,{k:"${fakeElevenKey}"})`, "sk_"],
    ["header.js", `headers:{"xi-api-key":k}`, "xi-api-key"],
    ["env.txt", "GEMINI_API_KEY=abc", "GEMINI_API_KEY="],
    ["nested/env.map", "ELEVENLABS_API_KEY=abc", "ELEVENLABS_API_KEY="],
  ])("%s 에서 %s 패턴을 찾는다", (rel, body, pattern) => {
    const dir = tmpDir("opis-secret-");
    const file = path.join(dir, rel);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, body);
    const hits = findSecrets(dir);
    expect(hits).toHaveLength(1);
    expect(hits[0]).toMatchObject({ file: rel.split("/").join(path.sep), pattern });
  });

  it("평범한 코드의 sk_·AIza 조각은 오탐하지 않는다", () => {
    const dir = tmpDir("opis-secret-");
    fs.writeFileSync(path.join(dir, "ok.js"), "const task_id=1; mask_x(); var AIzaShort='AIza';");
    expect(findSecrets(dir)).toEqual([]);
  });

  it("없는 디렉터리는 오류를 던진다", () => {
    expect(() => findSecrets(path.join(os.tmpdir(), "opis-none-" + Date.now()))).toThrow(
      /dist 디렉터리가 없습니다/,
    );
  });
});

describe("빌드 산출물 dist/ 에 키 패턴이 없다 (BR-23, BR-34, NFR-07)", () => {
  let outDir: string;

  // 저장소의 dist/ 상태(오래됐거나 없음)에 기대지 않도록 임시 폴더에 새로 빌드한다.
  // package.json 의 build 스크립트와 같은 두 단계(vite build + esbuild 서버 번들)를 따른다.
  beforeAll(async () => {
    outDir = tmpDir("opis-build-");
    await viteBuild({ logLevel: "silent", build: { outDir, emptyOutDir: true } });
    await esbuild({
      entryPoints: ["server.ts"],
      bundle: true,
      platform: "node",
      format: "esm",
      packages: "external",
      outfile: path.join(outDir, "server.js"),
      logLevel: "silent",
    });
  }, 120_000);

  it("클라이언트 번들과 서버 번들 모두 깨끗하다", () => {
    expect(fs.existsSync(path.join(outDir, "index.html"))).toBe(true);
    expect(fs.existsSync(path.join(outDir, "server.js"))).toBe(true);
    expect(findSecrets(outDir)).toEqual([]);
  });
});
