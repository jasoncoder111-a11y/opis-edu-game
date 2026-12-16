import { readFileSync } from "node:fs";
import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router";
import { expect, vi } from "vitest";
import { StageScreen } from "../../src/features/stage/StageScreen";

export function stubPublicData() {
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => ({
      ok: true,
      json: async () => JSON.parse(readFileSync(`public/data/${url.split("/").pop()}`, "utf-8")),
    })),
  );
}

export function renderStage(search = "?seed=4") {
  return render(
    <MemoryRouter initialEntries={[`/stage/STG-FIXTURE${search}`]}>
      <Routes>
        <Route path="/stage/:stageId" element={<StageScreen stepScale={0} />} />
        <Route path="/map" element={<h1>지도 도착</h1>} />
      </Routes>
    </MemoryRouter>,
  );
}

export const listbox = () => screen.getByRole("listbox");
export const cell = (r: number, c: number) => listbox().querySelector<HTMLElement>(`[role="option"][data-r="${r}"][data-c="${c}"]`)!;
export const tap = (r: number, c: number) => {
  fireEvent.pointerDown(cell(r, c));
  fireEvent.pointerUp(cell(r, c));
};
export const movesLeft = () => Number(screen.getByTestId("moves-left").firstChild!.textContent);

export async function settle() {
  // 움직임이 끝나면 판이 다시 열리거나(진행 중), 사실 카드·결과 대화상자가 나온다
  await waitFor(() => expect(!document.querySelector(".board")!.hasAttribute("data-disabled") || !!screen.queryByRole("dialog")).toBe(true));
}

/** 힌트로 받은 교환을 탭-탭으로 한 번 실행한다. 사실 카드·결과가 나오면 그 사실을 돌려준다 */
export async function playHintedMove(): Promise<void> {
  await userEvent.click(screen.getByRole("button", { name: "힌트" }));
  const lb = listbox();
  const [fr, fc] = lb.dataset.hintFrom!.split(",").map(Number);
  const [tr, tc] = lb.dataset.hintTo!.split(",").map(Number);
  tap(fr, fc);
  tap(tr, tc);
  await settle();
}

export async function dismissCards() {
  for (let i = 0; i < 6; i++) {
    const dlg = screen.queryByRole("dialog");
    if (!dlg || !within(dlg).queryByText(/^사실 카드/)) return;
    await userEvent.click(within(dlg).getByRole("button", { name: /^확인/ }));
  }
}

export async function playUntilResult(max = 40) {
  for (let i = 0; i < max; i++) {
    await dismissCards();
    if (screen.queryByRole("dialog")) return;
    await playHintedMove();
    await act(async () => {});
  }
}
