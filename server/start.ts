import http from "node:http";
import type { AddressInfo } from "node:net";
import { createApp, serveDist } from "./app";

export interface StartOptions {
  port: number;
  host: string;
  /** true: dist/ 정적 서빙 + 보안 헤더. false: Vite 미들웨어(개발) */
  production: boolean;
  /** 프로덕션에서 서빙할 dist/ 경로 */
  distDir: string;
  /** 개발 모드 HMR 사용 여부(AI Studio 의 DISABLE_HMR 처리, server.ts 가 정한다) */
  hmr: boolean;
}

export interface RunningServer {
  server: http.Server;
  url: string;
  close(): Promise<void>;
}

/**
 * Express 앱을 만들어 listen 한다. server.ts 는 PORT·HOST·NODE_ENV·DISABLE_HMR 값만 정해 넘긴다.
 * 테스트에서 개발·프로덕션 두 경로를 모두 실행해 볼 수 있도록 server.ts 에서 분리했다.
 */
export async function startServer(opts: StartOptions): Promise<RunningServer> {
  const app = createApp({ production: opts.production });
  let closeVite: () => Promise<void> = async () => {};

  if (opts.production) {
    serveDist(app, opts.distDir);
  } else {
    const { createServer } = await import("vite");
    const vite = await createServer({
      server: { middlewareMode: true, hmr: opts.hmr },
      appType: "spa",
    });
    app.use(vite.middlewares);
    closeVite = () => vite.close();
  }

  const server = http.createServer(app);
  try {
    await new Promise<void>((resolve, reject) => {
      server.once("error", reject);
      server.listen(opts.port, opts.host, () => {
        server.off("error", reject);
        resolve();
      });
    });
  } catch (err) {
    await closeVite();
    throw err;
  }

  const { port } = server.address() as AddressInfo;
  return {
    server,
    url: `http://${opts.host}:${port}`,
    close: async () => {
      await new Promise<void>((resolve) => server.close(() => resolve()));
      await closeVite();
    },
  };
}
