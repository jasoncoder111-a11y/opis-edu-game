// 계약 테스트 공용 도우미: 스키마 읽기, ajv 준비, 표본 patch 적용
import fs from "node:fs";
import path from "node:path";
import { Ajv } from "ajv";

export const ROOT = path.resolve(__dirname, "..", "..");
export const SCHEMA_DIR = path.join(ROOT, "shared", "schemas");

export const SCHEMA_NAMES = [
  "manifest",
  "incidents",
  "plants",
  "principles",
  "scenarios-index",
  "scenario",
  "lessons",
  "glossary",
  "courses",
  "audio-manifest",
] as const;
export type SchemaName = (typeof SCHEMA_NAMES)[number];

export function loadSchema(name: string): Record<string, unknown> {
  return JSON.parse(fs.readFileSync(path.join(SCHEMA_DIR, `${name}.schema.json`), "utf-8"));
}

export function makeAjv(): Ajv {
  // strictRequired 만 끈다: plants 근거(evidence)의 kind 별 if/then 필수 필드가 같은 노드의 properties 에 정의돼 있어
  // ajv 가 "정의 안 된 required" 로 오인한다. 나머지 strict 검사는 그대로 둔다.
  return new Ajv({ allErrors: true, strict: true, strictRequired: false, allowUnionTypes: true });
}

export function compile(name: string) {
  return makeAjv().compile(loadSchema(name));
}

type PatchOp = { op: "set" | "remove"; path: string; value?: unknown };

export function applyPatch<T>(doc: T, patch: PatchOp[]): T {
  const out = structuredClone(doc) as unknown;
  for (const op of patch) {
    const parts = op.path.split("/");
    let parent = out as Record<string, unknown> | unknown[];
    for (const part of parts.slice(0, -1)) {
      parent = (Array.isArray(parent) ? parent[Number(part)] : parent[part]) as Record<string, unknown> | unknown[];
    }
    const last = parts[parts.length - 1];
    if (Array.isArray(parent)) {
      if (op.op === "remove") parent.splice(Number(last), 1);
      else parent[Number(last)] = op.value;
    } else if (op.op === "remove") {
      delete parent[last];
    } else {
      parent[last] = op.value;
    }
  }
  return out as T;
}

export interface SampleSet {
  valid: unknown;
  invalid: { why: string; patch: PatchOp[] }[];
}

export function loadSamples(): Record<string, SampleSet> {
  const file = path.join(ROOT, "tests", "fixtures", "schema-samples.json");
  return JSON.parse(fs.readFileSync(file, "utf-8")).samples;
}

/** JSON Pointer 로 노드를 찾는다("" 는 루트) */
export function resolvePointer(schema: unknown, pointer: string): Record<string, unknown> {
  if (pointer === "") return schema as Record<string, unknown>;
  let node = schema as Record<string, unknown>;
  for (const part of pointer.split("/").slice(1)) {
    node = node[part] as Record<string, unknown>;
    if (node === undefined) throw new Error(`포인터 없음: ${pointer}`);
  }
  return node;
}

const SKIP_KEYS = new Set(["if", "then", "else", "allOf", "anyOf", "oneOf", "not"]);

/** properties 를 가진 객체 노드의 포인터 목록(조건부 if/then 안은 제외) */
export function objectNodePointers(schema: unknown, pointer = ""): string[] {
  if (schema === null || typeof schema !== "object" || Array.isArray(schema)) return [];
  const node = schema as Record<string, unknown>;
  const found: string[] = [];
  if (node.properties && typeof node.properties === "object") found.push(pointer);
  for (const [key, value] of Object.entries(node)) {
    if (SKIP_KEYS.has(key)) continue;
    if (key === "properties" || key === "definitions") {
      for (const [child, sub] of Object.entries(value as Record<string, unknown>)) {
        found.push(...objectNodePointers(sub, `${pointer}/${key}/${child}`));
      }
    } else if (key === "items") {
      found.push(...objectNodePointers(value, `${pointer}/items`));
    }
  }
  return found;
}
