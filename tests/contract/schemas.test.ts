// @vitest-environment node
// 작업 5: shared/schemas 를 유효·무효 표본으로 검증(pytest 쪽 test_schemas.py 와 같은 표본)
import fs from "node:fs";
import { describe, expect, it } from "vitest";
import { SCHEMA_DIR, SCHEMA_NAMES, applyPatch, compile, loadSamples, makeAjv, loadSchema, resolvePointer, objectNodePointers } from "./schemaHelpers";

const samples = loadSamples();

describe("JSON Schema 계약 (NFR-11)", () => {
  it("스키마 10개가 있고 그 밖의 스키마 파일은 없다", () => {
    const files = fs.readdirSync(SCHEMA_DIR).filter((f) => f.endsWith(".schema.json")).sort();
    expect(files).toEqual(SCHEMA_NAMES.map((n) => `${n}.schema.json`).sort());
  });

  it.each(SCHEMA_NAMES)("%s 스키마는 ajv strict 모드로 컴파일된다", (name) => {
    expect(() => makeAjv().compile(loadSchema(name))).not.toThrow();
  });

  it.each(SCHEMA_NAMES)("%s 유효 표본은 통과한다", (name) => {
    const validate = compile(name);
    const ok = validate(samples[name].valid);
    expect(validate.errors ?? []).toEqual([]);
    expect(ok).toBe(true);
  });

  const invalidCases = SCHEMA_NAMES.flatMap((name) => samples[name].invalid.map((c) => [name, c.why, c.patch] as const));
  it.each(invalidCases)("%s 무효 표본은 실패한다: %s", (name, _why, patch) => {
    const validate = compile(name);
    expect(validate(applyPatch(samples[name].valid, [...patch]))).toBe(false);
  });
});

describe("schemaHelpers", () => {
  it("applyPatch 는 원본을 바꾸지 않는다", () => {
    const doc = { a: [1, 2], b: { c: 1 } };
    const out = applyPatch(doc, [
      { op: "remove", path: "a/0" },
      { op: "set", path: "a/0", value: 9 },
      { op: "remove", path: "b/c" },
    ]);
    expect(out).toEqual({ a: [9], b: {} });
    expect(doc).toEqual({ a: [1, 2], b: { c: 1 } });
  });

  it("resolvePointer 는 없는 포인터에서 오류를 낸다", () => {
    expect(() => resolvePointer({ a: {} }, "/b")).toThrow("포인터 없음");
  });

  it("objectNodePointers 는 원시값에서 빈 목록", () => {
    expect(objectNodePointers(null)).toEqual([]);
    expect(objectNodePointers([1])).toEqual([]);
  });
});
