import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { describe, expect, it } from "vitest";
import { AppRoutes } from "../src/app/AppRoutes";
import { isTabsHidden } from "../src/app/tabs";
import { formatKstDate } from "../src/features/home/kstDate";
import { HomeScreen } from "../src/features/home/HomeScreen";

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AppRoutes />
    </MemoryRouter>,
  );
}

// docs/3-architecture.md 7.1절의 모든 경로 → 기대 h1
const ROUTES: Array<[string, string]> = [
  ["/", "홈"],
  ["/welcome", "첫 실행 안내"],
  ["/play/SCN-FIXTURE", "플레이"],
  ["/map", "지도"],
  ["/stage/STG-FIXTURE", "[테스트용 가상 사건] 연습 스테이지"],
  ["/stage/없음", "스테이지를 찾을 수 없어요"],
  ["/collection", "도감"],
  ["/collection/PA", "도감 — 원칙"],
  ["/principles", "원칙·속성 소개"],
  ["/principles/PA", "원칙 상세"],
  ["/archive", "아카이브"],
  ["/archive/INC-1", "사건 상세"],
  ["/courses/C-1", "코스"],
  ["/settings", "설정"],
  ["/about", "정보"],
  ["/없는/경로", "찾을 수 없는 화면"],
];

describe("라우터 뼈대", () => {
  it.each(ROUTES)("%s 는 h1 \"%s\" 하나로 연결된다", (path, title) => {
    renderAt(path);
    const h1 = screen.getAllByRole("heading", { level: 1 });
    expect(h1).toHaveLength(1);
    expect(h1[0]).toHaveTextContent(title);
    expect(document.title).toBe(`${title} — 브레이크포인트`);
  });

  it("경로 매개변수를 자리표시 화면에 보여 준다", () => {
    renderAt("/play/SCN-FIXTURE");
    expect(screen.getByText("SCN-FIXTURE")).toBeInTheDocument();
  });
});

describe("앱 셸", () => {
  it("랜드마크 header·nav·main 이 하나씩 있다", () => {
    renderAt("/");
    expect(screen.getByRole("banner")).toBeInTheDocument();
    expect(screen.getAllByRole("navigation")).toHaveLength(1);
    expect(screen.getAllByRole("main")).toHaveLength(1);
  });

  it("탭 4개(홈·도감·아카이브·설정)가 글자 레이블만으로 있고 현재 탭에 aria-current 가 붙는다", () => {
    renderAt("/archive/INC-1");
    const nav = screen.getByRole("navigation", { name: "주 메뉴" });
    const links = within(nav).getAllByRole("link");
    expect(links.map((l) => l.textContent)).toEqual(["홈", "도감", "아카이브", "설정"]);
    expect(nav.querySelector("svg, img")).toBeNull();
    const current = links.filter((l) => l.getAttribute("aria-current") === "page");
    expect(current.map((l) => l.textContent)).toEqual(["아카이브"]);
  });

  it("탭을 누르면 해당 화면으로 이동한다", async () => {
    renderAt("/");
    await userEvent.click(screen.getByRole("link", { name: "도감" }));
    expect(screen.getByRole("heading", { level: 1, name: "도감" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "도감" })).toHaveAttribute("aria-current", "page");
  });

  it("본문 건너뛰기 링크가 main 을 가리킨다", () => {
    renderAt("/");
    expect(screen.getByRole("link", { name: "본문으로 건너뛰기" })).toHaveAttribute("href", "#main");
    expect(screen.getByRole("main")).toHaveAttribute("id", "main");
  });

  it("플레이 중·첫 실행 안내에서는 탭을 숨긴다", () => {
    const { unmount } = renderAt("/play/SCN-FIXTURE");
    expect(screen.queryByRole("navigation")).toBeNull();
    unmount();
    renderAt("/welcome");
    expect(screen.queryByRole("navigation")).toBeNull();
  });

  it.each([
    ["/welcome", true],
    ["/play", true],
    ["/play/x", true],
    ["/playground", false],
    ["/stage/STG-FIXTURE", true],
    ["/map", false],
    ["/", false],
  ])("isTabsHidden(%s) = %s", (p, v) => expect(isTabsHidden(p)).toBe(v));

  it("없는 경로에서 홈으로 돌아가는 링크를 준다", async () => {
    renderAt("/nope");
    await userEvent.click(screen.getByRole("link", { name: "홈으로" }));
    expect(screen.getByRole("heading", { level: 1, name: "홈" })).toBeInTheDocument();
  });
});

describe("홈 자리표시 화면", () => {
  it("날짜 줄(KST)·제목·오늘의 기록 양식·코스 목차를 순서대로 보여 준다", () => {
    render(<MemoryRouter><HomeScreen now={new Date("2026-12-16T16:00:00Z")} /></MemoryRouter>);
    // UTC 16:00 = KST 다음 날 01:00
    expect(screen.getByText("2026-12-17 · KST")).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: "홈" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 2, name: "오늘의 기록" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 2, name: "코스" })).toBeInTheDocument();
    expect(screen.getAllByText("코스 이름 (자리표시)")).toHaveLength(3);
    expect(screen.getAllByText("자료 연결 전")).toHaveLength(3);
    expect(screen.getAllByText("기록 공개 후 표시")).toHaveLength(3);
  });

  it("기본값으로 현재 날짜를 쓴다", () => {
    render(<MemoryRouter><HomeScreen /></MemoryRouter>);
    expect(screen.getByText(/^\d{4}-\d{2}-\d{2} · KST$/)).toBeInTheDocument();
  });

  it("formatKstDate 는 자정 경계를 한국 시각으로 계산한다", () => {
    expect(formatKstDate(new Date("2026-12-16T14:59:59Z"))).toBe("2026-12-16");
    expect(formatKstDate(new Date("2026-12-16T15:00:00Z"))).toBe("2026-12-17");
  });
});
