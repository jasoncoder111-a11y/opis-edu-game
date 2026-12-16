import { Link } from "react-router";
import { usePageTitle } from "./usePageTitle";

/** 없는 경로(예: /play/SCN/briefing)의 안내. 막다른 길이 되지 않게 홈 링크를 둔다 */
export function NotFoundScreen() {
  usePageTitle("찾을 수 없는 화면");
  return (
    <div className="flex max-w-[35rem] flex-col gap-4">
      <h1 className="font-serif text-headline font-semibold text-text">찾을 수 없는 화면</h1>
      <p className="text-body text-text-secondary">주소를 다시 확인하거나 홈으로 돌아가 주세요.</p>
      <Link
        to="/"
        className="inline-flex min-h-11 w-fit items-center rounded-button bg-primary px-5 text-body font-medium text-on-primary ease-standard transition-[background-color] duration-[120ms] hover:bg-primary-hover"
      >
        홈으로
      </Link>
    </div>
  );
}
