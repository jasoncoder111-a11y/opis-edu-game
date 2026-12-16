import type { RequestHandler } from "express";

/**
 * docs/3-architecture.md 11절의 CSP 원문. 문구를 바꾸면 문서와 테스트도 함께 고친다.
 * frame-ancestors 는 AI Studio 미리보기(iframe)를 막을 수 있어 지정하지 않는다(11절, 작업 1 결정).
 */
export const CONTENT_SECURITY_POLICY = [
  "default-src 'self'",
  "script-src 'self'",
  "style-src 'self'",
  "img-src 'self' data:",
  "font-src 'self'",
  "media-src 'self' blob:",
  "connect-src 'self'",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "upgrade-insecure-requests",
].join("; ");

export const SECURITY_HEADERS: Readonly<Record<string, string>> = {
  "Content-Security-Policy": CONTENT_SECURITY_POLICY,
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "strict-origin-when-cross-origin",
  "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
};

/** 프로덕션 전용 보안 헤더 미들웨어. 개발 서버(Vite HMR)에는 붙이지 않는다. */
export function securityHeaders(): RequestHandler {
  return (_req, res, next) => {
    res.set(SECURITY_HEADERS);
    next();
  };
}
