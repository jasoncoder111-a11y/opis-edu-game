import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { getStars } from "../../src/lib/stageProgress";
import { dismissCards, playUntilResult, renderStage, stubPublicData } from "./helpers";

// 이동 2번뿐인 스테이지로 실패 흐름을 확인한다(규칙은 그대로, 제한만 줄임)
vi.mock("../../src/game/puzzle/stages", async (importOriginal) => {
  const mod = await importOriginal<typeof import("../../src/game/puzzle/stages")>();
  const short = { ...mod.FIXTURE_STAGE, params: { moveLimit: 2, advanceEvery: 3 } };
  return { ...mod, getStage: (id?: string) => (id === short.id ? short : undefined) };
});

beforeEach(() => {
  localStorage.clear();
  stubPublicData();
});
afterEach(() => vi.unstubAllGlobals());

describe("실패 흐름", () => {
  it("이동을 다 쓰면 차분한 결과 → 기록 → 배움 카드, 별은 저장하지 않는다", async () => {
    renderStage();
    await playUntilResult(6);
    await dismissCards();
    const result = await screen.findByRole("dialog", { name: "고리가 이어졌습니다" });
    expect(within(result).getByText(/이동 횟수를 모두 썼습니다/)).toBeInTheDocument();
    expect(within(result).queryByRole("img", { name: /별/ })).toBeNull();
    await userEvent.click(within(result).getByRole("button", { name: "실제 기록 보기" }));
    await userEvent.click(screen.getByRole("button", { name: "배움 카드 보기" }));
    expect(screen.getByRole("button", { name: "지도로 돌아가기" })).toBeInTheDocument();
    expect(getStars("STG-FIXTURE")).toBe(0);
    await userEvent.click(screen.getByRole("button", { name: "다시 도전" }));
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(screen.getByTestId("moves-left")).toHaveTextContent("2 / 2");
  });
});
