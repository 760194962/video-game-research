#!/usr/bin/env python3
"""Ace Combat 3 (PS1, JP) - ELECTROSPHERE particle scene, re-implemented.

Renders the scene at a given time counter t (vblank count; one loop = 8192).
No game data needed. Requires numpy and Pillow.

    python ac3_particles.py 4172 out.png [--scale 3]
"""
import argparse
import math

import numpy as np
from PIL import Image

W, H, DEPTH = 320, 240, 0x1C00
FILL = np.array((3, 3, 1))                     # 0x620F1F1F, 5-bit units per frame
NEAR, FAR = (160, 176, 192), (0x36, 0x37, 0x38)  # RGBC / far colour


def tab(i):
    return round(16384 * math.sin(2 * math.pi * (i & 16383) / 16384))


def points(t):
    """Yield (x, y, fade) for the 512 points; fade is 0..4095."""
    a = tab(t * 2) & 0x3FFF
    s, c = tab(a), tab(a + 4096)
    r = [[(c * c + ((s * s >> 14) * s)) >> 16, ((s * c >> 14) * s - c * s) >> 16, c * s >> 16],
         [c * s >> 16, c * c >> 16, -s >> 2],
         [((c * s >> 14) * s - s * c) >> 16, (s * s + ((c * c >> 14) * s)) >> 16, c * c >> 16]]
    h = (int(round(4096 * math.cos(2 * math.pi * (t & 255) / 256))) >> 6) + 300
    pos = [tab(t * 8) >> 1, tab(t * 2) >> 1, tab(t * 16) >> 1]
    cam = [(r[j][2] * DEPTH >> 12) + pos[j] for j in range(3)]
    seed, rnd = 0x2FD, [0, 0, 0]
    for _ in range(512):
        v = [((rnd[j] - cam[j]) & 0x1FFF) - 0x1000 for j in range(3)]
        p = [sum(r[j][k] * v[j] for j in range(3)) >> 12 for k in range(3)]
        for j in range(3):
            seed = (seed * 0x41C64E6D + 0x3039) & 0xFFFFFFFF
            rnd[j] = seed >> 16 & 0x7FFF
        z = p[2] + DEPTH
        fade = abs(z - DEPTH)
        if z <= 0 or fade >= 0x1000:
            continue
        x, y = math.floor(160 + p[0] * h / z), math.floor(120 + p[1] * h / z)
        if 0 <= x < W and 0 <= y < H:
            yield x, y, fade


def render(t, history=32, step=2):
    fb = np.zeros((H, W, 3), int)
    for k in range(history, -1, -1):
        fb = np.maximum(0, fb - FILL)                     # subtractive full-screen tile
        for x, y, f in points(t - k * step):              # additive 1x1 tiles
            col = [(n + ((m - n) * f >> 12)) >> 3 for n, m in zip(NEAR, FAR)]
            fb[y, x] = np.minimum(31, fb[y, x] + col)
    return (fb * 255 // 31).astype(np.uint8)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("t", type=int)
    ap.add_argument("out")
    ap.add_argument("--scale", type=int, default=3)
    a = ap.parse_args()
    Image.fromarray(render(a.t)).resize((W * a.scale, H * a.scale), 0).save(a.out)
