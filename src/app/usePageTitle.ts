import { useEffect } from "react";

export const APP_NAME = "브레이크포인트";

/** 화면이 바뀔 때 문서 제목을 맞춘다(스크린리더·탭 구분, WCAG 2.4.2) */
export function usePageTitle(title: string): void {
  useEffect(() => {
    document.title = `${title} — ${APP_NAME}`;
  }, [title]);
}
