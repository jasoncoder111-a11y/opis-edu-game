import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { resetPlantsCache } from "../../src/data/plants";
import { AppRoutes } from "../../src/app/AppRoutes";
import { saveStars } from "../../src/lib/stageProgress";
import { stubPublicData } from "./helpers";

beforeEach(() => {
  localStorage.clear();
  resetPlantsCache();
});
afterEach(() => vi.unstubAllGlobals());

const renderApp = (path: string) =>
  render(
    <MemoryRouter initialEntries={[path]}>
      <AppRoutes />
    </MemoryRouter>,
  );

describe("지도(/map)", () => {
  it("홈의 '고리 끊기 시작' 링크로 갈 수 있다", async () => {
    stubPublicData();
    renderApp("/");
    await userEvent.click(screen.getByRole("link", { name: /고리 끊기 시작/ }));
    expect(screen.getByRole("heading", { level: 1, name: "지도" })).toBeInTheDocument();
  });

  it("발전소 8곳을 블록으로, 호기를 노드로 그리고 연습 스테이지만 열려 있다", async () => {
    stubPublicData();
    renderApp("/map");
    expect(await screen.findByRole("region", { name: "고리" })).toBeInTheDocument();
    const sites = document.querySelectorAll("[data-site]");
    expect(sites).toHaveLength(8);
    const kori = screen.getByRole("region", { name: "고리" });
    expect(within(kori).getAllByRole("listitem")).toHaveLength(4);
    expect(within(kori).getByText("준비 중", { selector: "p" })).toBeInTheDocument();
    // 링크는 연습 스테이지 하나뿐(홈 탭은 지도 화면에서도 보인다)
    const links = within(screen.getByRole("main")).getAllByRole("link");
    expect(links).toHaveLength(1);
    expect(links[0]).toHaveAttribute("href", "/stage/STG-FIXTURE");
    expect(links[0]).toHaveTextContent("[테스트용 가상 사건] 연습 스테이지");
  });

  it("저장된 별을 보여 준다", async () => {
    stubPublicData();
    saveStars("STG-FIXTURE", 2);
    renderApp("/map");
    expect(await screen.findByLabelText("별 2개")).toHaveTextContent("★★☆");
  });

  it("배치도를 못 불러와도 연습 스테이지는 열린다", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: false, status: 500 })));
    renderApp("/map");
    expect(await screen.findByRole("alert")).toHaveTextContent("불러오지 못했어요");
    expect(screen.getByTestId("stage-STG-FIXTURE")).toBeInTheDocument();
  });

  it("스테이지 화면으로 들어간다", async () => {
    stubPublicData();
    renderApp("/map");
    await userEvent.click(await screen.findByTestId("stage-STG-FIXTURE"));
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("연습 스테이지");
    expect(screen.queryByRole("navigation")).toBeNull();
  });
});
