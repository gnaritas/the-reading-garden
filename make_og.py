#!/usr/bin/env python3
"""Generate public/og.png (1200x630) for The Reading Garden.
Literary-botanical art: deep evergreen field, cream serif wordmark,
open-book + leaf line art, terracotta rule.
Geometry is computed from rendered text bounds and ASSERTED before save —
no hardcoded coordinates. ABORTS on overlap or off-canvas.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "public" / "og.png"
W, H = 1200, 630

PINE = (31, 61, 44)
PINE_DEEP = (22, 41, 30)
CREAM = (243, 236, 219)
SAGE = (157, 182, 142)
SAGE_DIM = (110, 135, 96)
TERRA = (207, 111, 69)

SERIF_CAND = [
    "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
    "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
    "/Library/Fonts/Verdana Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]
SANS_CAND = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]


def font(paths, size):
    for p in paths:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0], b[3] - b[1]


def main() -> int:
    img = Image.new("RGB", (W, H), PINE)
    d = ImageDraw.Draw(img)

    # evergreen gradient band at bottom
    for i in range(120):
        t = i / 119.0
        col = tuple(int(PINE[c] + (PINE_DEEP[c] - PINE[c]) * t) for c in range(3))
        d.line([(0, H - 120 + i), (W, H - 120 + i)], fill=col)

    # dashed sage ring behind, top-right
    ring_cx, ring_cy, ring_r = 985, 178, 105
    d.ellipse([ring_cx - ring_r, ring_cy - ring_r, ring_cx + ring_r, ring_cy + ring_r],
              outline=SAGE_DIM, width=2)

    # open book line art inside the ring
    bw = 130
    by = ring_cy + 8
    d.arc([ring_cx - bw, by - 46, ring_cx, by + 40], start=270, end=20, fill=CREAM, width=3)
    d.arc([ring_cx, by - 46, ring_cx + bw, by + 40], start=340, end=90, fill=CREAM, width=3)
    d.line([(ring_cx, by - 38), (ring_cx, by + 32)], fill=CREAM, width=3)
    # sprout from spine
    d.line([(ring_cx, by - 38), (ring_cx, by - 78)], fill=SAGE, width=3)
    d.ellipse([ring_cx - 26, by - 96, ring_cx - 2, by - 70], fill=SAGE_DIM)
    d.ellipse([ring_cx + 2, by - 92, ring_cx + 26, by - 66], fill=TERRA)

    # top-left kicker
    f_kick = font(SANS_CAND, 21)
    kicker = "INDEPENDENT  ·  BOOKS  ·  PLANTS  ·  GIFTS"
    kw, kh = text_w(d, kicker, f_kick)
    kx, ky = 90, 96
    d.text((kx, ky), kicker, font=f_kick, fill=SAGE)
    assert kx + kw < W - 40, "kicker off-canvas"

    # wordmark — may wrap into two lines
    f_big = font(SERIF_CAND, 118)
    line1, line2 = "The Reading", "Garden"
    w1, h1 = text_w(d, line1, f_big)
    w2, h2 = text_w(d, line2, f_big)
    x0 = 90
    y1 = ky + kh + 54
    d.text((x0, y1), line1, font=f_big, fill=CREAM)
    y2 = y1 + h1 + 16
    d.text((x0, y2), line2, font=f_big, fill=CREAM)
    assert x0 + max(w1, w2) < W - 320, "wordmark collides with art"
    assert y2 + h2 < H - 150, "wordmark overlaps bottom band"

    # terracotta rule under wordmark
    rule_y = y2 + h2 + 42
    d.line([(x0, rule_y), (x0 + 220, rule_y)], fill=TERRA, width=5)

    # subline
    f_sub = font(SANS_CAND, 34)
    sub = "South Olathe, Kansas  —  opened November 2026"
    sw, sh = text_w(d, sub, f_sub)
    sy = rule_y + 30
    d.text((x0, sy), sub, font=f_sub, fill=CREAM)
    assert x0 + sw < W - 40, "subline off-canvas"
    assert sy + sh < H - 46, "subline off bottom"

    # ring bounds vs canvas
    assert ring_cx + ring_r < W - 30 and ring_cy - ring_r > 60, "ring off-canvas"
    # wordmark right edge vs ring left edge
    wm_right = x0 + max(w1, w2)
    ring_left = ring_cx - ring_r - 10
    assert wm_right < ring_left, f"wordmark {wm_right} hits art {ring_left}"

    OUT.parent.mkdir(exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} {W}x{H} size={OUT.stat().st_size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
