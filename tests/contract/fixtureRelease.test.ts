// @vitest-environment node
// 작업 13: 가상 픽스처([테스트용 가상 사건])로 끝까지 돌린 릴리스 빌드 결과(tests/fixtures/release/data/)를
// public/data 와 같은 스키마로 검증한다. 결과 파일은 scripts/preprocess/tests/test_release.py 가 빌드 결과와 바이트 단위로 대조한다.
// 픽스처는 public/data 에 들어가지 않는다.
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { ROOT, compile } from "./schemaHelpers";

const FIXTURE = path.join(ROOT, "tests", "fixtures", "release", "data");
const PUBLIC = path.join(ROOT, "public", "data");

const SCHEMA_OF: Record<string, string> = {
  "manifest.json": "manifest",
  "incidents.json": "incidents",
  "plants.json": "plants",
  "principles.json": "principles",
  "scenarios/index.json": "scenarios-index",
  "lessons.json": "lessons",
  "glossary.json": "glossary",
  "courses.json": "courses",
};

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

function schemaFor(rel: string): string {
  return SCHEMA_OF[rel] ?? (/^scenarios\/SCN-[A-Za-z0-9-]+\.json$/.test(rel) ? "scenario" : "");
}

const files = listJson(FIXTURE);
const read = (rel: string) => fs.readFileSync(path.join(FIXTURE, rel), "utf-8");

describe("가상 픽스처 릴리스 빌드 결과 계약 검증", () => {
  it("9종 파일과 시나리오 본문이 모두 있다", () => {
    for (const rel of Object.keys(SCHEMA_OF)) expect(files).toContain(rel);
    expect(files.filter((f) => schemaFor(f) === "scenario").length).toBeGreaterThan(0);
  });

  it.each(files)("%s 이(가) 스키마를 통과한다", (rel) => {
    const name = schemaFor(rel);
    expect(name, `${rel} 에 대응하는 스키마가 없다`).not.toBe("");
    const validate = compile(name);
    const ok = validate(JSON.parse(read(rel)));
    expect(validate.errors ?? []).toEqual([]);
    expect(ok).toBe(true);
  });

  it("manifest 의 파일 목록·sha256·크기·건수가 실제 파일과 같다", () => {
    const manifest = JSON.parse(read("manifest.json"));
    const listed = manifest.files.map((f: { path: string }) => f.path).sort();
    expect(listed).toEqual(files.filter((f) => f !== "manifest.json"));
    for (const f of manifest.files) {
      const raw = fs.readFileSync(path.join(FIXTURE, f.path));
      expect(crypto.createHash("sha256").update(raw).digest("hex")).toBe(f.sha256);
      expect(raw.length).toBe(f.bytes);
    }
    expect(manifest.counts.incidents).toBe(JSON.parse(read("incidents.json")).incidents.length);
    expect(manifest.counts.scenarios).toBe(JSON.parse(read("scenarios/index.json")).scenarios.length);
  });

  it("제외 사건 ID 는 manifest.excludedIncidentIds 에만 나온다", () => {
    const manifest = JSON.parse(read("manifest.json"));
    expect(manifest.excludedIncidentIds.length).toBeGreaterThan(0);
    for (const id of manifest.excludedIncidentIds as string[]) {
      for (const rel of files.filter((f) => f !== "manifest.json")) expect(read(rel)).not.toContain(id);
    }
  });

  it("픽스처는 가상 표시가 있고 public/data 에 들어가지 않는다", () => {
    const index = JSON.parse(read("scenarios/index.json"));
    for (const s of index.scenarios) expect(s.titleKo.startsWith("[테스트용 가상 사건]")).toBe(true);
    for (const rel of listJson(PUBLIC)) {
      const text = fs.readFileSync(path.join(PUBLIC, rel), "utf-8");
      expect(text).not.toContain("테스트용 가상 사건");
      expect(text).not.toContain("fixture-1");
    }
  });
});
