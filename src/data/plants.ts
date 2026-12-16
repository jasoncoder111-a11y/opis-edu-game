import type { PlantsFile } from "../../shared/types/data";

let cache: Promise<PlantsFile> | null = null;

/** public/data/plants.json 을 한 번만 읽는다(런타임에 PDF나 OPIS 사이트를 읽지 않는다) */
export function loadPlants(): Promise<PlantsFile> {
  cache ??= fetch("/data/plants.json").then((res) => {
    if (!res.ok) throw new Error(`plants.json ${res.status}`);
    return res.json() as Promise<PlantsFile>;
  });
  cache.catch(() => {
    cache = null; // 실패하면 다음에 다시 시도
  });
  return cache;
}

export function resetPlantsCache(): void {
  cache = null;
}
