// @vitest-environment node
import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";

// FR-44 홈 화면 설치: 매니페스트 필드와 아이콘 파일을 확인한다.
const root = path.resolve(__dirname, "..");
const pub = (rel: string) => path.join(root, "public", rel);

interface Icon { src: string; sizes: string; type: string; purpose?: string }
const manifest = JSON.parse(fs.readFileSync(pub("manifest.webmanifest"), "utf8")) as {
  name: string; short_name: string; lang: string; start_url: string; scope: string; display: string;
  theme_color: string; background_color: string; icons: Icon[];
};

function pngSize(file: string): { w: number; h: number } {
  const b = fs.readFileSync(file);
  expect(b.subarray(0, 8).toString("hex")).toBe("89504e470d0a1a0a");
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

describe("manifest.webmanifest (FR-44)", () => {
  it("필수 필드", () => {
    expect(manifest.name).toBe("브레이크포인트");
    expect(manifest.short_name.length).toBeLessThanOrEqual(12);
    expect(manifest.lang).toBe("ko");
    expect(manifest.start_url).toBe("/");
    expect(manifest.scope).toBe("/");
    expect(manifest.display).toBe("standalone");
    expect(manifest.theme_color).toBe("#2A3D9C");
    expect(manifest.background_color).toMatch(/^#[0-9A-Fa-f]{6}$/);
  });

  it("192, 512, maskable 아이콘을 선언하고 실제 PNG 크기가 같다", () => {
    const find = (size: string, purpose: string) =>
      manifest.icons.find((i) => i.sizes === size && (i.purpose ?? "any") === purpose);
    for (const icon of [find("192x192", "any"), find("512x512", "any"), find("512x512", "maskable")]) {
      expect(icon).toBeDefined();
      expect(icon!.type).toBe("image/png");
      const { w, h } = pngSize(pub(icon!.src.replace(/^\//, "")));
      expect(`${w}x${h}`).toBe(icon!.sizes);
    }
  });

  it("apple-touch-icon 은 180x180", () => {
    expect(pngSize(pub("icons/apple-touch-icon.png"))).toEqual({ w: 180, h: 180 });
  });

  it("index.html 이 매니페스트·theme-color·apple 메타를 연결한다", () => {
    const html = fs.readFileSync(path.join(root, "index.html"), "utf8");
    expect(html).toContain('rel="manifest" href="/manifest.webmanifest"');
    expect(html).toContain('name="theme-color" content="#2A3D9C"');
    expect(html).toContain('rel="apple-touch-icon" href="/icons/apple-touch-icon.png"');
    expect(html).toContain('name="apple-mobile-web-app-capable" content="yes"');
    expect(html).toContain('name="mobile-web-app-capable" content="yes"');
    expect(html).toContain('name="apple-mobile-web-app-status-bar-style"');
    expect(html).toContain("viewport-fit=cover");
  });
});
