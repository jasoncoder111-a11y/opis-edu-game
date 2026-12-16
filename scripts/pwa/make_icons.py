"""홈 화면 아이콘 생성(로컬 전용, Pillow). 임시 디자인: 남색 바탕 + 끊어진 사슬 고리.

사용: python3 -m scripts.pwa.make_icons
스타일이 바뀌면 COLOR_BG, draw_mark()만 바꿔 다시 실행한다. 결과 PNG는 public/icons/ 에 커밋한다.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

COLOR_BG = (0x2A, 0x3D, 0x9C, 255)  # --color-primary
COLOR_FG = (255, 255, 255, 255)
OUT = Path(__file__).resolve().parents[2] / "public" / "icons"
SS = 4  # 슈퍼샘플링 배율


def draw_mark(size: int, mark_ratio: float) -> Image.Image:
    """투명 바탕 위에 끊어진 사슬 고리를 그린다. mark_ratio = 표식 지름 / 캔버스 크기."""
    n = size * SS
    layer = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    u = n * mark_ratio  # 표식 한 변(회전 전 가로 길이)
    cx = cy = n / 2
    lw, lh = u * 0.5, u * 0.3  # 고리(캡슐) 크기
    stroke = u * 0.09
    gap = u * 0.1
    for sign in (-1, 1):
        # 두 고리를 가로로 놓되 가운데를 벌려 "끊김"을 표현
        x0 = cx + sign * (gap / 2 + lw / 2) - lw / 2
        d.rounded_rectangle((x0, cy - lh / 2, x0 + lw, cy + lh / 2), radius=lh / 2, outline=COLOR_FG, width=round(stroke))
    # 마주 보는 쪽 끝을 지워 열린 고리로 만든다
    eraser = Image.new("L", (n, n), 0)
    ImageDraw.Draw(eraser).rectangle((cx - gap / 2 - stroke * 1.2, cy - lh, cx + gap / 2 + stroke * 1.2, cy + lh), fill=255)
    layer.putalpha(Image.eval(layer.getchannel("A"), lambda a: a).point(lambda a: a))
    alpha = layer.getchannel("A")
    alpha.paste(0, mask=eraser)
    layer.putalpha(alpha)
    layer = layer.rotate(-45, resample=Image.BICUBIC, center=(cx, cy))
    return layer.resize((size, size), Image.LANCZOS)


def make(size: int, mark_ratio: float) -> Image.Image:
    img = Image.new("RGBA", (size, size), COLOR_BG)
    img.alpha_composite(draw_mark(size, mark_ratio))
    return img.convert("RGB")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    # maskable 안전 영역: 중앙 지름 80% 원 안. 표식 대각선 길이가 그 안에 들도록 0.62 이하로 둔다.
    jobs = {
        "icon-192.png": (192, 0.62),
        "icon-512.png": (512, 0.62),
        "icon-maskable-512.png": (512, 0.56),
        "apple-touch-icon.png": (180, 0.62),
    }
    for name, (size, ratio) in jobs.items():
        make(size, ratio).save(OUT / name, optimize=True)
        print("wrote", OUT / name)


if __name__ == "__main__":
    main()
