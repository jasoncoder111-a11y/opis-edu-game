import { Link } from "react-router";
import { usePageTitle } from "../../app/usePageTitle";
import { formatKstDate } from "./kstDate";

interface Cell {
  no: string;
  label: string;
  value: string;
}

// 양식 칸 머리표(docs/4-style-guide.md 7.1절). 값은 모두 자리표시이며 사건 사실을 담지 않는다.
const CELLS: readonly Cell[] = [
  { no: "01", label: "호기", value: "자료 연결 전" },
  { no: "02", label: "일시", value: "자료 연결 전" },
  { no: "03", label: "사건 당시 상태", value: "자료 연결 전" },
  { no: "04", label: "원인", value: "기록 공개 후 표시" },
  { no: "05", label: "정지유형", value: "기록 공개 후 표시" },
  { no: "06", label: "등급", value: "기록 공개 후 표시" },
];

const COURSE_SLOTS = ["01", "02", "03"] as const;

export interface HomeScreenProps {
  /** 날짜 줄에 쓸 기준 시각(테스트용). 기본값은 현재 시각 */
  now?: Date;
}

/** 홈(SCR-02) 자리표시 화면: 날짜 줄 → 제목 → 오늘의 기록 양식 → 코스 목차(docs/4-style-guide.md 8절) */
export function HomeScreen({ now }: HomeScreenProps) {
  usePageTitle("홈");
  const today = formatKstDate(now ?? new Date());

  return (
    <div className="flex max-w-[35rem] flex-col gap-8">
      <div className="flex flex-col gap-2">
        <p className="font-mono text-meta font-medium text-text-muted">{today} · KST</p>
        <h1 className="font-serif text-headline font-semibold text-text">홈</h1>
        <p className="text-small text-text-secondary">
          자리표시 화면이에요. 사건 자료와 코스는 이후 작업에서 연결해요.
        </p>
      </div>

      <Link
        to="/map"
        className="flex min-h-14 items-center justify-between border-2 border-primary bg-primary px-4 py-2 font-serif text-title font-semibold text-on-primary hover:bg-primary-hover"
      >
        <span>고리 끊기 시작</span>
        <span aria-hidden="true">→</span>
      </Link>

      <section aria-labelledby="today-record" className="rule-head border-x border-b border-border bg-surface">
        <div className="px-4 pb-3 pt-3">
          <p className="font-mono text-meta font-medium text-text-muted">자리표시 · 사건 자료 연결 전</p>
          <h2 id="today-record" className="mt-1 font-serif text-title font-semibold text-text">
            오늘의 기록
          </h2>
        </div>
        <dl className="m-0 grid grid-cols-2 border-t border-border sm:grid-cols-3">
          {CELLS.map((cell) => (
            <div key={cell.no} className="border-b border-r border-border px-3 py-2 even:border-r-0 sm:even:border-r sm:[&:nth-child(3n)]:border-r-0">
              <dt className="font-mono text-meta font-medium text-text-muted">
                {cell.no} {cell.label}
              </dt>
              <dd className="hatch m-0 mt-1 flex min-h-11 items-center justify-center">
                <span className="bg-surface px-2 text-small text-text-secondary">{cell.value}</span>
              </dd>
            </div>
          ))}
        </dl>
      </section>

      <section aria-labelledby="courses">
        <h2 id="courses" className="rule-head pt-2 font-serif text-title font-semibold text-text">
          코스
        </h2>
        <ol className="m-0 list-none p-0">
          {COURSE_SLOTS.map((no) => (
            <li key={no} className="flex min-h-11 items-center gap-3 border-b border-border">
              <span className="w-8 font-mono text-meta font-medium text-text-muted">{no}</span>
              <span className="text-body text-text-secondary">코스 이름 (자리표시)</span>
              <span aria-hidden="true" className="flex-1 translate-y-2 self-center border-b border-dotted border-border-strong" />
              <span className="font-mono text-meta font-medium text-text-muted">– / –</span>
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}
