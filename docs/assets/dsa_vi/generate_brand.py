#!/usr/bin/env python3
"""
Generate brand PNGs and favicon.ico from the icon design.
Requires Pillow: pip install Pillow
"""
from pathlib import Path
from PIL import Image, ImageDraw

ICON_DIR = Path(__file__).parent

AMBER = (245, 158, 11)
TEAL = (13, 148, 136)
WHITE = (255, 255, 255)

SIZES = [16, 32, 48, 64, 128, 180, 256, 512]


def lerp_color(c1, c2, t):
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def make_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    radius = max(1, int(14 * size / 64))

    for y in range(size):
        t = 1.0 - (y / (size - 1)) if size > 1 else 0.0
        color = lerp_color(AMBER, TEAL, t)
        draw.line([(0, y), (size, y)], fill=(*color, 255))

    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([0, 0, size, size], radius=radius, fill=255)
    img.putalpha(mask)

    line_w = max(1, int(6 * size / 64))
    line_start = (int(12 * size / 64), int(50 * size / 64))
    line_end = (int(36 * size / 64), int(24 * size / 64))
    draw.line([line_start, line_end], fill=WHITE, width=line_w)

    cx = int(42 * size / 64)
    cy = int(18 * size / 64)
    r = max(1, int(9 * size / 64))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)

    return img


def make_favicon_ico():
    base = make_icon(512)
    ico_sizes = [(16, 16), (32, 32), (48, 48)]
    out = ICON_DIR / "favicon.ico"
    base.save(out, format="ICO", sizes=ico_sizes)
    print(f"Created {out}")


def main():
    for size in SIZES:
        img = make_icon(size)
        out = ICON_DIR / f"icon-{size}.png"
        img.save(out)
        print(f"Created {out}")

    make_favicon_ico()


if __name__ == "__main__":
    main()
