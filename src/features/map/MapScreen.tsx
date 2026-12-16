import { useEffect, useState } from "react";
import { Link } from "react-router";
import type { PlantsFile, Unit } from "../../../shared/types/data";
import { usePageTitle } from "../../app/usePageTitle";
import { loadPlants } from "../../data/plants";
import { STAGES } from "../../game/puzzle/stages";
import { getStars } from "../../lib/stageProgress";
import "../stage/stage.css";

type Load = { state: "loading" } | { state: "error" } | { state: "ready"; plants: PlantsFile };

function starText(n: number): string {
  return n > 0 ? `${"★".repeat(n)}${"☆".repeat(3 - n)}` : "☆☆☆";
}

/** 발전소 배치도 모양의 지도. 사이트는 이름표 붙은 블록, 호기는 점선 노드. 지금은 연습 스테이지만 열려 있다 */
export function MapScreen() {
  usePageTitle("지도");
  const [load, setLoad] = useState<Load>({ state: "loading" });
  useEffect(() => {
    let live = true;
    loadPlants().then(
      (plants) => live && setLoad({ state: "ready", plants }),
      () => live && setLoad({ state: "error" }),
    );
    return () => {
      live = false;
    };
  }, []);

  const unitsOf = (plants: PlantsFile, siteId: string): Unit[] => plants.units.filter((u) => u.siteId === siteId).sort((a, b) => a.unitNo - b.unitNo);

  return (
    <div className="map">
      <div className="flex flex-col gap-2">
        <p className="font-mono text-meta font-medium text-text-muted">고리 끊기</p>
        <h1 className="font-serif text-headline font-semibold text-text">지도</h1>
        <p className="text-small text-text-secondary">사건 하나가 스테이지 하나예요. 지금은 연습 스테이지만 열려 있어요.</p>
      </div>

      <section aria-labelledby="practice" className="site site-practice">
        <h2 id="practice" className="site-name">
          연습장 <span className="stage-fiction">가상</span>
        </h2>
        {STAGES.map((stage) => (
          <Link key={stage.id} to={`/stage/${stage.id}`} className="stage-node" data-testid={`stage-${stage.id}`}>
            <span className="stage-node-badge" aria-hidden="true">
              1
            </span>
            <span>
              <span className="stage-node-title">{stage.title}</span>
              <span className="stage-node-stars" aria-label={`별 ${getStars(stage.id)}개`}>
                {starText(getStars(stage.id))}
              </span>
            </span>
          </Link>
        ))}
      </section>

      {load.state === "loading" && <p className="text-small text-text-secondary">배치도를 불러오는 중…</p>}
      {load.state === "error" && (
        <p className="text-small text-error-text" role="alert">
          발전소 배치도를 불러오지 못했어요. 연습 스테이지는 그대로 할 수 있어요.
        </p>
      )}
      {load.state === "ready" && (
        <div className="map-sheet" aria-label="발전소 배치도">
          {load.plants.sites.map((site) => (
            <section key={site.siteId} aria-labelledby={`site-${site.siteId}`} className="site" data-site={site.siteId}>
              <h2 id={`site-${site.siteId}`} className="site-name">
                {site.nameKo}
              </h2>
              <ul className="site-units" aria-label={`${site.nameKo} 호기`}>
                {unitsOf(load.plants, site.siteId).map((u) => (
                  <li key={u.unitId}>
                    <span className="node">
                      {u.unitNo}호기
                      <span className="sr-only"> 준비 중</span>
                    </span>
                  </li>
                ))}
              </ul>
              <p className="site-soon">준비 중</p>
            </section>
          ))}
        </div>
      )}
    </div>
  );
}
