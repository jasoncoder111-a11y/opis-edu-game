// @vitest-environment node
// 작업 5: shared/types 의 TS 타입이 JSON Schema 와 같은 필드를 갖는지 확인한다.
// 필드 목록은 shared/types/fieldSpecs.ts(FieldSpec<T> 로 tsc 가 타입과 일치를 강제)에서 온다.
import { describe, expect, it } from "vitest";
import { FIELD_SPECS } from "../../shared/types";
import { SCHEMA_NAMES, loadSchema, objectNodePointers, resolvePointer } from "./schemaHelpers";

describe("TS 타입 ⇔ JSON Schema 필드 일치", () => {
  it.each(FIELD_SPECS.map((s) => [s.schema, s.pointer || "(루트)", s.type, s] as const))(
    "%s %s ↔ %s",
    (schemaName, _p, _t, entry) => {
      const node = resolvePointer(loadSchema(schemaName), entry.pointer);
      const props = Object.keys(node.properties as Record<string, unknown>).sort();
      const required = [...((node.required as string[] | undefined) ?? [])].sort();
      expect(Object.keys(entry.fields).sort()).toEqual(props);
      const typeRequired = Object.entries(entry.fields)
        .filter(([, v]) => v === "required")
        .map(([k]) => k)
        .sort();
      expect(typeRequired).toEqual(required);
    },
  );

  it.each(SCHEMA_NAMES)("%s 의 모든 객체 노드에 대응 타입이 있다", (schemaName) => {
    const covered = new Set(FIELD_SPECS.filter((s) => s.schema === schemaName).map((s) => s.pointer));
    const nodes = objectNodePointers(loadSchema(schemaName));
    expect(nodes.filter((p) => !covered.has(p))).toEqual([]);
  });

  it("필드가 빠진 명세는 실패로 잡힌다(검사 자체의 표본)", () => {
    const node = resolvePointer(loadSchema("courses"), "/properties/courses/items");
    const props = Object.keys(node.properties as Record<string, unknown>).sort();
    const broken = { id: "required", titleKo: "required" };
    expect(Object.keys(broken).sort()).not.toEqual(props);
  });
});
