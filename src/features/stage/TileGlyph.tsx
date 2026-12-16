import type { SpecialKind } from "../../game/puzzle/types";

/** 종류 인덱스(0~4)마다 모양이 다르다: 색만으로 구분하지 않는다 */
export const SHAPE_NAMES = ["동그라미", "마름모", "육각형", "네모", "방패"] as const;

function ShapePath({ shape, className, transform }: { shape: number; className: string; transform?: string }) {
  switch (shape % 5) {
    case 0:
      return <circle cx="24" cy="24" r="20" className={className} transform={transform} />;
    case 1:
      return <polygon points="24,3 45,24 24,45 3,24" className={className} transform={transform} />;
    case 2:
      return <polygon points="24,3 42,13.5 42,34.5 24,45 6,34.5 6,13.5" className={className} transform={transform} />;
    case 3:
      return <rect x="6" y="6" width="36" height="36" rx="6" className={className} transform={transform} />;
    default:
      return <path d="M7 6 H41 V26 C41 36 33 42 24 46 C15 42 7 36 7 26 Z" className={className} transform={transform} />;
  }
}

export const SPECIAL_LABEL: Record<SpecialKind, string> = {
  "line-row": "점검 라인(가로)",
  "line-col": "점검 라인(세로)",
  stop: "작업 중지",
};

export interface TileGlyphProps {
  shape: number;
  code: string;
  special?: SpecialKind;
  /** 전조 블록 자리 표시용(점선 윤곽) */
  outline?: boolean;
}

/** 에나멜 배지 모양 타일. 장식이므로 접근성 이름은 바깥 요소가 가진다 */
export function TileGlyph({ shape, code, special, outline }: TileGlyphProps) {
  return (
    <svg viewBox="0 0 48 48" aria-hidden="true" focusable="false" className={outline ? "g-svg g-outline" : "g-svg"}>
      <ShapePath shape={shape} className="g-plate" />
      {!outline && <ShapePath shape={shape} className="g-ring" transform="translate(24 24) scale(0.78) translate(-24 -24)" />}
      <text x="24" y="29.5" textAnchor="middle" className="g-code">
        {code}
      </text>
      {special === "line-row" && <path d="M11 18 L5.5 24 L11 30 M37 18 L42.5 24 L37 30" className="g-mark" />}
      {special === "line-col" && <path d="M18 11 L24 5.5 L30 11 M18 37 L24 42.5 L30 37" className="g-mark" />}
      {special === "stop" && <polygon points="17,4 31,4 44,17 44,31 31,44 17,44 4,31 4,17" className="g-mark g-mark-dash" />}
    </svg>
  );
}
