import type { PrinciplesFile } from "../../shared/types/data";

let cache: Promise<PrinciplesFile> | null = null;

/** public/data/principles.json (한수원 10원칙 정본) */
export function loadPrinciples(): Promise<PrinciplesFile> {
  cache ??= fetch("/data/principles.json").then((res) => {
    if (!res.ok) throw new Error(`principles.json ${res.status}`);
    return res.json() as Promise<PrinciplesFile>;
  });
  cache.catch(() => {
    cache = null;
  });
  return cache;
}

export function resetPrinciplesCache(): void {
  cache = null;
}
