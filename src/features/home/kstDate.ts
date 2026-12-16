/** 한국 표준시(KST) 기준 YYYY-MM-DD (docs/4-style-guide.md 3절 메타 표기) */
export function formatKstDate(date: Date): string {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Seoul",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(date);
}
