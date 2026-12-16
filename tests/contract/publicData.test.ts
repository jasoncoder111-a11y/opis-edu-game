// @vitest-environment node
// 작업 5: public/data 의 모든 JSON(과 public/audio/manifest.json)을 shared/schemas 로 검증한다(NFR-11).
// 파일이 없으면 건너뛰지 않는다. 아직 만들 작업이 남은 파일은 NOT_YET_BUILT 에 작업 번호와 함께 적고 "없음"으로 보고한다.
// NOT_YET_BUILT 에 없는 파일이 없으면 실패하고, NOT_YET_BUILT 에 있는데 파일이 생기면 목록을 고치라고 실패한다.
import fs from "node:fs";
import path from "node:path";
import { afterAll, describe, expect, it } from "vitest";
import { ROOT, compile } from "./schemaHelpers";

const PUBLIC = path.join(ROOT, "public");

/** public/ 기준 경로 → 스키마 이름 */
const EXPECTED: Record<string, string> = {
  "data/manifest.json": "manifest",
  "data/incidents.json": "incidents",
  "data/plants.json": "plants",
  "data/principles.json": "principles",
  "data/scenarios/index.json": "scenarios-index",
  "data/lessons.json": "lessons",
  "data/glossary.json": "glossary",
  "data/courses.json": "courses",
  "audio/manifest.json": "audio-manifest",
};

/** 아직 생성 작업이 끝나지 않은 파일(docs/5-plan.md 작업 번호) */
const NOT_YET_BUILT: Record<string, string> = {
  "data/manifest.json": "작업 13(CP-09 릴리스 빌드)",
  "data/incidents.json": "작업 13(CP-09 릴리스 빌드 — 사망사고 제외 작업 11 반영 뒤). 초안은 scripts/preprocess/.cache/incidents.draft.json",
  "data/plants.json": "작업 8(CP-02)",
  "data/principles.json": "작업 9(CP-03)",
  "data/scenarios/index.json": "작업 13·18(첫 릴리스)",
  "data/lessons.json": "작업 13·18(첫 릴리스)",
  "data/glossary.json": "작업 13·18(첫 릴리스)",
  "data/courses.json": "작업 13·35(코스)",
  "audio/manifest.json": "작업 39(오디오 큐 생성과 청취 검수)",
};

function schemaFor(rel: string): string | undefined {
  if (EXPECTED[rel]) return EXPECTED[rel];
  if (/^data\/scenarios\/SCN-[A-Za-z0-9-]+\.json$/.test(rel)) return "scenario";
  return undefined;
}

function listJson(dir: string, base = dir): string[] {
  if (!fs.existsSync(dir)) return [];
  return fs
    .readdirSync(dir, { withFileTypes: true })
    .flatMap((e) => {
      const full = path.join(dir, e.name);
      if (e.isDirectory()) return listJson(full, base);
      return e.name.endsWith(".json") ? [path.relative(base, full).split(path.sep).join("/")] : [];
    })
    .sort();
}

const present = [
  ...listJson(path.join(PUBLIC, "data")).map((p) => `data/${p}`),
  ...(fs.existsSync(path.join(PUBLIC, "audio", "manifest.json")) ? ["audio/manifest.json"] : []),
];
const report: string[] = [];

describe("public/ 정적 JSON 계약 검증", () => {
  it.each(Object.keys(EXPECTED))("%s: 있으면 스키마 통과, 없으면 '없음'으로 보고", (rel) => {
    const file = path.join(PUBLIC, rel);
    if (!fs.existsSync(file)) {
      expect(NOT_YET_BUILT[rel], `${rel} 이(가) 없다. 생성 작업이 끝났다면 data:build 를 다시 돌린다`).toBeDefined();
      report.push(`없음  public/${rel} — ${NOT_YET_BUILT[rel]}`);
      return;
    }
    expect(NOT_YET_BUILT[rel], `${rel} 이(가) 생겼으니 NOT_YET_BUILT 에서 뺀다`).toBeUndefined();
    const validate = compile(EXPECTED[rel]);
    const ok = validate(JSON.parse(fs.readFileSync(file, "utf-8")));
    expect(validate.errors ?? []).toEqual([]);
    expect(ok).toBe(true);
    report.push(`통과  public/${rel}`);
  });

  it("public/data 안의 모든 JSON 은 대응 스키마가 있고 통과한다", () => {
    for (const rel of present) {
      const name = schemaFor(rel);
      expect(name, `${rel} 에 대응하는 스키마가 없다`).toBeDefined();
      if (EXPECTED[rel]) continue; // 위에서 검증
      const validate = compile(name as string);
      expect(validate(JSON.parse(fs.readFileSync(path.join(PUBLIC, rel), "utf-8"))), rel).toBe(true);
      report.push(`통과  public/${rel}`);
    }
  });

  afterAll(() => {
    // 건너뛰지 않고 결과를 그대로 보여 준다
    console.info(`[계약 검증] public/ 정적 JSON\n  ${report.join("\n  ")}`);
  });
});
