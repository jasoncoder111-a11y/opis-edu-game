import { readFileSync, readdirSync, statSync, existsSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

const ROOT = process.cwd();
const guide = readFileSync(join(ROOT, "docs/4-style-guide.md"), "utf-8");
const css = readFileSync(join(ROOT, "src/index.css"), "utf-8");

function stripComments(s: string): string {
  return s.replace(/\/\*[\s\S]*?\*\//g, "");
}
function themeBlock(source: string): string {
  const start = source.indexOf("@theme {");
  expect(start).toBeGreaterThan(-1);
  let depth = 0;
  for (let i = source.indexOf("{", start); i < source.length; i++) {
    if (source[i] === "{") depth++;
    if (source[i] === "}" && --depth === 0) return stripComments(source.slice(start, i + 1));
  }
  throw new Error("@theme 블록이 닫히지 않음");
}
function declarations(block: string): Map<string, string> {
  const map = new Map<string, string>();
  for (const m of block.matchAll(/(--[\w-]+)\s*:\s*([^;]+);/g)) map.set(m[1], m[2].replace(/\s+/g, " ").trim());
  return map;
}

describe("디자인 토큰 (docs/4-style-guide.md 13절)", () => {
  const guideCss = /## 13\.[\s\S]*?~~~css\n([\s\S]*?)\n~~~/.exec(guide)?.[1] ?? "";
  const expected = declarations(themeBlock(guideCss));
  const actual = declarations(themeBlock(css));

  it("13절 @theme 토큰을 하나도 빠짐없이 가지고 있다", () => {
    expect(expected.size).toBeGreaterThan(60);
    expect([...expected.keys()].filter((k) => !actual.has(k))).toEqual([]);
  });

  it("13절 토큰 값이 그대로다", () => {
    const diff = [...expected].filter(([k, v]) => actual.get(k) !== v).map(([k, v]) => `${k}: ${v} != ${actual.get(k)}`);
    expect(diff).toEqual([]);
  });

  it("13절에 없는 토큰을 @theme에 추가하지 않았다(새 색은 문서에 먼저 추가)", () => {
    expect([...actual.keys()].filter((k) => !expected.has(k))).toEqual([]);
  });

  it("유틸리티·포커스 링·고대비 규칙이 있다", () => {
    for (const u of ["rule-head", "rule-double", "hatch", "ledger"]) expect(css).toContain(`@utility ${u}`);
    expect(css).toMatch(/:focus-visible\s*{\s*outline:\s*3px solid var\(--color-focus\);\s*outline-offset:\s*2px/);
    expect(css).toContain('[data-contrast="high"]');
  });

  it("prefers-reduced-motion에서 전환·애니메이션을 끈다", () => {
    const m = /@media \(prefers-reduced-motion: reduce\)\s*{([\s\S]*?)}\s*}/.exec(css);
    expect(m?.[1]).toMatch(/transition-duration:\s*1ms !important/);
    expect(m?.[1]).toMatch(/animation-duration:\s*1ms !important/);
  });
});

function walk(dir: string, out: string[] = []): string[] {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) walk(p, out);
    else if (/\.(tsx?|css|html)$/.test(name)) out.push(p);
  }
  return out;
}

describe("임의 값·금지 클래스 검사 (13절, 14절)", () => {
  const files = [...walk(join(ROOT, "src")), join(ROOT, "index.html")];
  // index.css 의 @theme 토큰 정의는 색 값을 가진다. 클래스 안의 임의 색만 검사한다.
  const classFiles = files.filter((f) => !f.endsWith("index.css"));
  const read = (f: string) => readFileSync(f, "utf-8");

  it("src에 `bg-[#` 같은 임의 색 클래스가 없다", () => {
    const bad = classFiles.filter((f) => /-\[(#|rgb|rgba|hsl|oklch|color:)/i.test(read(f)));
    expect(bad).toEqual([]);
  });

  it("그림자·큰 둥글기·그라데이션·블러 클래스가 없다", () => {
    const pattern =
      /(^|[\s"'`:])(shadow-(sm|md|lg|xl|2xl)|rounded-(lg|xl|2xl|3xl|full)|bg-gradient-|backdrop-blur|(from|via|to)-[a-z0-9[])/;
    const bad = classFiles.filter((f) => pattern.test(read(f)));
    expect(bad).toEqual([]);
  });

  it("외부 CDN 글꼴·스타일을 쓰지 않는다", () => {
    const bad = files.filter((f) => /(fonts\.googleapis|fonts\.gstatic|cdn\.jsdelivr|unpkg\.com|@import url\(http)/.test(read(f)));
    expect(bad).toEqual([]);
  });
});

describe("자체 호스팅 글꼴 (3절)", () => {
  const fonts = [
    "PretendardVariable-subset.woff2",
    "NotoSerifKR-SemiBold-subset.woff2",
    "IBMPlexMono-Regular-latin.woff2",
    "IBMPlexMono-Medium-latin.woff2",
  ];
  it.each(fonts)("%s 가 있고 css에서 /fonts/ 로 불러온다", (name) => {
    const path = join(ROOT, "public/fonts", name);
    expect(existsSync(path)).toBe(true);
    expect(readFileSync(path).subarray(0, 4).toString("latin1")).toBe("wOF2");
    expect(css).toContain(`/fonts/${name}`);
  });

  it("크기 상한(한글 글꼴 ≤350KB, Pretendard ≤300KB, 메타 ≤25KB)", () => {
    const size = (n: string) => statSync(join(ROOT, "public/fonts", n)).size;
    expect(size(fonts[0])).toBeLessThanOrEqual(300 * 1024);
    expect(size(fonts[1])).toBeLessThanOrEqual(350 * 1024);
    expect(size(fonts[2])).toBeLessThanOrEqual(25 * 1024);
    expect(size(fonts[3])).toBeLessThanOrEqual(25 * 1024);
  });

  it.each(["OFL-Pretendard.txt", "OFL-NotoSerifKR.txt", "OFL-IBMPlexMono.txt"])("%s 에 SIL OFL 1.1 이 있다", (name) => {
    expect(readFileSync(join(ROOT, "public/fonts", name), "utf-8")).toContain("SIL OPEN FONT LICENSE Version 1.1");
  });

  it("Pretendard만 미리 불러온다(preload)", () => {
    const html = readFileSync(join(ROOT, "index.html"), "utf-8");
    expect(html.match(/rel="preload"/g)).toHaveLength(1);
    expect(html).toContain("PretendardVariable-subset.woff2");
    expect(html).toContain('lang="ko"');
  });
});
