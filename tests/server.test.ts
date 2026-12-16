// @vitest-environment node
import request from "supertest";
import { describe, expect, it } from "vitest";
import { createApp } from "../server/app";

describe("서버", () => {
  it("GET /api/health 는 ok 를 돌려준다", async () => {
    const res = await request(createApp()).get("/api/health");
    expect(res.status).toBe(200);
    expect(res.body.ok).toBe(true);
  });
  it("모르는 /api 경로는 404 JSON", async () => {
    const res = await request(createApp()).get("/api/nope");
    expect(res.status).toBe(404);
    expect(res.body.error).toBe("not_found");
  });
});
