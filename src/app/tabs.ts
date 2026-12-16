/** 하단 탭·왼쪽 레일 항목(docs/4-style-guide.md 7.9절 BottomTabBar). 글자 레이블만 쓴다 */
export interface TabItem {
  to: string;
  label: string;
  /** "/"는 정확히 일치할 때만 현재 탭 */
  end?: boolean;
}

export const TABS: readonly TabItem[] = [
  { to: "/", label: "홈", end: true },
  { to: "/collection", label: "도감" },
  { to: "/archive", label: "아카이브" },
  { to: "/settings", label: "설정" },
];

/** 탭을 숨기는 화면: 플레이 중(퍼즐 스테이지 포함, docs/3-architecture.md 7.1절)과 첫 실행 안내 */
export function isTabsHidden(pathname: string): boolean {
  return pathname === "/welcome" || pathname === "/play" || pathname.startsWith("/play/") || pathname.startsWith("/stage/");
}
