import type { StageDef } from "./types";

/**
 * 테스트용 가상 스테이지. 실제 사건·보고서가 아니며 모든 문구는 화면 확인용 예시다.
 * 실제 사건 스테이지는 content/scenarios 와 검수 절차(BR-40)를 거쳐 따로 만든다.
 */
export const FIXTURE_STAGE: StageDef = {
  id: "STG-FIXTURE",
  title: "[테스트용 가상 사건] 연습 스테이지",
  fictional: true,
  kinds: ["PA", "QA", "CO", "PI", "WE"],
  params: { moveLimit: 22, advanceEvery: 3 },
  blocks: [
    {
      id: "B1",
      r: 1,
      c: 1,
      kind: 0,
      hp: 2,
      label: "절차서 개정본 미확인 [예시]",
      evidence: { page: 3, quote: "[예시] 개정 전 절차서를 그대로 써서 작업했다는 가상의 문장입니다." },
    },
    {
      id: "B2",
      r: 2,
      c: 4,
      kind: 1,
      hp: 2,
      label: "이상 경보를 일시 현상으로 판단 [예시]",
      evidence: { page: 5, quote: "[예시] 경보가 다시 울렸지만 일시적인 현상으로 보았다는 가상의 문장입니다." },
    },
    {
      id: "B3",
      r: 1,
      c: 5,
      kind: 2,
      hp: 1,
      label: "교대 때 구두 전달만 함 [예시]",
      evidence: { page: 7, quote: "[예시] 교대 때 주요 내용을 말로만 넘겼다는 가상의 문장입니다." },
    },
    {
      id: "B4",
      r: 3,
      c: 2,
      kind: 3,
      hp: 2,
      label: "점검 결과 공유가 늦어짐 [예시]",
      evidence: { page: 9, quote: "[예시] 점검 결과가 다음 날에야 공유되었다는 가상의 문장입니다." },
    },
  ],
  record: {
    heading: "실제 기록 보기 (가상 예시)",
    paragraphs: [
      "[예시] 이 화면은 실제 사건 기록이 나올 자리입니다. 지금은 화면 확인용 가상 문장만 들어 있습니다.",
      "[예시] 실제 스테이지에서는 보고서 원문에서 가져온 사실과 쪽수만 보여 줍니다.",
    ],
  },
  lesson: {
    heading: "배움 카드 (가상 예시)",
    body: "[예시] 작은 신호를 그냥 넘기지 않고, 절차와 소통으로 확인하는 습관이 고리를 끊습니다.",
    principleCodes: ["PA", "QA", "CO", "PI"],
  },
};

export const STAGES: readonly StageDef[] = [FIXTURE_STAGE];

export function getStage(id: string | undefined): StageDef | undefined {
  return STAGES.find((s) => s.id === id);
}
