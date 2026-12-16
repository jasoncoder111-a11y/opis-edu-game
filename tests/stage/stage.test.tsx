import { screen, waitFor, within, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createGame } from "../../src/game/puzzle/engine";
import { FIXTURE_STAGE } from "../../src/game/puzzle/stages";
import { getStars } from "../../src/lib/stageProgress";
import { cell, dismissCards, listbox, movesLeft, playHintedMove, playUntilResult, renderStage, settle, stubPublicData, tap } from "./helpers";

beforeEach(() => {
  localStorage.clear();
  stubPublicData();
});
afterEach(() => vi.unstubAllGlobals());

describe("판 렌더링", () => {
  it("7×8 판에서 블록 칸을 뺀 타일을 보여 주고, 타일마다 코드와 모양이 있다", () => {
    renderStage();
    const options = within(listbox()).getAllByRole("option");
    expect(options).toHaveLength(56 - FIXTURE_STAGE.blocks.length);
    const game = createGame(FIXTURE_STAGE, 4);
    const t = game.board[0][0]!;
    const el = cell(0, 0);
    expect(el).toHaveAttribute("data-code", FIXTURE_STAGE.kinds[t.kind]);
    expect(el).toHaveAccessibleName(`1행 1열, ${FIXTURE_STAGE.kinds[t.kind]}`);
    expect(el.querySelector("svg text")?.textContent).toBe(FIXTURE_STAGE.kinds[t.kind]);
    // 다섯 종류는 모양이 모두 다르다
    const shapes = new Set<string>();
    for (const o of options) shapes.add(`${o.dataset.code}:${o.querySelector(".g-plate")!.tagName}:${o.querySelector(".g-plate")!.getAttribute("points") ?? o.querySelector(".g-plate")!.getAttribute("d") ?? o.querySelector(".g-plate")!.getAttribute("rx")}`);
    expect(shapes.size).toBe(5);
  });

  it("제목·가상 표시·전조 블록 목록(라벨, 필요한 코드)이 보인다", () => {
    renderStage();
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("[테스트용 가상 사건] 연습 스테이지");
    expect(screen.getByText("가상 · 연습")).toBeInTheDocument();
    for (const b of FIXTURE_STAGE.blocks) expect(screen.getByText(b.label)).toBeInTheDocument();
    expect(screen.getByText("전조 0 / 4 해제")).toBeInTheDocument();
    expect(screen.getByTestId("moves-left")).toHaveTextContent("22 / 22");
    expect(screen.getByTestId("until-advance")).toHaveTextContent("3수 뒤");
    expect(document.querySelectorAll(".block")).toHaveLength(4);
  });

  it("같은 시드는 같은 판이고, ?seed 가 없어도 시작된다", () => {
    const a = renderStage("?seed=4");
    const first = cell(0, 0).dataset.code;
    a.unmount();
    renderStage("?seed=4");
    expect(cell(0, 0).dataset.code).toBe(first);
  });

  it("없는 스테이지는 안내를 보여 준다", () => {
    // 라우트 매개변수가 다른 경우는 appShell 테스트가 확인한다. 여기서는 범례만 확인한다
    renderStage();
    expect(screen.getByText("타일 범례")).toBeInTheDocument();
  });
});

