import { Link, NavLink, Outlet, useLocation } from "react-router";
import { APP_NAME } from "./usePageTitle";
import { TABS, isTabsHidden } from "./tabs";

/**
 * 앱 셸(docs/4-style-guide.md 7.9절, 4.5절).
 * 모바일: 상단 바 + 본문 + 하단 색인 탭. lg 이상: 왼쪽 레일 + (상단 바, 본문).
 * 같은 `nav` 하나를 CSS로 하단 탭/왼쪽 레일로 바꿔 랜드마크가 중복되지 않게 한다.
 */
export function AppShell() {
  const { pathname } = useLocation();
  const showTabs = !isTabsHidden(pathname);

  return (
    <div className="min-h-dvh select-none lg:flex">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:fixed focus:left-2 focus:top-2 focus:z-50 focus:bg-surface focus:px-3 focus:py-2 focus:text-primary"
      >
        본문으로 건너뛰기
      </a>

      {showTabs && (
        <nav
          aria-label="주 메뉴"
          className="fixed inset-x-0 bottom-0 z-20 border-t border-border-strong bg-surface pb-[max(0px,env(safe-area-inset-bottom))] lg:sticky lg:top-0 lg:inset-x-auto lg:h-dvh lg:w-56 lg:shrink-0 lg:border-r lg:border-t-0 lg:bg-bg lg:px-0 lg:pb-0 lg:pt-8"
        >
          <ul className="m-0 grid list-none grid-cols-4 p-0 lg:block">
            {TABS.map((tab) => (
              <li key={tab.to}>
                <NavLink
                  to={tab.to}
                  end={tab.end}
                  className={({ isActive }) =>
                    [
                      "flex min-h-14 items-center justify-center border-t-2 text-body ease-standard transition-[background-color] duration-[120ms] hover:bg-surface-muted",
                      "lg:min-h-11 lg:justify-start lg:border-l-2 lg:border-t-0 lg:px-6",
                      isActive
                        ? "border-primary font-bold text-primary"
                        : "border-transparent font-medium text-text-secondary",
                    ].join(" ")
                  }
                >
                  {tab.label}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex min-h-14 items-center border-b border-border-strong bg-bg px-4 pt-[env(safe-area-inset-top)] sm:px-6 lg:px-8">
          <Link
            to="/"
            className="flex min-h-11 items-center font-serif text-title font-semibold tracking-tight text-text"
          >
            {APP_NAME}
          </Link>
        </header>
        <main
          id="main"
          tabIndex={-1}
          className={[
            "select-text mx-auto w-full max-w-[75rem] flex-1 px-4 pt-6 sm:px-6 lg:px-8 lg:pb-12 xl:max-w-[75rem]",
            showTabs ? "pb-[calc(3.5rem+max(1rem,env(safe-area-inset-bottom))+1.5rem)]" : "pb-[max(1.5rem,env(safe-area-inset-bottom))]",
          ].join(" ")}
        >
          <Outlet />
        </main>
      </div>
    </div>
  );
}
