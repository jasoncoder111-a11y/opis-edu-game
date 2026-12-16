// @vitest-environment node
import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";

const SCENARIO_DIR = path.join(__dirname, "fixtures", "scenarios");
const MARKER = "[테스트용 가상 사건]";

describe("테스트 픽스처 (BR-01)", () => {
  const files = fs.readdirSync(SCENARIO_DIR).filter((f) => f.endsWith(".json")).sort();

  it("가상 시나리오 픽스처가 하나 이상 있다", () => {
    expect(files).toContain("SCN-FIXTURE.json");
  });

  it.each(files)("%s 의 제목은 [테스트용 가상 사건] 으로 시작하고 ID 는 SCN-FIXTURE 계열이다", (file) => {
    const data = JSON.parse(fs.readFileSync(path.join(SCENARIO_DIR, file), "utf-8"));
    expect(data.title.startsWith(MARKER)).toBe(true);
    expect(data.scenarioId).toMatch(/^SCN-FIXTURE/);
  });
});