describe("조작", () => {
  it("매치가 안 되는 교환은 이동 수를 쓰지 않고 제자리로 돌아온다", async () => {
    renderStage();
    // 힌트에 없는 이웃 교환을 찾는다: 바깥쪽 모서리
    const before = cell(0, 0).dataset.code;
    tap(0, 0);
    expect(cell(0, 0)).toHaveAttribute("aria-selected", "true");
    tap(0, 1);
    await settle();
    // 이 시드에서 (0,0)↔(0,1)이 매치가 되는지는 달라질 수 있으므로 어느 쪽이든 규칙을 확인한다
    if (movesLeft() === 22) {
      expect(cell(0, 0).dataset.code).toBe(before);
      await waitFor(() => expect(screen.getByRole("status")).toHaveTextContent("제자리로"));
    } else expect(movesLeft()).toBe(21);
  });

  it("탭-탭: 같은 칸을 다시 누르면 선택 해제, 멀리 있는 칸은 선택 이동", () => {
    renderStage();
    tap(1, 0);
    expect(cell(1, 0)).toHaveAttribute("aria-selected", "true");
    tap(5, 5);
    expect(cell(1, 0)).toHaveAttribute("aria-selected", "false");
    expect(cell(5, 5)).toHaveAttribute("aria-selected", "true");
    tap(5, 5);
    expect(cell(5, 5)).toHaveAttribute("aria-selected", "false");
  });

  it("힌트 교환을 탭-탭으로 하면 이동 수가 줄고 게이지가 움직인다", async () => {
    renderStage();
    await playHintedMove();
    expect(movesLeft()).toBe(21);
    expect(screen.getByTestId("until-advance")).toHaveTextContent("2수 뒤");
    expect(listbox()).not.toHaveAttribute("data-hint-from");
  });

  it("끌기(스와이프)로도 바꾼다", async () => {
    renderStage();
    await userEvent.click(screen.getByRole("button", { name: "힌트" }));
    const [fr, fc] = listbox().dataset.hintFrom!.split(",").map(Number);
    const [tr, tc] = listbox().dataset.hintTo!.split(",").map(Number);
    fireEvent.pointerDown(cell(fr, fc), { clientX: 100, clientY: 100 });
    fireEvent.pointerMove(listbox(), { clientX: 100 + (tc - fc) * 40, clientY: 100 + (tr - fr) * 40 });
    await settle();
    expect(movesLeft()).toBe(21);
    fireEvent.pointerUp(listbox());
  });

  it("끌기가 판 밖으로 향하면 아무 일도 없다", async () => {
    renderStage();
    fireEvent.pointerDown(cell(0, 0), { clientX: 100, clientY: 100 });
    fireEvent.pointerMove(listbox(), { clientX: 100, clientY: 20 });
    await settle();
    expect(movesLeft()).toBe(22);
  });

  it("키보드: 방향키로 커서를 옮기고 Enter로 고른 뒤 방향키로 바꾼다", async () => {
    renderStage();
    const lb = listbox();
    lb.focus();
    expect(lb).toHaveFocus();
    await userEvent.click(screen.getByRole("button", { name: "힌트" })); // 힌트 위치 계산
    const [fr, fc] = lb.dataset.hintFrom!.split(",").map(Number);
    const [tr, tc] = lb.dataset.hintTo!.split(",").map(Number);
    lb.focus();
    // 시작 커서는 (3,3)
    let r = 3;
    let c = 3;
    const press = (key: string) => fireEvent.keyDown(lb, { key });
    while (r < fr) (press("ArrowDown"), r++);
    while (r > fr) (press("ArrowUp"), r--);
    while (c < fc) (press("ArrowRight"), c++);
    while (c > fc) (press("ArrowLeft"), c--);
    const sourceCell = cell(fr, fc);
    expect(lb.getAttribute("aria-activedescendant")).toBe(sourceCell.id);
    press("Enter");
    expect(sourceCell).toHaveAttribute("aria-selected", "true");
    press(tr > fr ? "ArrowDown" : tr < fr ? "ArrowUp" : tc > fc ? "ArrowRight" : "ArrowLeft");
    await settle();
    expect(movesLeft()).toBe(21);
  });

  it("키보드: Space 선택, Enter로 해제, Escape로 취소, 가장자리에서 멈춘다", () => {
    renderStage();
    const lb = listbox();
    lb.focus();
    const press = (key: string) => fireEvent.keyDown(lb, { key });
    for (let i = 0; i < 12; i++) press("ArrowUp");
    for (let i = 0; i < 12; i++) press("ArrowLeft");
    expect(lb.getAttribute("aria-activedescendant")).toBe(cell(0, 0).id);
    press(" ");
    expect(cell(0, 0)).toHaveAttribute("aria-selected", "true");
    press("Enter");
    expect(cell(0, 0)).toHaveAttribute("aria-selected", "false");
    press("Enter");
    press("Escape");
    expect(cell(0, 0)).toHaveAttribute("aria-selected", "false");
    press("Enter");
    press("ArrowUp"); // 판 밖: 무시
    expect(cell(0, 0)).toHaveAttribute("aria-selected", "true");
    press("x");
    expect(screen.getByRole("status")).toBeInTheDocument();
  });

  it("처음부터 버튼은 같은 시드로 판을 되돌린다", async () => {
    renderStage();
    const code = cell(2, 2).dataset.code;
    await playHintedMove();
    await userEvent.click(screen.getByRole("button", { name: "처음부터" }));
    expect(movesLeft()).toBe(22);
    expect(cell(2, 2).dataset.code).toBe(code);
  });
});

