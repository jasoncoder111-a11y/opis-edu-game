import path from "node:path";
import type { ServerResponse } from "node:http";

/** 해시 파일명(/assets/*)은 1년 immutable */
export const CACHE_IMMUTABLE = "public, max-age=31536000, immutable";
/** 내용이 바뀌어도 이름이 같은 파일은 매번 ETag 재검증 */
export const CACHE_REVALIDATE = "no-cache";
/** 소리 파일은 7일 */
export const CACHE_AUDIO = "public, max-age=604800";

/**
 * dist/ 기준 URL 경로에 맞는 Cache-Control 값을 돌려준다(docs/3-architecture.md 8절).
 * 규칙에 없으면 undefined — express.static 기본값을 그대로 둔다.
 * index.html 은 8절 목록에 없지만 새 배포의 해시 파일을 바로 받도록 no-cache 로 둔다.
 */
export function cacheControlFor(urlPath: string): string | undefined {
  const p = urlPath.replaceAll("\\", "/");
  if (p.startsWith("/assets/")) return CACHE_IMMUTABLE;
  if (p.startsWith("/data/")) return CACHE_REVALIDATE;
  if (p === "/audio/manifest.json") return CACHE_REVALIDATE;
  if (p.startsWith("/audio/") && p.endsWith(".mp3")) return CACHE_AUDIO;
  if (p === "/manifest.webmanifest") return CACHE_REVALIDATE;
  if (p === "/index.html") return CACHE_REVALIDATE;
  return undefined;
}

/** express.static 의 setHeaders 옵션에 넘길 함수를 만든다. */
export function staticCacheHeaders(distDir: string) {
  return (res: ServerResponse, filePath: string): void => {
    const rel = "/" + path.relative(distDir, filePath).split(path.sep).join("/");
    const value = cacheControlFor(rel);
    if (value) res.setHeader("Cache-Control", value);
  };
}
