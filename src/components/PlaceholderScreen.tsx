import { usePageTitle } from "../app/usePageTitle";

export interface PlaceholderScreenProps {
  /** 화면 제목(h1) */
  title: string;
  /** PRD 화면 ID(예: SCR-09). 여러 화면에 걸치면 "SCR-03~08"처럼 적는다 */
  screenId: string;
  /** 라우트 패턴(docs/3-architecture.md 7.1절) */
  route: string;
  /** URL 매개변수(있을 때만 표시) */
  params?: Record<string, string | undefined>;
}

/**
 * 아직 만들지 않은 화면의 빈 양식(docs/4-style-guide.md 8절 "빈 상태").
 * 아이콘·일러스트 없이 괘선 2~3줄과 한 줄 설명만 둔다.
 */
export function PlaceholderScreen({ title, screenId, route, params }: PlaceholderScreenProps) {
  usePageTitle(title);
  const shown = Object.entries(params ?? {}).filter(([, v]) => v);
  return (
    <div className="flex max-w-[35rem] flex-col gap-4">
      <p className="font-mono text-meta font-medium text-text-muted">
        {screenId} · {route}
      </p>
      <h1 className="font-serif text-headline font-semibold text-text">{title}</h1>
      <section className="rule-head border-x border-b border-border bg-surface px-4 py-4">
        <p className="text-small text-text-secondary">이 화면은 아직 비어 있어요. 이후 작업에서 채워요.</p>
        {shown.length > 0 && (
          <dl className="mt-3 border-t border-border">
            {shown.map(([k, v]) => (
              <div key={k} className="flex gap-3 border-b border-border py-2">
                <dt className="w-24 shrink-0 font-mono text-meta font-medium text-text-muted">{k}</dt>
                <dd className="font-mono text-meta font-medium text-text">{v}</dd>
              </div>
            ))}
          </dl>
        )}
        <div aria-hidden="true" className="mt-3">
          <div className="h-8 border-b border-border" />
          <div className="h-8 border-b border-border" />
        </div>
        <p className="mt-3 font-mono text-meta font-medium text-text-muted">기록 없음</p>
      </section>
    </div>
  );
}