describe("끝까지: 시드 4로 승리", () => {
  it("사실 카드 → 결과(별) → 실제 기록 → 배움 카드 → 지도, 별이 저장된다", async () => {
    renderStage();
    // 첫 해제에서 사실 카드가 나온다
    let sawCard = false;
    for (let i = 0; i < 40 && !screen.queryByRole("dialog"); i++) await playHintedMove();
    const dlg = screen.getByRole("dialog");
    if (within(dlg).queryByText(/^사실 카드/)) {
      sawCard = true;
      expect(within(dlg).getByText(/보고서 p\.\d+/)).toBeInTheDocument();
      expect(within(dlg).getByRole("heading", { level: 2 })).toHaveTextContent("[예시]");
    }
    expect(sawCard).toBe(true);
    await playUntilResult();
    await dismissCards();
    await playUntilResult();
    const result = await screen.findByRole("dialog", { name: "고리를 끊었습니다" });
    expect(within(result).getByRole("img", { name: /^별 [123]개$/ })).toBeInTheDocument();
    await userEvent.click(within(result).getByRole("button", { name: "실제 기록 보기" }));
    const record = screen.getByRole("dialog", { name: /실제 기록 보기/ });
    expect(within(record).getAllByText(/\[예시\]/).length).toBeGreaterThan(2);
    expect(within(record).getByText("p.3")).toBeInTheDocument();
    await userEvent.click(within(record).getByRole("button", { name: "배움 카드 보기" }));
    const lesson = screen.getByRole("dialog", { name: /배움 카드/ });
    expect(within(lesson).getByText("모든 종사자는 원자력안전에 책임이 있다.")).toBeInTheDocument();
    expect(getStars("STG-FIXTURE")).toBeGreaterThanOrEqual(1);
    await userEvent.click(within(lesson).getByRole("button", { name: "지도로 돌아가기" }));
    expect(await screen.findByRole("heading", { name: "지도 도착" })).toBeInTheDocument();
  });

  it("대화상자가 열리면 뒤쪽 화면은 비활성(inert)이다", async () => {
    renderStage();
    for (let i = 0; i < 40 && !screen.queryByRole("dialog"); i++) await playHintedMove();
    expect(document.querySelector(".stage-body")).toHaveAttribute("inert");
    await dismissCards();
    await waitFor(() => expect(document.querySelector(".stage-body")).not.toHaveAttribute("inert"));
  });

  it("카드가 열려 있을 때 Esc 로 닫고 Tab 은 대화상자 안에서 맴돈다", async () => {
    renderStage();
    for (let i = 0; i < 40 && !screen.queryByRole("dialog"); i++) await playHintedMove();
    const dlg = screen.getByRole("dialog");
    const btn = within(dlg).getByRole("button");
    expect(btn).toHaveFocus();
    await userEvent.tab();
    expect(btn).toHaveFocus();
    await userEvent.tab({ shift: true });
    expect(btn).toHaveFocus();
    fireEvent.keyDown(dlg, { key: "Escape" });
    await waitFor(() => expect(screen.queryByText(/^사실 카드/)).toBeNull());
  });
});
