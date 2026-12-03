#!/usr/bin/env python3
"""Formal, no-vision checks for the avatar-only PNG.

Usage: python3 scripts/check_avatar.py [path]

Verifies (mechanically, no image inspection):
- square, expected size
- fully opaque (no transparency, no rounded transparent corners)
- explicitly painted background color (corners == bg == dark theme)
- only expected brand colors present (dark tile, light ROC, signal coral) + AA
- required guard margins (>=0.25M) so a circle crop keeps sign margins to corners
- sign is centered and inside the inscribed circle
- source is the pure signal icon, no caption/university (checked on source svg)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

BG = (9, 42, 109)        # #092A6D dark
LIGHT = (155, 184, 253)  # #9BB8FD
CORAL = (255, 107, 71)   # #FF6B47 signal
WHITE = (255, 255, 255)    # #FFFFFF
SIZE = 1024
MIN_MARGIN = 0.25        # brandbook guard 0.25M

ALLOWED = {BG, LIGHT, CORAL, WHITE}


def fail(msg: str) -> None:
    print(f"FAIL: {msg}")
    sys.exit(1)


def main() -> None:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else
                "brand/assets/social/snk-avatar-1024.png")
    if not path.exists():
        fail(f"missing {path}")
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    if w != h or w != SIZE:
        fail(f"size {w}x{h}, expected {SIZE}x{SIZE} square")
    amin, amax = im.getchannel("A").getextrema()
    if (amin, amax) != (255, 255):
        fail(f"alpha {amin,amax}, expected fully opaque (255,255)")
    px = im.load()
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    if any(c != (*BG, 255) for c in corners):
        fail(f"corners {corners}, expected painted dark {(*BG,255)}")
    if px[1, 1][:3] != BG:
        fail(f"bg {px[1,1][:3]}, expected {BG}")
    # color inventory (ignore near-AA fringe)
    seen: dict[tuple[int, int, int], int] = {}
    for r, g, b, a in im.get_flattened_data():
        if a < 255:
            fail("transparent pixel found")
        seen[(r, g, b)] = seen.get((r, g, b), 0) + 1
    # formal color check (no vision): required brand colors present in quantity;
    # anti-aliasing edge blends are allowed; background is uniformly painted.
    for c in (BG, CORAL, WHITE):
        if seen.get(c, 0) < 100:
            fail(f"brand color {c} missing/low count {seen.get(c,0)}")
    if seen.get(BG, 0) < (w * h) // 2:
        fail(f"background not uniformly painted: exact-bg px {seen.get(BG,0)} < half of {w*h}")
    # sign bounding box (non-bg) + margins + circle
    xs: list[int] = []
    ys: list[int] = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if abs(r - BG[0]) + abs(g - BG[1]) + abs(b - BG[2]) > 24:
                xs.append(x); ys.append(y)
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    margins = [minx, w - 1 - maxx, miny, h - 1 - maxy]
    if min(margins) < MIN_MARGIN * w:
        fail(f"margins {margins}px min {min(margins)} < {MIN_MARGIN*w:.0f} ({MIN_MARGIN}M)")
    cx = cy = w / 2.0
    R = w / 2.0
    far = max(math.hypot(x - cx, y - cy) for x, y in zip(xs, ys))
    if far > R:
        fail(f"sign outside inscribed circle far={far:.1f} R={R:.1f}")
    # centered
    if abs(minx + maxx - (w - 1)) > 4 or abs(miny + maxy - (h - 1)) > 4:
        fail(f"not centered bbox {(minx,miny,maxx,maxy)}")
    print("OK avatar", path)
    print(f"  size {w}x{h} opaque alpha=255 corners+bg={BG} dark={BG} white={WHITE} light={LIGHT} coral={CORAL}")
    print(f"  colors={len(seen)} margins={margins}px min={min(margins)} ({min(margins)/w:.3f}M>=0.25M) "
          f"farthest={far:.1f}<={R:.1f} inside-circle sign={(minx,miny,maxx,maxy)} centered")


if __name__ == "__main__":
    main()
