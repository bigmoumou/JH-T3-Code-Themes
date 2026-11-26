# -*- coding: utf-8 -*-
"""Procedural pixel art for the Neon Alley theme (a sealed, sunless lane in a city of neon).

Every sprite is painted per art pixel (no anti-aliasing). There is no daylight here: what gives no light is painted
in dark violet and slate tones, and the light that falls on it is added by the scene (soft discs of colour over
the sprites), not painted in. The signs are neon: thin bright strokes on a dark plate, in pink, cyan, violet and
jade, some of them in real characters (夜市, 酒, 電玩, 麵). build() returns two sheets:
  crisp - sprites shown pixel for pixel (nearest neighbour): the kit of parts the two street walls are built from
          (storeys that stack, ground floors, signs, a billboard, vending machines), a manhole cover, the rings
          rain makes on a puddle, and the few things that live there
  (round 8: and the side walls of the lane with the signs that hang on them, from side.py; stage B: the robots, the
  television, the running lights and the new lettering, from robots.py, and the lane's light in wide columns)
  soft  - tiny images that are stretched smoothly, which reads as blur or as light: the lane running away out of
          focus, the discs of light, steam, and the shade that takes each building's edge back into the dark
"""
import math
import random

import numpy as np
from PIL import Image


def rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def ramp(s):
    return np.array([rgb(h) for h in s.split()], np.float32)


R = {
    "pl": ramp("#15121f #1c1829 #241f34 #2e2841 #3a3350"),      # plaster, violet grey: the left building
    "ti": ramp("#131624 #181c2d #1e2338 #252c43 #2e3650"),      # glazed tiles, slate blue: the right building
    "td": ramp("#10262a #15363b #1b484e #235b62"),              # teal: the dado tiles, the awnings, a cool rim of light
    "mt": ramp("#14121c #1d1a28 #282435 #353044 #464058"),      # metal: window frames, cases, covers
    "wd": ramp("#1c120e #2b1a13 #3d2619 #523420 #6b4629"),      # wood
    "kg": ramp("#2a2011 #463719 #685422 #8e742e #b89a42"),      # kegs
    "ln": ramp("#8a2a12 #c8501a #f08a24 #ffbe4c #ffe9a8"),      # amber: pilot lights, noodles, a can
    "cy": ramp("#06393f #0a6a72 #0ea5ab #3fe0dc #c8fffb"),      # cyan light
    "jd": ramp("#06301f #0c6a42 #16b874 #6fe8a8 #d0ffe6"),      # jade light
    "gl": ramp("#0b0812 #110d19 #181222 #221a30"),              # window glass
    "lf": ramp("#0d1d17 #142f24 #1d4632 #2a6341"),              # leaves
    "st": ramp("#19151f #25202d #332c3d #453c50"),              # stone: ledges, sills, kerbs
    "pk": ramp("#4a1034 #9a2466 #e0408e #ff5cad #ffc4e2"),      # pink neon
    "vi": ramp("#241848 #4f3496 #8a5fe6 #b892ff #e6d8ff"),      # violet neon
}
PL, TI, TD, MT, WD, KG, LN, CY, JD, GL, LF, ST, PK, VI = (R[k] for k in "pl ti td mt wd kg ln cy jd gl lf st pk vi".split())
INK = np.array((9, 6, 12), np.float32)
DARK = np.array((11, 8, 16), np.float32)                         # the inside of an unlit room
LANE = np.array((15, 10, 24), np.float32)                        # the dark of the lane, into which each building's edge goes back
PLATE = np.array((22, 10, 28), np.float32)                       # the dark plate a neon sign is mounted on

LW, RW = 158, 166        # the widths of the two near buildings (left: plaster; right: tiles)
STOREY = 80              # the height of a storey
GROUND = 84              # ... and of a ground floor; its sprite is KERB higher
KERB = 6


def grid(w, h):
    Y, X = np.mgrid[0:h, 0:w]
    return X + .5, Y + .5


def blank(w, h):
    return np.zeros((h, w, 4), np.float32)


def paint(img, mask, L, rp, alpha=255.):
    """Fill mask with ramp colours chosen by light value L (0..1)."""
    n = len(rp)
    idx = np.clip((np.asarray(L, np.float32) * n).astype(int), 0, n - 1)
    idx = np.broadcast_to(idx, mask.shape)
    img[mask, :3] = rp[idx[mask]]
    a = np.broadcast_to(np.asarray(alpha, np.float32), mask.shape)
    img[mask, 3] = a[mask]


def put(img, mask, col, alpha=255.):
    img[mask, :3] = col
    img[mask, 3] = alpha


def box(img, x0, y0, x1, y1, col, a=255.):
    """Fill the pixels x0 <= x < x1, y0 <= y < y1."""
    x0, y0 = max(int(x0), 0), max(int(y0), 0)
    if x1 > x0 and y1 > y0:
        img[y0:int(y1), x0:int(x1), :3] = col
        img[y0:int(y1), x0:int(x1), 3] = a


def stamp(img, sprite, x0, y0):
    """Lay a sprite over img with its top left corner at (x0, y0)."""
    h, w = sprite.shape[:2]
    sel = sprite[..., 3] > 0
    img[y0:y0 + h, x0:x0 + w][sel] = sprite[sel]


def ell(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def hash2(ix, iy, seed):
    v = np.sin(ix * 127.1 + iy * 311.7 + seed * 74.7) * 43758.5453
    return v - np.floor(v)


def pix(rows, key):
    """A sprite from a letter map: key maps a letter to (r, g, b) or (r, g, b, a); '.' is empty."""
    h, w = len(rows), max(len(r) for r in rows)
    img = blank(w, h)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                c = key[ch]
                img[j, i] = (*c[:3], c[3] if len(c) > 3 else 255)
    return img


def sag(img, x0, y0, x1, y1, drop, col):
    """A cable hanging from (x0, y0) to (x1, y1), drop pixels lower in the middle; one pixel thick."""
    prev = None
    for xx in range(x0, x1 + 1):
        t = (xx - x0) / max(x1 - x0, 1)
        yy = int(round(y0 + (y1 - y0) * t + drop * 4 * t * (1 - t)))
        lo, hi = (yy, yy) if prev is None else sorted((prev + (1 if yy > prev else -1 if yy < prev else 0), yy))
        box(img, xx, lo, xx + 1, hi + 1, col)
        prev = yy


# ------------------------------------------------------------------ parts of a wall
def wall(w, h, rp, seed, base=2):
    """A flat wall with damp running down it here and there and a few chips."""
    img = blank(w, h)
    box(img, 0, 0, w, h, rp[base])
    rnd = random.Random(seed)
    for _ in range(w * h // 1400):
        x, y, ln = rnd.randrange(w), rnd.randrange(h - 6), rnd.randrange(5, 18)
        box(img, x, y, x + 1, min(y + ln, h), rp[base - 1])
    for _ in range(w * h // 2600):
        x, y = rnd.randrange(w - 3), rnd.randrange(h)
        box(img, x, y, x + rnd.randrange(2, 4), y + 1, rp[base + 1])
    return img


def tiles(img, x0, y0, x1, y1, rp=TI):
    """Glazed tiles of 6 x 6 pixels with their joint: a face, a paler top edge, a dark joint at the right and below.
    (All alike: a tile here and there darker costs bytes nobody sees in this light.)"""
    X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
    fx, fy = X % 6, Y % 6
    joint = (fx == 5) | (fy == 5)
    top = (fy == 0) & ~joint
    img[y0:y1, x0:x1, :3] = np.where(joint[..., None], rp[0], np.where(top[..., None], rp[3], rp[2]))
    img[y0:y1, x0:x1, 3] = 255


def ledge(img, w, y):
    """The edge of a floor slab, standing a little proud of the wall."""
    box(img, 0, y, w, y + 1, ST[3])
    box(img, 0, y + 1, w, y + 3, ST[2])
    box(img, 0, y + 3, w, y + 4, ST[0])


def downpipe(img, x, y0, y1):
    box(img, x, y0, x + 1, y1, MT[3])
    box(img, x + 1, y0, x + 2, y1, MT[2])
    box(img, x + 2, y0, x + 3, y1, MT[0])
    for yy in range(y0 + 22, y1, 40):                      # a strap round it
        box(img, x - 1, yy, x + 4, yy + 2, MT[3])
        box(img, x - 1, yy + 1, x + 4, yy + 2, MT[1])


def window(img, x0, y0, kind="", grime=()):
    """A steel window, 30 x 40: a top light over two casements, a sill, damp under the sill. kind: blind, drape,
    vent, bars, half (a blind half way down) or board (boarded up); grime: more damp streaks under the sill, as
    (x, length). The glass is half see-through: the scene puts a coloured light behind some windows, and it shows
    between the frame, the blind and the bars as it would."""
    box(img, x0, y0, x0 + 30, y0 + 40, MT[3])
    box(img, x0 + 1, y0 + 1, x0 + 29, y0 + 39, GL[0], 120)
    box(img, x0 + 1, y0 + 12, x0 + 29, y0 + 13, MT[2])
    box(img, x0 + 14, y0 + 13, x0 + 16, y0 + 39, MT[2])
    for i in range(7):                                     # a pale slant of reflection in the top light ...
        box(img, x0 + 5 + i, y0 + 9 - i, x0 + 8 + i, y0 + 10 - i, GL[2])
    for i in range(10):                                    # ... and in one casement
        box(img, x0 + 18 + i // 2, y0 + 33 - i, x0 + 20 + i // 2, y0 + 34 - i, GL[2])
    if kind == "blind":
        for yy in range(y0 + 13, y0 + 31, 2):
            box(img, x0 + 1, yy, x0 + 14, yy + 1, GL[3])
            box(img, x0 + 16, yy, x0 + 29, yy + 1, GL[3])
    elif kind == "drape":
        box(img, x0 + 1, y0 + 13, x0 + 14, y0 + 34, (52, 30, 44))
        for xx in range(x0 + 3, x0 + 14, 3):
            box(img, xx, y0 + 13, xx + 1, y0 + 34 - (xx % 2), (66, 40, 56))
        box(img, x0 + 1, y0 + 33, x0 + 5, y0 + 34, GL[0])
    elif kind == "vent":
        x, y = grid(img.shape[1], img.shape[0])
        r = np.hypot(x - (x0 + 21.5), y - (y0 + 6.5))
        put(img, r <= 5, MT[2])
        put(img, r <= 4, GL[0])
        put(img, (r <= 4) & ((np.abs(x - x0 - 21.5) < .6) | (np.abs(y - y0 - 6.5) < .6)), MT[1])
    elif kind == "bars":
        for xx in range(x0 + 4, x0 + 28, 4):
            box(img, xx, y0 + 13, xx + 1, y0 + 39, MT[2])
    elif kind == "half":                                   # a blind let down half way
        for yy in range(y0 + 13, y0 + 23, 2):
            box(img, x0 + 1, yy, x0 + 14, yy + 1, GL[3])
            box(img, x0 + 16, yy, x0 + 29, yy + 1, GL[3])
        box(img, x0 + 1, y0 + 23, x0 + 29, y0 + 24, MT[1])
    box(img, x0 - 2, y0 + 40, x0 + 32, y0 + 41, ST[3])
    box(img, x0 - 2, y0 + 41, x0 + 32, y0 + 42, ST[0])
    for xx, ln in ((x0 + 3, 9), (x0 + 11, 5), (x0 + 24, 12)) + grime:
        box(img, xx, y0 + 42, xx + 1, y0 + 42 + ln, img[y0 + 44, x0 - 3, :3] * .82)
    if kind == "board":                                    # boarded up: four planks nailed across the frame
        for i, yy in enumerate((y0 + 3, y0 + 13, y0 + 22, y0 + 31)):
            sl = (i % 2) * 2 - 1
            for xx in range(x0 - 1, x0 + 31):
                d = int((xx - x0) * sl * .07)
                box(img, xx, yy + d, xx + 1, yy + d + 5, WD[1 if (xx + i) % 9 else 0])
                box(img, xx, yy + d, xx + 1, yy + d + 1, WD[2])
                box(img, xx, yy + d + 5, xx + 1, yy + d + 6, INK, 175)
            box(img, x0 + 1, yy + 2 + int(-sl * .07), x0 + 2, yy + 3, MT[4])
            box(img, x0 + 28, yy + 2 + int(sl * 2), x0 + 29, yy + 3 + int(sl * 2), MT[4])


def leaves(img, cx, cy, rx, ry, seed):
    """A clump of leaves: dark greens in patches, ragged at the edge."""
    x, y = grid(img.shape[1], img.shape[0])
    m = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= .6 + .5 * hash2(np.floor(x), np.floor(y), seed)
    paint(img, m, np.clip(.3 + .6 * hash2(np.floor(x / 3), np.floor((y + x) / 3), seed + 3) - .25 * (y - cy) / ry, .05, .95), LF)


CAGE = (-6, 14)          # where the cage's sprite goes, from the top left corner of the window it hangs in front of


def cage():
    """An iron cage balcony, 44 x 48, to hang in front of a window: pots in it, their plants coming through the
    bars, trailers hanging under its floor."""
    w, h = 44, 48
    img = blank(w, h)
    b1 = 30                                                # its floor
    for px_ in (7, 26):
        box(img, px_, b1 - 6, px_ + 8, b1, (70, 38, 28))
        box(img, px_ - 1, b1 - 6, px_ + 9, b1 - 5, (96, 54, 36))
    leaves(img, 11, b1 - 11, 7, 6, 21)
    leaves(img, 30, b1 - 14, 6, 9, 5)
    for xx in range(1, 42, 4):
        box(img, xx, 0, xx + 1, b1, MT[3])
    box(img, 1, 0, 42, 2, MT[3])
    box(img, 1, 0, 42, 1, MT[4])
    box(img, 1, 15, 42, 16, MT[2])
    box(img, 0, b1, 43, b1 + 3, MT[2])
    box(img, 0, b1, 43, b1 + 1, MT[4])
    box(img, 0, b1 + 3, 43, b1 + 4, INK, 175)
    leaves(img, 14, b1 - 9, 3, 3, 9)
    leaves(img, 34, b1 - 17, 3, 3, 2)
    for vx, ln in ((4, 9), (19, 14), (36, 7)):
        for i in range(ln):
            box(img, vx + (i % 4 < 2), b1 + 4 + i, vx + (i % 4 < 2) + 1, b1 + 5 + i, LF[3 if i % 3 == 0 else 2])
    return img


def louvre(img, x0, y0, w, h):
    box(img, x0, y0, x0 + w, y0 + h, MT[3])
    box(img, x0 + 1, y0 + 1, x0 + w - 1, y0 + h - 1, GL[0])
    for yy in range(y0 + 2, y0 + h - 1, 2):
        box(img, x0 + 1, yy, x0 + w - 1, yy + 1, MT[1])


def sheet_roof(img, x0, y0, w, h, rp, edge):
    """A corrugated sheet sloping toward us: ridges two pixels wide, a pale front edge, a line of shade under it."""
    for xx in range(x0, x0 + w):
        box(img, xx, y0, xx + 1, y0 + h - 2, rp[1 + ((xx - x0) // 2) % 2])
    box(img, x0, y0, x0 + w, y0 + 1, rp[0])
    box(img, x0, y0 + h - 2, x0 + w, y0 + h - 1, edge)
    box(img, x0, y0 + h - 1, x0 + w, y0 + h, INK, 175)


def rotor(f, d=15):
    """The fan of an air conditioner, in its round opening: three blades, 40 degrees on from frame to frame, so
    that three frames make one third of a turn and the turning goes on without a jump."""
    x, y = grid(d, d)
    c = d / 2
    r = np.hypot(x - c, y - c)
    a = (np.degrees(np.arctan2(y - c, x - c)) - f * 40 - r * 7) % 120
    img = blank(d, d)
    put(img, r <= c, GL[0])
    blade = (r > 1.6) & (r < c - 1) & (a < 46)
    put(img, blade, MT[2])
    put(img, blade & (a < 15), MT[4])
    put(img, r <= 1.6, MT[4])
    return img


def ac():
    """An air conditioner on its brackets, 34 x 23: the fan (its opening is 15 across, at 4, 3), a grille, rust that
    has run down from it, and the drain hose at its lower right (31, 23), which drips."""
    img = blank(34, 23)
    x0 = y0 = 0
    box(img, x0, y0 + 2, x0 + 34, y0 + 19, MT[2])
    box(img, x0, y0 + 2, x0 + 34, y0 + 3, MT[4])
    box(img, x0, y0 + 18, x0 + 34, y0 + 19, MT[0])
    box(img, x0 + 33, y0 + 3, x0 + 34, y0 + 18, MT[1])
    x, y = grid(img.shape[1], img.shape[0])
    put(img, (np.hypot(x - (x0 + 11.5), y - (y0 + 10.5)) <= 8.4) & (y > y0 + 3) & (y < y0 + 18), MT[1])
    stamp(img, rotor(0), x0 + 4, y0 + 3)
    for i in range(4):
        box(img, x0 + 23, y0 + 5 + 3 * i, x0 + 31, y0 + 6 + 3 * i, MT[0])
        box(img, x0 + 23, y0 + 6 + 3 * i, x0 + 31, y0 + 7 + 3 * i, MT[3])
    box(img, x0 + 24, y0 + 19, x0 + 26, y0 + 23, (74, 40, 30), 175)
    box(img, x0 + 3, y0 + 19, x0 + 5, y0 + 22, MT[0])
    box(img, x0 + 28, y0 + 19, x0 + 30, y0 + 22, MT[0])
    box(img, x0 + 31, y0 + 19, x0 + 32, y0 + 23, MT[4])
    return img


AC_AT = (106, 34)        # where an air conditioner hangs on a plaster storey's pier; its hose ends at (+31, +23)


# ------------------------------------------------------------------ what one storey has that the next has not
def patch(img, x0, y0, w, h, rp, seed):
    """A patch where the render has gone damp and dark, ragged at its edge, a pale lip along its top."""
    rnd = random.Random(seed)
    for yy in range(y0, y0 + h):
        a, b = x0 + rnd.randrange(0, 3), x0 + w - rnd.randrange(0, 3)
        box(img, a, yy, b, yy + 1, rp[1])
        if rnd.random() < .4:
            xx = rnd.randrange(a, b - 1)
            box(img, xx, yy, xx + 2, yy + 1, rp[2])
    box(img, x0 + 1, y0 - 1, x0 + w - 1, y0, rp[3])


def crack(img, x, y, n, rp, seed):
    """A crack in the render, wandering down."""
    rnd = random.Random(seed)
    for _ in range(n):
        box(img, x, y, x + 1, y + 1, rp[0])
        x += rnd.choice((-1, 0, 1, 1))
        y += 1


def conduit(img, x, y0, y1):
    """A conduit run down the wall, clipped to it every so often."""
    box(img, x, y0, x + 1, y1, MT[3])
    box(img, x + 1, y0, x + 2, y1, MT[1])
    for yy in range(y0 + 6, y1, 18):
        box(img, x - 1, yy, x + 3, yy + 1, MT[4])


def jbox(img, x, y, w=7, h=8):
    """A junction box: a grey case, its lid's edge, a screw."""
    box(img, x, y, x + w, y + h, MT[2])
    box(img, x, y, x + w, y + 1, MT[4])
    box(img, x + w - 1, y + 1, x + w, y + h, MT[0])
    box(img, x + 2, y + 3, x + 3, y + 4, MT[0])


def bracket(img, x, y, rp):
    """The brackets an air conditioner hung on, empty now, and the rust it left running down the wall."""
    for bx in (x + 3, x + 27):
        box(img, bx, y, bx + 4, y + 2, MT[2])
        box(img, bx + 3, y - 6, bx + 4, y, MT[2])
        box(img, bx + 1, y + 2, bx + 2, y + 10, (60, 38, 32))
    box(img, x + 12, y - 10, x + 13, y + 6, (58, 40, 34))


def holes(img, x0, y0, cells, seed):
    """Tiles fallen off: the grey render under them shows, rough, in a ragged cluster of 6 x 6 cells."""
    rnd = random.Random(seed)
    for i in range(cells):
        cx, cy = x0 + 6 * rnd.randrange(0, 4), y0 + 6 * rnd.randrange(0, 3)
        box(img, cx, cy, cx + 6, cy + 6, (38, 36, 46))
        box(img, cx + rnd.randrange(0, 4), cy + rnd.randrange(1, 5), cx + 6, cy + 6, (31, 29, 38))
        box(img, cx, cy, cx + 6, cy + 1, (24, 22, 30))


def odd_tiles(img, x0, y0, cells, seed):
    """Tiles put back that do not match: a greener glaze."""
    rnd = random.Random(seed)
    for i in range(cells):
        cx, cy = x0 + 6 * rnd.randrange(0, 5), y0 + 6 * rnd.randrange(0, 3)
        box(img, cx, cy, cx + 5, cy + 5, TD[0])
        box(img, cx, cy, cx + 5, cy + 1, TD[1])


def extras(img, items, rp, seed):
    """Paint the extras a storey variant has: patch, crack, conduit, jbox, ac, bracket, holes, odd, cable."""
    for it in items:
        k, a = it[0], it[1:]
        if k == "patch":
            patch(img, *a, rp, seed)
        elif k == "crack":
            crack(img, *a, rp, seed + 1)
        elif k == "conduit":
            conduit(img, *a)
        elif k == "jbox":
            jbox(img, *a)
        elif k == "ac":
            stamp(img, ac(), *a)
            box(img, a[0] + 24, a[1] + 23, a[0] + 25, a[1] + 34, (54, 38, 34))
        elif k == "bracket":
            bracket(img, *a, rp)
        elif k == "holes":
            holes(img, *a, seed)
        elif k == "odd":
            odd_tiles(img, *a, seed)
        elif k == "cable":
            sag(img, *a, INK)


# ------------------------------------------------------------------ the left buildings: plaster
def storey_a(w1="blind", w2="", items=(), grime=()):
    """A plaster storey: two windows and a blank pier with a louvre and a conduit. The pier is where the light box
    and the air conditioners hang; cages hang in front of the windows where the scene wants them. Storeys differ in
    what their windows have (w1, w2: see window()) and in items (see extras()); the base is the default."""
    img = wall(LW, STOREY, PL, 3)
    box(img, 0, 0, LW, 2, PL[1])
    extras(img, [i for i in items if i[0] in ("patch", "crack")], PL, 11 + len(items))
    window(img, 12, 18, w1, grime[:1])
    window(img, 58, 18, w2, grime[1:])
    downpipe(img, 3, 0, STOREY)
    if not any(i[0] in ("ac", "bracket", "conduit") and i[1] > 110 for i in items):
        louvre(img, 122, 28, 14, 9)
    box(img, 96, 67, LW, 68, MT[3])
    box(img, 96, 68, LW, 69, PL[0])
    box(img, 104, 63, 111, 71, MT[2])
    box(img, 104, 63, 111, 64, MT[4])
    extras(img, [i for i in items if i[0] not in ("patch", "crack")], PL, 11)
    ledge(img, LW, STOREY - 4)
    return img


def crate(img, x0, y0, w, h, rim=None):
    """A wooden crate of slats. rim: the colour of the edge that faces a light, if one does."""
    box(img, x0, y0, x0 + w, y0 + h, WD[1])
    for yy in range(y0 + 4, y0 + h - 1, 4):
        box(img, x0 + 1, yy, x0 + w - 1, yy + 1, WD[0])
    box(img, x0, y0, x0 + w, y0 + 1, WD[3] if rim is None else rim)
    box(img, x0, y0 + 1, x0 + 2, y0 + h, WD[2])
    box(img, x0 + w - 2, y0 + 1, x0 + w, y0 + h, WD[2])
    box(img, x0, y0 + h - 1, x0 + w, y0 + h, WD[0])


def monitor(img, x0, y0):
    """An old tube monitor, 26 x 20. Its screen, 16 x 11 at (x0 + 4, y0 + 3), is animated in the scene."""
    box(img, x0, y0, x0 + 26, y0 + 18, MT[2])
    box(img, x0, y0, x0 + 26, y0 + 1, MT[4])
    box(img, x0 + 25, y0 + 1, x0 + 26, y0 + 18, MT[1])
    box(img, x0, y0 + 17, x0 + 26, y0 + 18, MT[0])
    box(img, x0 + 3, y0 + 2, x0 + 21, y0 + 15, MT[0])
    box(img, x0 + 4, y0 + 3, x0 + 20, y0 + 14, CY[0])
    box(img, x0 + 22, y0 + 4, x0 + 24, y0 + 6, MT[4])
    box(img, x0 + 22, y0 + 8, x0 + 24, y0 + 10, MT[0])
    box(img, x0 + 22, y0 + 12, x0 + 24, y0 + 13, CY[2])
    box(img, x0 + 6, y0 + 18, x0 + 20, y0 + 20, MT[1])


def kerb(img, w, y, lit=None, rp=JD):
    """The kerb along the foot of a building. lit(x) -> 0..2: light spilling on it, in the tones of rp."""
    box(img, 0, y, w, y + 1, ST[3])
    box(img, 0, y + 1, w, y + KERB - 1, ST[1])
    box(img, 0, y + KERB - 1, w, y + KERB, INK)
    if lit is not None:
        for xx in range(w):
            k = lit(xx)
            if k:
                box(img, xx, y, xx + 1, y + 1, rp[1 + k])
                box(img, xx, y + 1, xx + 1, y + KERB - 1, rp[k - 1])


SCREENS = ((70, 51), (17, 37), (70, 31))        # the three monitors' screens in the left ground floor (16 x 11 each)


def ground_left():
    """The left ground floor: an arcade of old screens in an alcove under a sheet roof (the roof is its own sprite).
    Three tube monitors still run, one on a stack of crates, two one on the other; a rack with pilot lights
    between them. Beside the alcove the foot of the pier, damp, with a meter box. The keg stands in front of the
    pier; the scene puts it there."""
    w, h = LW, GROUND + KERB
    img = wall(w, h, PL, 5)
    box(img, 0, 0, w, 2, PL[1])
    downpipe(img, 3, 0, GROUND)
    box(img, 8, 10, 112, GROUND, DARK)                     # the alcove
    box(img, 12, 14, 108, 64, (17, 12, 26))                # its back wall
    crate(img, 12, 68, 26, 16)
    crate(img, 15, 54, 22, 14, PK[1])
    crate(img, 64, 68, 30, 16, TD[3])
    for (sx, sy) in SCREENS:
        monitor(img, sx - 4, sy - 3)
    box(img, 44, 56, 58, GROUND, MT[1])                    # the rack, and its pilot lights
    box(img, 44, 56, 58, 57, MT[3])
    for lx, ly, c in ((47, 61, JD[3]), (51, 61, PK[3]), (47, 67, CY[3]), (54, 67, LN[3]), (51, 73, JD[3])):
        box(img, lx, ly, lx + 1, ly + 1, c)
    sag(img, 92, 60, 104, 80, 6, INK)                      # a lead
    crate(img, 96, 72, 14, 12)
    box(img, 96, 72, 97, GROUND, TD[2])
    # the pier: a meter box, the conduit to it, damp and weeds at its foot
    box(img, 112, 10, 113, GROUND, PL[1])
    box(img, 120, 28, 136, 48, MT[2])
    box(img, 120, 28, 136, 29, MT[4])
    box(img, 123, 32, 133, 39, GL[1])
    box(img, 124, 33, 128, 34, TD[3])
    box(img, 123, 42, 126, 45, MT[0])
    box(img, 128, 0, 129, 28, MT[3])
    box(img, 114, 66, w, GROUND, PL[1])
    leaves(img, 118, GROUND - 2, 3.5, 3, 4)
    leaves(img, 153, GROUND - 3, 3, 4, 7)
    kerb(img, w, GROUND)
    return img


def awning(w=112, h=13):
    img = blank(w, h)
    sheet_roof(img, 0, 0, w, h, TD, TD[3])
    for x0 in (17, 58, 59, 88):                            # rust
        box(img, x0, 3, x0 + 1, 9, (58, 40, 34))
    return img


# ------------------------------------------------------------------ the right building: glazed tiles
def storey_t(w1="bars", w2="vent", items=(), grime=()):
    """A storey of the tiled building: two windows, a blank stretch with a vent (where the signs hang), the down
    pipe at the outer edge. Variants as storey_a()."""
    img = blank(RW, STOREY)
    tiles(img, 0, 0, RW, STOREY)
    box(img, 0, 0, RW, 2, TI[0])
    extras(img, [i for i in items if i[0] in ("holes", "odd")], TI, 5 + len(items))
    for (x0, y0, w, h), kind, gr in (((16, 18, 30, 40), w1, grime[:1]), ((68, 18, 30, 40), w2, grime[1:])):
        # (grime on tiles shows as a darker streak of glaze)
        window(img, x0, y0, kind, gr)
    if not any(i[0] in ("ac", "bracket") for i in items):
        louvre(img, 122, 44, 16, 9)
    downpipe(img, 159, 0, STOREY)
    extras(img, [i for i in items if i[0] not in ("holes", "odd")], TI, 5)
    ledge(img, RW, STOREY - 4)
    return img


SHOP = (114, 24)         # the lit window in the right ground floor: its top left corner


def shop_window(img, x0, y0):
    """The pharmacy's window: a steel window like those upstairs (30 x 40: a top light over two casements, bars, a
    sill), and the light is on inside. Through the top light the tube under the ceiling; under it the room, jade,
    brightest near the tube; a counter along the bottom. The bars stand dark against it."""
    box(img, x0, y0, x0 + 30, y0 + 40, MT[3])
    box(img, x0 + 1, y0 + 1, x0 + 29, y0 + 12, JD[1])                  # the top light: the ceiling
    box(img, x0 + 6, y0 + 4, x0 + 24, y0 + 6, JD[4])                   # the tube, and its light on the ceiling
    box(img, x0 + 4, y0 + 6, x0 + 26, y0 + 7, JD[3])
    box(img, x0 + 1, y0 + 13, x0 + 29, y0 + 20, JD[3])                 # the room
    box(img, x0 + 1, y0 + 20, x0 + 29, y0 + 33, JD[2])
    box(img, x0 + 1, y0 + 33, x0 + 29, y0 + 34, JD[0])                 # the counter
    box(img, x0 + 1, y0 + 34, x0 + 29, y0 + 39, JD[1])
    box(img, x0 + 1, y0 + 12, x0 + 29, y0 + 13, MT[2])
    box(img, x0 + 14, y0 + 13, x0 + 16, y0 + 39, MT[2])
    for xx in range(x0 + 4, x0 + 28, 4):
        box(img, xx, y0 + 13, xx + 1, y0 + 39, MT[1])
    box(img, x0 - 2, y0 + 40, x0 + 32, y0 + 41, ST[3])
    box(img, x0 - 2, y0 + 41, x0 + 32, y0 + 42, ST[0])
    for xx, ln in ((x0 + 3, 9), (x0 + 11, 5), (x0 + 24, 12)):
        box(img, xx, y0 + 42, xx + 1, y0 + 42 + ln, img[y0 + 44, x0 - 3, :3] * .82)


def ground_right():
    """The right ground floor: tiles over a low teal dado, and standing on the dado the window of the all-night
    pharmacy, lit (its cross hangs over it, a storey up). The kerb in front takes a little of that light. Two vending
    machines stand against the wall; the scene puts them there."""
    w, h = RW, GROUND + KERB
    x0, y0 = SHOP
    rail = y0 + 42                                         # the top of the dado: the window's sill stands on it
    img = blank(w, h)
    tiles(img, 0, 0, w, rail)
    tiles(img, 0, rail, w, GROUND, np.array((TD[0], TD[1], TD[1], TD[2])))
    box(img, 0, 0, w, 2, TI[0])
    box(img, 0, rail, w, rail + 1, ST[2])
    downpipe(img, 159, 0, GROUND)
    shop_window(img, x0, y0)
    kerb(img, w, GROUND, lambda xx: 1 if x0 - 4 <= xx < x0 + 34 else 0)
    return img


def vending_v1():
    """A vending machine, 26 x 48: the maker's mark on a lit panel, a lit window with three shelves of cans, the
    slot and three buttons down its right side, the flap at the bottom. Its light is cyan; the scene turns the
    second one pink."""
    w, h = 26, 48
    img = blank(w, h)
    box(img, 0, 0, w, h - 1, MT[1])
    box(img, 0, 0, w, 1, MT[4])
    box(img, 0, 1, 1, h - 1, MT[3])
    box(img, w - 1, 1, w, h - 1, MT[0])
    box(img, 1, h - 1, 4, h, INK)
    box(img, w - 4, h - 1, w - 1, h, INK)
    box(img, 2, 3, w - 2, 10, CY[2])                       # the panel
    box(img, 3, 4, w - 3, 9, CY[3])
    for xx, ya, yb in ((6, 5, 8), (9, 6, 8), (12, 5, 7), (15, 6, 8), (18, 5, 8)):
        box(img, xx, ya, xx + 2, yb, CY[4])
    box(img, 2, 12, 19, 34, CY[4])                         # the window
    cans = (PK[3], LN[3], JD[3], PK[2], CY[2])
    for r in range(3):
        yy = 13 + 7 * r
        for c in range(5):
            box(img, 3 + 3 * c, yy, 5 + 3 * c, yy + 5, cans[(c + 2 * r) % 5])
        box(img, 2, yy + 5, 19, yy + 6, CY[2])
    box(img, 20, 12, 24, 34, MT[0])                        # the slot, the buttons
    box(img, 21, 14, 23, 17, MT[3])
    for yy, c in ((20, PK[3]), (24, CY[3]), (28, LN[3])):
        box(img, 21, yy, 23, yy + 2, c)
    box(img, 2, 35, 19, 36, CY[2])
    box(img, 3, 38, 20, 44, MT[0])                         # the flap
    box(img, 3, 38, 20, 39, MT[3])
    return img


# ------------------------------------------------------------------ lights
def bowl(c):
    return pix(("..o...o.....",
                "...o...o....",
                "..o...o.....",
                "...o...o....",
                "............",
                "oooooooooooo",
                "oooooooooooo",
                ".oooooooooo.",
                ".oooooooooo.",
                "..oooooooo..",
                "...oooooo...",
                "..oooooooo.."), {"o": c})


def droplet(c):
    return pix(("...oo...",
                "...oo...",
                "..oooo..",
                "..oooo..",
                ".oooooo.",
                ".oooooo.",
                "oooooooo",
                "oooooooo",
                "oooooooo",
                "oooooooo",
                ".oooooo.",
                "..oooo.."), {"o": c})


def bolt(c):
    return pix((".....ooo",
                "....ooo.",
                "...ooo..",
                "..ooo...",
                ".ooooooo",
                "....ooo.",
                "...ooo..",
                "..ooo...",
                ".ooo....",
                ".oo.....",
                ".o......"), {"o": c})


SIGN_CELLS = ((2, 6), (2, 35), (2, 64))        # the three faces of the light box (18 x 26 each)


def sign():
    """The cyan light box: three faces one over the other in a dark case, a sign on each (a steaming bowl, a drop of
    water, a bolt of lightning: what this street sells). The faces glow evenly; the signs are almost white."""
    w, h = 22, 96
    img = blank(w, h)
    box(img, 0, 3, w, h - 3, (10, 26, 30))
    box(img, 0, 3, w, 4, TD[3])
    box(img, 4, 0, 8, 3, MT[2])
    box(img, 14, 0, 18, 3, MT[2])
    box(img, 4, h - 3, 8, h, MT[2])
    box(img, 14, h - 3, 18, h, MT[2])
    for (cx, cy), art_ in zip(SIGN_CELLS, (bowl, droplet, bolt)):
        box(img, cx, cy, cx + 18, cy + 26, CY[1])
        box(img, cx + 1, cy + 1, cx + 17, cy + 25, CY[2])
        p = art_(CY[4])
        stamp(img, p, cx + (18 - p.shape[1]) // 2, cy + (26 - p.shape[0]) // 2)
    return img


def billboard():
    """The billboard, 88 x 50: a screen in a dark case, a tube of pink light round its picture. The picture: a bowl of
    noodles (a slice of fish cake, spring onion, chopsticks lifting a mouthful), 麵 in cyan, and under it 24H. Its
    scan lines are not painted here: the scene rules them over it, and they crawl."""
    w, h = 88, 50
    img = blank(w, h)
    box(img, 0, 0, w, h, MT[1])
    box(img, 0, 0, w, 1, MT[3])
    for yy in range(2, h - 2):                             # the screen: violet above, magenta below
        t = (yy - 2) / (h - 4)
        box(img, 2, yy, w - 2, yy + 1, VI[0] if t < .38 else (56, 20, 62) if t < .68 else PK[0])
    for x0, y0, x1, y1 in ((5, 4, w - 5, 5), (5, h - 5, w - 5, h - 4), (4, 5, 5, h - 5), (w - 5, 5, w - 4, h - 5)):
        box(img, x0, y0, x1, y1, PK[2])
    x, y = grid(w, h)
    cx = 28
    # the noodles heaped over the rim, in waves
    heap = (y > 22) & (y < 29) & (np.abs(x - cx) < 15.5 - (28.5 - y) * 1.1)
    put(img, heap, LN[4])
    put(img, heap & ((np.floor(y) + np.round(1.2 * np.sin(x * .9))) % 2 == 0), LN[3])
    # a slice of fish cake, two bits of spring onion
    put(img, ell(x, y, cx + 9, 24.5, 3.6, 2.6), PK[4])
    put(img, ell(x, y, cx + 9, 24.5, 1.3, .9), PK[3])
    for ox, oy in ((-8, 25), (-3, 23)):
        box(img, cx + ox, oy, cx + ox + 2, oy + 1, JD[3])
    # the chopsticks, and the mouthful they lift out of the bowl
    for i in range(17):
        xx, yy = cx + 5 + i, 22 - int(round(i * .85))
        box(img, xx, yy, xx + 2, yy + 1, CY[4])
        box(img, xx + 2, yy + 2, xx + 4, yy + 3, CY[3])
    for sx_ in (cx + 3, cx + 5, cx + 7):
        box(img, sx_, 19 + (sx_ - cx - 3) // 2, sx_ + 1, 25, LN[4])
    # the bowl: a pale rim, a band round it, a foot
    box(img, cx - 15, 28, cx + 16, 29, PK[4])
    box(img, cx - 16, 29, cx + 17, 30, PK[4])
    for yy in range(30, 40):
        hw = 15.6 - (yy - 30) * .85
        put(img, (np.abs(x - cx - .5) < hw) & (np.floor(y) == yy), PK[2] if yy in (33, 34) else PK[3])
    put(img, (np.abs(x - cx - .5) < 12.5) & (np.floor(y) == 33) & (np.floor(x) % 4 < 2), PK[4])
    for yy in range(30, 36):
        xx = int(cx - 13 + (yy - 30) * .85)
        box(img, xx, yy, xx + 2, yy + 1, PK[4])
    box(img, cx - 7, 40, cx + 8, 42, PK[2])
    # 麵 (Microsoft JhengHei Bold at 24 px, tools/glyphs.py), and 24H under it in a 3 x 5 face
    stamp(img, pix(G_MIAN_B, {"#": CY[4]}), 59, 7)
    stamp(img, pix(("###.#.#.#.#", "..#.#.#.#.#", "###.###.###", "#.....#.#.#", "###...#.#.#"), {"#": PK[4]}), 64, 34)
    return img


def cross(f):
    """The pharmacy's cross, 30 x 30, in jade on a dark plate. It pulses: all alight, then only its outline, then
    only its heart."""
    w = 30
    img = blank(w, w)
    box(img, 0, 0, w, w, (6, 30, 22))
    for cx_, cy_ in ((0, 0), (w - 1, 0), (0, w - 1), (w - 1, w - 1)):
        img[cy_, cx_] = 0
    X, Y = np.abs(np.mgrid[0:w, 0:w][::-1] - 14.5)         # how far from the middle, which lies between two pixels
    arm = ((X < 5) & (Y < 11)) | ((Y < 5) & (X < 11))      # arms ten thick and twenty-two long
    inner = ((X < 3) & (Y < 9)) | ((Y < 3) & (X < 9))      # ... of which the outer two pixels are the outline
    put(img, arm, (JD[3], JD[4], JD[1])[f])
    put(img, inner if f < 2 else (X < 5) & (Y < 5), (JD[4], JD[1], JD[4])[f])
    return img


# pixel glyphs (tools/glyphs.py): Microsoft JhengHei Bold drawn with no smoothing, whose strokes are two pixels wide,
# like neon tubes. 夜 and 市 at 22 px; 酒, 電 and 玩 at 20 px; 麵 at 24 px
G_YE = (".......###.........", "........##.........", "###################", "###################", "...................",
        "....##....#........", "...##....########..", "...##....########..", "..##....##.....##..", ".###...####....##..",
        "####...#..###..##..", "####..###..#####...", "#.##.#####...###...", "..##....##...##....", "..##.....##.##.....",
        "..##......####.....", "..##.....#####.....", "..##...####.#####..", "..##.####.....#####", "..##.##..........#.")
G_SHI = (".......##..........", "........##.........", "###################", "###################", "........##.........",
         "........##.........", "........##.........", ".################..", ".################..", ".##.....##.....##..",
         ".##.....##.....##..", ".##.....##.....##..", ".##.....##.....##..", ".##.....##.....##..", ".##.....##.....##..",
         ".##.....##.....##..", ".##.....##..#####..", "........##..#####..", "........##.........", "........##.........")
G_JIU = ("##...............", ".##.#############", "..###############", "...#....##.##....", ".....###########.",
         "#....###########.", "##...##.##.##.##.", ".##..##.##.##.##.", "..##.##.##.##.##.", ".....####..#####.",
         "..#..####..#####.", "..##.##.......##.", "..#..###########.", ".##..###########.", ".##..##.......##.",
         "##...###########.", "##...###########.", "#....#........##.")
G_DIAN = ("################.", ".......##........", "################.", "#......##......#.", "#.###..##...##.#.",
          "#....#.######..#.", "..###..##...##...", ".................", ".##############..", ".#.....##....##..",
          ".##############..", ".#.....##....##..", ".##############..", ".......##........", ".......##......##",
          ".......##########", "........########.")
G_WAN = ("######..#########.", "######..#########.", "...#..............", "...#..............", "...#..............",
         "...#...###########", ".#####.###########", ".#####...##..##...", "...#.....##..##...", "...#.....##..##...",
         "...#..#..##..##...", "...####..##..##...", "...###...#...##.#.", ".####...##...##.##", "###....##....##.##",
         ".#....###....#####", "......#......####.")


G_MIAN_B = ("....##...............", "....##....##########.", "#########.....##.....", "....##........##.....",
            ".#..##.##.....##.....", "##..##.#..##########.", "###.#####.##.##.#.##.", "#.#.##.##.##.##.#.##.",
            "...####...##.####.##.", "..##..##..##.##.#.##.", "###....##.##.##.#.##.", "#..###..####.##.#.##.",
            "..###.....##.####.##.", ".#######..##.##.#.##.", ".###..##..##.##.#.##.", "####.###..##.##.#.##.",
            "#######...##########.", "#..###...............", "...#####.............", ".###.################",
            "##......############.")


def plate(w, h, frame):
    """The dark plate of a neon sign, a thin tube of light round its edge."""
    img = blank(w, h)
    box(img, 0, 0, w, h, PLATE)
    box(img, 0, 0, w, 1, frame)
    box(img, 0, h - 1, w, h, frame)
    box(img, 0, 0, 1, h, frame)
    box(img, w - 1, 0, w, h, frame)
    for cx_, cy_ in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        img[cy_, cx_] = 0
    return img


NIGHT = (3, 26)          # where the second character of the night market's sign begins, in that sign (19 x 20)


def night_market():
    """夜市, night market: two characters one over the other in pink neon, 25 x 49. The lower one goes out now and
    then (the scene lays a dark patch over it)."""
    img = plate(25, 49, PK[1])
    stamp(img, pix(G_YE, {"#": PK[3]}), 3, 3)
    stamp(img, pix(G_SHI, {"#": PK[3]}), *NIGHT)
    return img


def bar_ring():
    """酒, a bar: the character in pale cyan inside a ring of pink neon, hung from a bracket; 32 x 35."""
    w, h = 32, 35
    x, y = grid(w, h)
    img = blank(w, h)
    r = np.hypot(x - 16, y - 19)
    put(img, r <= 15.7, PLATE)
    put(img, (r <= 15.7) & (r > 14.2), PK[3])
    put(img, (r <= 14.2) & (r > 13.4), PK[1])
    stamp(img, pix(G_JIU, {"#": CY[4]}), 8, 10)
    box(img, 15, 0, 17, 4, MT[3])
    return img


def arcade():
    """電玩, an arcade: two characters one over the other in violet neon, 24 x 43."""
    img = plate(24, 43, VI[1])
    stamp(img, pix(G_DIAN, {"#": VI[3]}), 4, 3)
    stamp(img, pix(G_WAN, {"#": VI[3]}), 3, 23)
    return img


def chevrons(f):
    """Three arrow heads pointing down, 9 x 17; frame f lights the f-th, so that the light runs down them."""
    img = blank(9, 17)
    rows = ("##.....##", ".##...##.", "..##.##..", "...###...", "....#....")
    for i in range(3):
        stamp(img, pix(rows, {"#": CY[4] if i == f else CY[1]}), 0, 6 * i)
    return img


# ------------------------------------------------------------------ what lives there
BONE, BONE_D, EYE = (230, 212, 176), (182, 158, 122), (40, 24, 32)
MOSS = ((58, 70, 42), (88, 104, 58), (130, 148, 84))
CAP, CAP_CORE, STEM = (120, 236, 170), (224, 255, 236), (176, 214, 190)


BLUSH = (236, 156, 140)


def snail(f):
    """A snail with two glowing mushrooms growing on its shell, 20 x 15, looking right. f = 0: out, its horns up;
    1: flinching, horns half in; 2: gone into its shell, which it has let down on the keg."""
    w, h = 20, 15
    x, y = grid(w, h)
    img = blank(w, h)
    dy = 1 if f == 2 else 0
    if f < 2:
        box(img, 2, h - 2, 18 - f, h - 1, BONE)             # the foot: a long sole, a tail that tapers
        box(img, 0, h - 1, 17 - f, h, BONE_D)
        box(img, 1, h - 2, 2, h - 1, BONE_D)
        top = 7 + 2 * f
        box(img, 14, top + 1, 17, h - 1, BONE)             # the neck and the face, a blush on its cheek
        box(img, 15, top, 17, top + 1, BONE)
        box(img, 17, top + 1, 18, h - 2, BONE)
        box(img, 16, top + 3, 17, top + 4, BLUSH)
        for hx, ht, ex in ((15, 3 + 3 * f, 14), (17, 2 + 3 * f, 17)):      # the horns: a pale eye on each, looking ahead
            box(img, hx, ht + 2, hx + 1, top + 1, BONE)
            box(img, ex, ht, ex + 2, ht + 2, BONE)
            box(img, ex + 1, ht + 1, ex + 2, ht + 2, EYE)
    else:
        box(img, 2, h - 1, 15, h, BONE_D)
    # the shell: mossy, a dark line winding in to its middle, light along its top
    cx, cy, r = 8, 8.4 + dy, 5.6
    rr = np.hypot(x - cx, y - cy)
    an = np.arctan2(y - cy, x - cx)
    shell = (rr <= r) & (y < h - 1 + dy)
    put(img, shell, MOSS[1])
    put(img, shell & ((rr - an / (2 * np.pi) * 2.6 + .4) % 2.6 < .95), MOSS[0])
    put(img, shell & (rr > r - 1.3) & (an < -.5) & (an > -2.7), MOSS[2])
    # the mushrooms: a pale stem, a round cap with a bright middle
    for mx, top, half in ((5, dy, 2), (11, 1 + dy, 1)):
        box(img, mx - half + 1, top, mx + half, top + 1, CAP)
        box(img, mx - half, top + 1, mx + half + 1, top + 3 - (half == 1), CAP)
        box(img, mx, top, mx + 1, top + 2, CAP_CORE)
        box(img, mx, top + 3 - (half == 1), mx + 1, top + 4, STEM)
    return img


def gecko():
    """A gecko on the wall, seen from above, head to the left: pale, as they are; toes spread, its tail in a curve."""
    return pix(("...oo......oo.........",
                "....o.......o.........",
                ".hhhbbbbbbbbbb........",
                "ehhhbbBbbbBbbbtt......",
                "hhhhbbbbbbbbbbbttt....",
                "ehhhbbbBbbbBbbb.tttt..",
                ".hhhbbbbbbbbbb....ttt.",
                "....o.......o.......tt",
                "...oo......oo........."),
               {"b": BONE, "B": BONE_D, "h": BONE, "e": EYE, "o": BONE_D, "t": BONE_D})


def moth(f):
    w, b = BONE, BONE_D
    return pix((("w...w", "ww.ww", ".wbw.", "..b.."),
                (".....", ".w.w.", "wwbww", "..b.."),
                (".....", "..b..", ".wbw.", ".wbw."))[f], {"w": w, "b": b})


def koi(f, w=38, h=17, n=6):
    """A koi made of light, swimming to the right: a hologram, so it is see-through and ruled with scan lines. Cyan,
    with pink on its back and in its fins; a blunt head with barbels, a gill line, a long forked tail that beats over
    n frames (one way; the scene plays them back and forth), and the body bends with it."""
    x, y = grid(w, h)
    img = blank(w, h)
    wave = -1 + 2 * f / (n - 1)
    m = h / 2
    mid = m + .9 * wave * np.sin((x - 12) / 7.)            # the line down its middle
    half = 4.6 * np.clip((x - 9) / 9, 0, 1) ** .6 * np.sqrt(np.clip(1 - np.clip((x - 31) / 5.6, 0, 1) ** 2, 0, 1))     # how deep the body is
    body = (np.abs(y - mid) <= half) & (x > 9)
    back = 12 - x                                          # how far behind the body
    axis = m - wave * back * .34
    spread = 1.2 + back * .5
    tail = (x < 12.5) & (x > .5) & (np.abs(y - axis) <= spread) & ~((x < 5) & (np.abs(y - axis) < (5 - x) * .9))
    dorsal = (x > 15) & (x < 27) & (y < mid - half + .5) & (y > mid - half - 2.6 + np.abs(x - 20) * .28)
    pect = (x > 23) & (x < 29.5) & (y > mid + half - .6) & (y < mid + half + 3.2 - np.abs(x - 25.5) * .75 - .5 * wave)
    vent = (x > 13) & (x < 17.5) & (y > mid + half - .6) & (y < mid + half + 2.2 - np.abs(x - 15) * .8)
    put(img, tail | dorsal | pect | vent, PK[3], 120)
    put(img, tail & (np.abs(y - axis) > spread - 1.1), PK[3], 175)
    put(img, body, CY[3], 175)
    put(img, body & (y < mid - .3) & (np.sin(x * .8 + .6) > .1) & (x < 31), PK[3], 175)
    put(img, body & (x > 33.6), CY[4], 175)
    put(img, (np.abs(x - 32.5) < .6) & (np.abs(y - mid + 1.4) < .6), CY[4])
    put(img, body & (np.abs(x - 30.5) < .5) & (np.abs(y - mid) < half - 1), CY[2], 175)          # the gill line
    put(img, (x > 35) & (x < 37.6) & (np.abs(y - (mid + 2.4 + (x - 35) * .5)) < .55), PK[3], 120)  # a barbel
    solid = img[::2, :, 3] == 175
    img[::2, :, 3] = np.where(solid, 120, img[::2, :, 3])
    return img


def screen(f, w=16, h=11):
    """The old monitor's picture: lines of static, and a pale bar that rolls down it."""
    img = blank(w, h)
    box(img, 0, 0, w, h, CY[0])
    rnd = random.Random(7 + f)
    for yy in range(h):
        if rnd.random() < .7:
            x0 = rnd.randrange(0, w - 3)
            box(img, x0, yy, min(x0 + rnd.randrange(2, 9), w), yy + 1, CY[1 + (rnd.random() < .45)])
        if rnd.random() < .35:
            x0 = rnd.randrange(0, w - 2)
            box(img, x0, yy, x0 + rnd.randrange(1, 4), yy + 1, CY[3])
    bar = (2, 5, 8)[f]
    box(img, 0, bar, w, bar + 1, CY[2])
    box(img, 2 + f, bar, 9 + 2 * f, bar + 1, CY[4])
    return img


def keg_v1():
    """A metal keg, 18 x 23, seen a little from above: two hoops, a flat top (where the snail lives)."""
    w, h = 18, 23
    x, y = grid(w, h)
    img = blank(w, h)
    c = w / 2
    body = (y >= 3) & ~((y > h - 1) & (np.abs(x - c) > c - 1))
    L = np.clip(.66 - .52 * np.abs((x - c) / c - .3), .05, .95)
    paint(img, body, L, KG)
    for hy in (7, 15):
        paint(img, body & (y >= hy) & (y < hy + 2), np.clip(L + .2, 0, .99), KG)
        put(img, body & (y >= hy + 2) & (y < hy + 3), KG[0])
    put(img, body & (y >= h - 1), KG[0])
    top = ell(x, y, c, 2.5, c, 2.6)
    put(img, top, KG[3])
    put(img, ell(x, y, c, 2.5, c - 2, 1.5), KG[1])
    return img


# ------------------------------------------------------------------ underfoot
def ripple(f):
    """The ring a raindrop makes on a puddle, 13 x 5 (rings lie flat, so they are wide and low): it strikes, a small
    ring, a wide faint one; then the next drop."""
    rows = ((".............", ".............", ".....###.....", ".............", "............."),
            (".............", "....#####....", "...#.....#...", "....#####....", "............."),
            ("...###.###...", ".##.......##.", "#...........#", ".##.......##.", "...###.###..."))[f]
    return pix(rows, {"#": (*CY[4], (255, 175, 120)[f])})


def manhole_v1():
    """A manhole cover in the road, 28 x 9 (a circle seen from where we stand): a dark gap round it, a pattern cast
    into it, a little light on its far edge."""
    w, h = 28, 9
    x, y = grid(w, h)
    img = blank(w, h)
    put(img, ell(x, y, w / 2, h / 2, w / 2, h / 2), INK)
    inner = ell(x, y, w / 2, h / 2, w / 2 - 1.6, h / 2 - 1)
    put(img, inner, MT[2])
    put(img, inner & ((np.floor(x) + 2 * np.floor(y)) % 4 == 0), MT[1])
    put(img, inner & ~ell(x, y, w / 2, h / 2 + 1, w / 2 - 1.6, h / 2 - 1), MT[4])
    return img


# ------------------------------------------------------------------ soft sheet
def soften(img, levels=12, step=16):
    """Snap a glow to a few levels of colour and of transparency: enough for something that is always drawn enlarged
    and smoothed, and it lets the soft sheet be stored losslessly. The transparency levels crowd together near zero
    (they are squares), so that a glow fades out without a visible rim."""
    lv = 255 * (np.arange(levels + 1) / levels) ** 2
    img[..., 3] = lv[np.abs(img[..., 3:4] - lv).argmin(-1)]
    img[..., :3] = np.round(img[..., :3] / step) * step
    img[img[..., 3] == 0] = 0
    return img


def glow(d, col=(255, 176, 60), white=.5, strength=1., fall=1.35):
    """A disc of light. fall: how fast it falls off from its middle (1.35: a full halo; 1.8: a tighter one)."""
    x, y = grid(d, d)
    r = np.hypot(x - d / 2, y - d / 2) / (d / 2)
    img = blank(d, d)
    a = np.clip(1 - r, 0, 1) ** fall
    img[..., :3] = np.array(col) * (1 - a[..., None] * white) + 255 * a[..., None] * white
    img[..., 3] = 255 * a * strength
    return soften(img)


FAR = (46, 30, 18)       # the far lane's picture: its size, and how many times enlarged the scene draws it


def far(w=FAR[0], h=FAR[1], ss=6, raw=False):
    """The lane running away from us, out of focus (the scene draws it FAR[2] times enlarged). It is dark. At its far
    end, in the middle, a violet and magenta haze, strongest low down, with a few small lights in it and the wet floor
    giving it back, fainter. Nearer, along both walls, the lane's signs: lights of every neon colour, some of them
    tall, which the enlarging turns into soft discs and bars. Those stand 300 to 370 art pixels from the middle: a
    wide window sees them beside the near buildings, in a narrower one the buildings stand in front of them (and no
    light is where a building's edge would cut it in half). It is painted ss times larger and averaged down, so that
    nothing in it has an edge; and it fades out along its bottom edge, into the paving."""
    X, Y = grid(w * ss, h * ss)
    x, y = X / ss, Y / ss
    cx, gy, fy = w / 2, h * .72, h * .86                   # the middle, the height of the haze, the far floor line
    glowc = np.array((176, 64, 168), np.float32)

    def haze(yy):
        r = np.hypot((x - cx - .3) / 4.2, (yy - gy) / np.where(yy < gy, 9., 4.6))
        return np.clip(1 - r, 0, 1) ** 1.25
    hz = haze(y)
    front = (((x < cx - 2.2) & (y < gy - 2)) | ((x > cx + 2.7) & (y < gy + 1.2)) | (x > cx + 3.8)
             | ((np.abs(y - gy + 7) < .6) & (np.abs(x - cx) < 6)) | ((np.abs(x - cx - 1.3) < .5) & (np.abs(y - gy + 4.6) < 1.5)))
    hz = np.where(front, hz * .3, hz)
    c = LANE + (glowc - LANE) * hz[..., None]
    floor = y > fy
    back = haze(2 * fy - y) * (.42 + .12 * np.sin(y * 9.)) * np.clip(1 - (y - fy) / (h - fy), 0, 1) ** .5
    c = np.where(floor[..., None], LANE + (glowc - LANE) * back[..., None], c)
    pink, cyan, amber, violet, jade = (255, 84, 170), (40, 226, 232), (255, 170, 66), (168, 110, 255), (60, 232, 150)
    lights = (
        # far, small, in the haze
        (-1.2, -1.4, pink, .45, .45), (2.1, -2.8, amber, .32, .32), (-3.9, -4.2, cyan, .38, .38), (4.3, .3, violet, .4, .4),
        (.5, -6.3, cyan, .3, .3), (-5.2, .9, amber, .38, .38),
        # nearer, along the left wall ...
        (-17.3, -10.5, pink, .45, 1.5), (-19.5, -4.2, cyan, .6, .6), (-17.7, 1.4, jade, .5, .5), (-20., -16., violet, .5, 1.1),
        (-18.3, -20.6, cyan, .42, .42), (-19.9, 3.2, pink, .4, .4),
        # ... and the right
        (17.5, -12., cyan, .45, 1.4), (19.7, -5.8, pink, .6, .6), (17.9, .9, violet, .5, .5), (19.9, -16.8, jade, .5, .5),
        (18.6, -21.4, pink, .42, 1.), (19.6, 3., cyan, .4, .4),
    )
    for dx, dy, col, rx, ry in (() if raw else lights):
        k = 1.15 if abs(dx) > 10 else 1.                    # (the walls' lights a little fuller than the far ones)
        c[((x - cx - dx) / (rx * k)) ** 2 + ((y - gy - dy) / (ry * k)) ** 2 <= 1] = col
    img = blank(w, h)
    img[..., :3] = c.reshape(h, ss, w, ss, 3).mean((1, 3))
    if raw:                                                # (for paint.py: the haze alone, unsnapped)
        return img[..., :3]
    yy = np.arange(h)[:, None] + .5
    img[..., 3] = 255 * np.clip((h - yy) / 1.3, 0, 1)
    # (colours are snapped in steps from the lane's dark, so that the dark stays exactly that: the buildings' edges
    # fade to the same colour, and a difference of three shades showed as an edge)
    img[..., :3] = LANE + np.round((img[..., :3] - LANE) / 8) * 8
    return soften(img, levels=12, step=1)


def far_haze():
    """The far lane of rounds 1 to 7A without its lights along the walls: the haze, as colours 0..255."""
    return far(raw=True)


SHADE_O = .38            # (round 8) how dark the shade gets at the corner: a little (it went to the lane's dark until then)


def shade(w=8, h=5):
    """Shade that deepens from left to right until nothing is left: laid over the edge of each building that faces
    the lane, so that it goes back into the lane's dark and has no edge there. (Its first and last columns are doubled and its rows are all alike: the scene
    looks at the middle of it, and nothing from beside it bleeds in.)"""
    img = blank(w, h)
    img[..., :3] = LANE
    img[..., 3] = 255 * SHADE_O * np.clip(.03 + .97 * np.clip((np.arange(w) - 1) / (w - 3), 0, 1)[None, :] ** 1.2, 0, 1)
    return soften(img, levels=14, step=1)

# glyphs of round 7 (tools/glyphs.py): b18 for the signs upstairs; 茶 at b26 and 投影魚 in MingLiU 13 px for the billboard
G_LV = ('..##.....##.....', '...#.....#......', '#######.########', '################', '..#...###.......', '..#....#..#####.', '..####..###.....', '..####..#..#..#.', '..#..#..#..##.#.', '.##..#..#..####.', '.##..#..#..###..', '.##..#..#...#...', '.##..#..#...##..', '.#..##..#...##..', '##..##..#..#.##.', '##.###..####..##', '.#.##..###....#.')
G_DIAN2 = ('.......##.......', '........#.......', '.###############', '.###############', '.##.............', '.##.....##......', '.##.....#######.', '.##.....#######.', '.##.....##......', '.##.....##......', '.##.###########.', '.##.###########.', '.##.##.......##.', '.##.##.......##.', '.#..###########.', '##..###########.', '.#..##.......##.')
G_WANG = ('...#...########', '..##...########', '..#..#.#.#..#.#', '.##.##.#.####.#', '######.#.####.#', '.####..#.####.#', '...#...#..##..#', '..##...#..##..#', '.##.##.#.####.#', '.#.###.#.####.#', '###..#.#.##...#', '.......#.##...#', '.#.#.#.#.####.#', '.#.#.#.#.####.#', '##.###.#....###', '##.....#....###')
G_KA = ('.....##.......', '####.##.......', '####.##...####', '#.#######.####', '#.#######.##.#', '#.##.##.#.##.#', '#.##.##.#.##.#', '#.##.##.#.##.#', '#.##.##.#.##.#', '#.##.#..#.##.#', '#.##.#..#.##.#', '####.#..#.##.#', '######..#.##.#', '#.####..#.####', '...##.###.####', '...##.###.##.#')
G_YA = ('.##############.', '.##############.', '..##......##....', '..##......##....', '..#.......##....', '..##############', '.###############', '.........###....', '........####....', '.......##.##....', '.....###..##....', '....###...##....', '..###.....##....', '####......##....', '.#....######....', '.......####.....')
G_KE = ('.....##......#..', '.#########...#..', '.####....##..#..', '...##.....#..#..', '#######....#.#..', '#######.#....#..', '...###..##...#..', '..####...##..#..', '..#####...##.#..', '.####.#....#####', '##.##..#########', '#..##..####..#..', '...##........#..', '...##........#..', '...##........#..', '...##........#..')
G_XIU = ('...##....#......', '...#....########', '..##...#########', '..######....##..', '.##.##...#..#...', '.##.##....##....', '###.##.########.', '#.#.#####....###', '..#.##....##....', '..#.##.####.##..', '..#.##.##..##...', '..#.##...###..##', '..#.##.###..###.', '..#.##....###...', '..#....#####....', '..#...###.......')
G_LI = ('......#########.', '###############.', '########..##..#.', '..##..##..##..#.', '..##..#########.', '..##..#########.', '.####.##..##..#.', '.####.##..##..#.', '..##..#########.', '..##..#########.', '..##.#....##....', '..#############.', '.####.#########.', '####......##....', '.#....##########', '......##########')
G_DANG = ('..##..##...#..', '..##..##..##..', '##############', '#............#', '#.##########.#', '#.##......##.#', '..##......##..', '..##########..', '..............', '.#############', '.#....##....##', '.#############', '.#....##....##', '.#....##....##', '.#############', '.#..........##')
G_CHA = ('.....###.......##.....', '.....###.......##.....', '###########.##########', '###########.##########', '.....###.......##.....', '.....###..##...##.....', '.........####.........', '........######........', '......####..####......', '.....####....#####....', '..#####...##...######.', '#####.....##.....#####', '###.......##........##', '...################...', '...################...', '..........##..........', '......#...##...##.....', '.....###..##..####....', '...####...##...#####..', '.#####....##.....####.', '####......##.......###', '.#........##........#.')
G_TOU = ('..#...####..', '..#...#..#..', '####..#..#..', '..#...#..#..', '..#..#...###', '..##........', '###..######.', '#.#...#...#.', '..#....#.#..', '..#.....#...', '..#....#.#..', '###..##...##')
G_YING = ('.#####....#.', '.#...#...#..', '.#####..#...', '.#...#.#....', '#######...#.', '...#.....#..', '.#####..#...', '.#...#.#...#', '.#####....#.', '...#.....#..', '.#.#.#..#...', '#.##..##....')
G_YU = ('....#.......', '...######...', '..#....#....', '.##########.', '#.#...#...#.', '..#...#...#.', '..#########.', '..#...#...#.', '..#########.', '............', '.#..#..#..#.', '##..#..#...#')


# ================================================================== round 7
# ------------------------------------------------------------------ holograms, version 2
def scan(img):
    """Hologram scan lines: every other row is fainter (alpha 175 -> 120, 120 -> 70)."""
    a = img[::2, :, 3]
    img[::2, :, 3] = np.where(a == 175, 120, np.where(a == 120, 70, a))
    return img


def tear(img, bands=((.16, .38, 4), (.55, .7, -3)), x0=0, x1=None):
    """The same frame torn sideways: bands of rows (from, to as shares of the height; dx) shifted, the faint parts of
    a torn band flaring up. Only columns x0..x1 tear (a screen tears inside its case)."""
    h, w = img.shape[:2]
    x1 = w if x1 is None else x1
    out = img.copy()
    for a, b, dx in bands:
        y0 = int(round(a * h))
        y1 = max(int(round(b * h)), y0 + 1)
        src = img[y0:y1, x0:x1]
        band = np.zeros_like(src)
        if dx > 0:
            band[:, dx:] = src[:, :x1 - x0 - dx]
        else:
            band[:, :x1 - x0 + dx] = src[:, -dx:]
        band[..., 3] = np.where(band[..., 3] == 70, 120, band[..., 3])
        out[y0:y1, x0:x1] = band
    return out


def koi_shape(x, y, wave, m=8.5):
    """The koi's outline in its own 38 x 17 frame: body, and the fins and the tail; and the line down its middle."""
    mid = m + .9 * wave * np.sin((x - 12) / 7.)
    half = 4.6 * np.clip((x - 9) / 9, 0, 1) ** .6 * np.sqrt(np.clip(1 - np.clip((x - 31) / 5.6, 0, 1) ** 2, 0, 1))
    body = (np.abs(y - mid) <= half) & (x > 9)
    back = 12 - x
    axis = m - wave * back * .34
    spread = 1.2 + back * .5
    tail = (x < 12.5) & (x > .5) & (np.abs(y - axis) <= spread) & ~((x < 5) & (np.abs(y - axis) < (5 - x) * .9))
    dorsal = (x > 15) & (x < 27) & (y < mid - half + .5) & (y > mid - half - 2.6 + np.abs(x - 20) * .28)
    pect = (x > 23) & (x < 29.5) & (y > mid + half - .6) & (y < mid + half + 3.2 - np.abs(x - 25.5) * .75 - .5 * wave)
    vent = (x > 13) & (x < 17.5) & (y > mid + half - .6) & (y < mid + half + 2.2 - np.abs(x - 15) * .8)
    return body, tail | dorsal | pect | vent, mid, half


def betta(f, n=6, w=36, h=27):
    """A betta made of light, facing right (round 7, stage B: the first one was a ragged blob at 1:1). What says
    betta, each part with a clear outline and a little dark between it and the next: a slim violet body; behind it
    the tail opened wide as a fan, a third of a disc, its rays bright with darker gaps between them and pink toward
    its edge; a tall sail of a dorsal fin rising from the back, its tip trailing back over the fan; a long anal fin
    hanging under the belly, its tip trailing back under the fan; two thin ventral fins trailing down from the throat.
    Every fin has a bright pink rim. Over n frames a ripple runs round the fan's edge and the fins sway, and it comes
    round again."""
    from PIL import ImageDraw
    ph = 2 * np.pi * f / n
    k = 4
    cy = 13.2
    sw = .8 * np.sin(ph)                                   # the sway of the fins' tips

    def mask(*polys):
        m = Image.new("L", (w * k, h * k), 0)
        for poly in polys:
            ImageDraw.Draw(m).polygon([(px * k, py * k) for px, py in poly], fill=255)
        return np.asarray(m.resize((w, h), Image.BOX)) > 110

    def inner(m):
        o = np.zeros_like(m)
        o[1:-1, 1:-1] = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
        return o
    fx, fy = 18., cy                                      # the root of the tail
    fan_pts = [(fx + .5, fy - 2.2)]
    for a in np.linspace(-60, 60, 25):
        R = 11.2 + .8 * np.sin(np.radians(a) * 5 - ph)
        fan_pts.append((fx - R * np.cos(np.radians(a)), fy + R * np.sin(np.radians(a))))
    fan_pts.append((fx + .5, fy + 2.2))
    body_pts = [(16.5, cy - 1.6), (20, cy - 3.1), (26, cy - 3.3), (30.5, cy - 2.4), (33.6, cy - .4), (33.6, cy + .6),
                (30.5, cy + 2.3), (26, cy + 3.2), (20, cy + 2.8), (16.5, cy + 1.6)]
    dors_pts = [(27.5, cy - 2.6), (25.5, cy - 9.2), (22, cy - 11.2), (17.8 + sw, cy - 10.4), (16.2 + sw, cy - 8.6),
                (19, cy - 2.6)]
    anal_pts = [(25., cy + 2.6), (23., cy + 8.4), (20.5, cy + 10.6), (17. - sw, cy + 10.), (15.8 - sw, cy + 8.4),
                (18.6, cy + 2.4)]
    fan, body, dors, anal = mask(fan_pts), mask(body_pts), mask(dors_pts), mask(anal_pts)
    x, y = grid(w, h)
    img = blank(w, h)
    ang = np.degrees(np.arctan2(y - fy, fx - x))
    r = np.hypot(x - fx, y - fy)
    rays = (fan & (np.round(ang / 10).astype(int) % 2 == 0)) | ((dors | anal) & (np.floor(x + .5 * np.abs(y - cy)) % 3 == 0))
    fins = fan | dors | anal
    put(img, fins, VI[1], 120)                             # the gaps between the rays, darker
    put(img, fins & rays, VI[3], 120)
    put(img, fan & (r > 6.5), PK[1], 120)                  # toward its edge the fan turns pink
    put(img, fan & rays & (r > 6.5), PK[3], 120)
    put(img, (dors | anal) & rays & (np.abs(y - cy) > 7), PK[3], 120)
    put(img, fins & ~inner(fins) & ~body, PK[4], 175)      # the rims
    for i, o in enumerate((0., 1.8)):                      # the ventral fins
        vx = 30.2 - o - (y - cy - 2.5) * .4 + .8 * np.sin(ph + y * .45 + i)
        put(img, (np.abs(x - vx) < .55) & (y > cy + 2.5) & (y < cy + 11.5 - 2 * i), PK[4] if i == 0 else PK[3], 175)
    put(img, body, VI[3], 175)
    put(img, body & ~inner(body), VI[4], 175)
    put(img, body & (y > cy + 1.4), VI[2], 175)
    put(img, (np.abs(x - 26.5) < .6) & (np.abs(y - cy) < 1.8) & body, VI[2], 175)      # the gill's line
    put(img, (np.abs(x - 30.5) < .6) & (np.abs(y - cy + .6) < .6), INK, 255)          # the eye
    return scan(img)


def betta_v1(f, n=6, w=40, h=30):
    """(stage A's betta, kept for comparison)"""
    x, y = grid(w, h)
    img = blank(w, h)
    ph = 2 * np.pi * f / n
    cy = 9.
    b0, b1 = 21.5, 38.                                     # the body: where the tail begins, the snout
    t = np.clip((x - b0) / (b1 - b0), 0, 1)
    half = 3.4 * np.sin(np.pi * np.clip(t * .9 + .06, 0, 1)) ** .6
    mid = cy + .4 * np.sin(ph - x * .3)
    body = (np.abs(y - mid) <= half) & (x > b0) & (x < b1)
    d = b0 + 1 - x                                         # how far behind the body
    sway = 1.4 * np.sin(ph - d * .33) * np.clip(d / 12, 0, 1)
    axis = cy + .8 + d * .42 + sway                        # the veil droops as it trails
    spread = 2. + d * .5
    edge = 19 + 1.6 * np.sin((y - cy) * .7 - ph)
    tail = (d > 0) & (d < edge) & (np.abs(y - axis) <= spread)
    top = np.where(x > b0, mid - half, cy - 1.5)
    hd = np.clip((32 - x) * .5, 0, 7.5) + .9 * np.sin(ph - x * .55)
    dors = (x > 13) & (x < 32) & (y < top + .3) & (y > top - hd + (b0 - x).clip(0) * .55)
    bot = np.where(x > b0, mid + half, cy + 2.5)
    ha = np.clip((35 - x) * .62, 0, 13) + 1.2 * np.sin(ph - x * .5 + 1)
    anal = (x > 13) & (x < 35) & (y > bot - .3) & (y < bot + ha)
    pel = (np.abs(x - (32. - (y - mid - 2) * .55 + .7 * np.sin(ph + y * .5))) < .6) & (y > mid + 2) & (y < mid + 12)
    fins = tail | dors | anal
    far = (tail & (d > 7)) | (dors & (y < top - 3.5)) | (anal & (y > bot + 5))
    put(img, fins, VI[2], 120)
    put(img, far, PK[2], 120)
    rays = tail & (np.round((y - axis) / (spread / 4 + .01)).astype(int) % 2 == 0) & (d > 2)
    put(img, rays & ~far, VI[3], 120)
    put(img, rays & far, PK[3], 120)
    put(img, (tail & (d > edge - 1.8)) | (dors & (y < top - hd + 1.3 + (b0 - x).clip(0) * .55)) | (anal & (y > bot + ha - 1.3)),
        PK[4], 175)
    put(img, pel, PK[3], 175)
    put(img, body, VI[3], 175)
    put(img, body & (y > mid + half - 1.2), VI[2], 175)
    put(img, body & (x > 35), VI[4], 175)
    put(img, (np.abs(x - 35.5) < .6) & (np.abs(y - mid + .8) < .6), PK[4])
    return scan(img)


def tetras(f, n=6, w=48, h=19):
    """A school of nine neon tetras made of light, swimming to the right: each a cyan stripe from head to tail, pink
    under its back half, a forked tail. Over n frames each drifts round its place in the school, each out of step
    with the others, and comes back. (No scan lines: a fish is three rows high.)"""
    img = blank(w, h)
    fish = pix(("t.bbb..", ".ccccch", "t.ppp.."),
               {"t": (*CY[3], 175), "b": (*VI[3], 175), "c": (*CY[4], 255), "h": (*CY[4], 255), "p": (*PK[3], 255)})
    school = ((2, 4), (11, 2), (20, 5), (29, 2), (37, 6), (6, 10), (16, 11), (26, 9), (33, 13))
    ph = 2 * np.pi * f / n
    for i, (bx, by) in enumerate(school):
        dx = int(round(1.6 * np.sin(ph + i * 1.9)))
        dy = int(round(1.1 * np.sin(ph + i * 2.7 + 1.)))
        stamp(img, fish, bx + 2 + dx, by + 1 + dy)
    return img


def ray(f, n=6, w=56, h=44):
    """A manta ray made of light, seen from above, swimming to the right: wings far wider than it is long, their
    leading edges bowed forward and their trailing edges cut deep, two horns at its broad mouth, a long thin tail.
    Over n frames its wings beat once: the tips rise toward us (the span narrows) and sweep back, and the tail
    swings."""
    from PIL import ImageDraw
    ph = 2 * np.pi * f / n
    cy = h / 2
    S = 20.5 - 3.2 * (1 - np.cos(ph)) / 2                  # half the span
    tx = 33 - 2.6 * np.sin(ph)                             # how far forward the tips are

    def bez(a, c, b, k=10):
        return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1])
                for t in np.linspace(0, 1, k)]
    lead = bez((48.5, cy - 3.2), (44, cy - S * .85), (tx, cy - S))
    trail = bez((tx, cy - S), (tx - 1, cy - 6), (20, cy - 3))
    top = [(49, cy - .5)] + lead + trail[1:] + [(21, cy - 1.4)]
    pts = top + [(px, 2 * cy - py) for px, py in reversed(top)]
    k = 4
    m = Image.new("L", (w * k, h * k), 0)
    ImageDraw.Draw(m).polygon([(px * k, py * k) for px, py in pts], fill=255)
    mask = np.asarray(m.resize((w, h), Image.BOX)) > 110
    inner = np.zeros_like(mask)
    inner[1:-1, 1:-1] = mask[1:-1, 1:-1] & mask[:-2, 1:-1] & mask[2:, 1:-1] & mask[1:-1, :-2] & mask[1:-1, 2:]
    x, y = grid(w, h)
    img = blank(w, h)
    tl = (x < 22) & (x > 1) & (np.abs(y - (cy + 1.4 * np.sin(ph - (22 - x) * .3) * (22 - x) / 21)) < .55)
    put(img, mask, JD[2], 120)
    put(img, ell(x, y, 37, cy, 9, 3.4) & mask, JD[3], 120)
    put(img, mask & ~inner, CY[3], 175)
    put(img, tl, JD[3], 175)
    for sgn in (-1, 1):
        put(img, (x > 48) & (x < 52.6) & (np.abs(y - (cy + sgn * (2.6 + (x - 48) * .3))) < .6), CY[3], 175)
        for sx, sy in ((33, 7), (30, 11), (36, 11.5), (32, 15), (40, 7.5)):
            put(img, mask & (np.abs(x - sx) < .6) & (np.abs(y - cy - sgn * sy) < .6), CY[4], 175)
        put(img, (np.abs(x - 45.5) < .6) & (np.abs(y - cy - sgn * 3.4) < .6), PK[4])
    return scan(img)


def jelly(f, n=6, w=18, h=30):
    """A jellyfish made of light: a bell that pulses (wide and flat, then narrow and tall) with a bright crown and a
    frilled rim, three frilly arms and four long thin tentacles trailing under it, waving."""
    x, y = grid(w, h)
    img = blank(w, h)
    ph = 2 * np.pi * f / n
    c = np.cos(ph)
    cx = 9.
    rx, ry = 6.9 + 1.1 * c, 7.6 - 1.2 * c
    cb = 1 + ry                                            # the bell's rim
    bell = (((x - cx) / rx) ** 2 + ((y - cb) / ry) ** 2 <= 1) & (y <= cb + .5)
    shell = bell & ~((((x - cx) / (rx - 1.2)) ** 2 + ((y - cb - .3) / (ry - 1.2)) ** 2) <= 1)
    rim = (y > cb - .5) & (y < cb + 1.6) & (np.abs(x - cx) < rx - .3) & (np.cos((x - cx) * 1.9) > -.2)
    arms = np.zeros_like(bell)
    for k, ox in enumerate((-1.6, 0, 1.6)):
        cxa = cx + ox + 1.1 * np.sin(ph - (y - cb) * .5 + k * 1.3)
        arms |= (np.abs(x - cxa) < .6 + .5 * (np.round(y) % 2)) & (y > cb + 1) & (y < cb + 7 + 2 * (k == 1))
    tent = np.zeros_like(bell)
    for ox in (-rx + 1, -rx * .45, rx * .45, rx - 1):
        tent |= (np.abs(x - (cx + ox + 1.3 * np.sin(ph - (y - cb) * .38 + ox))) < .55) & (y > cb + 1) & (y < h - 1 - abs(ox) * .5)
    put(img, tent, PK[2], 175)
    put(img, arms, PK[3], 175)
    put(img, bell, PK[2], 120)
    put(img, bell & (y > cb - 2.5) & ~shell, PK[3], 120)
    put(img, shell, PK[3], 175)
    put(img, rim, PK[3], 175)
    put(img, bell & (y < cb - ry + 2.2), PK[4], 175)
    return scan(img)


def projector(f=0):
    """A hologram projector on a wall bracket, 11 x 8, its lens to the right: a plate on the wall, an arm, a grey
    case with a pink pilot light, the lens; f = 1: the lens a step dimmer (it flickers with what it projects)."""
    img = blank(11, 8)
    box(img, 0, 1, 2, 7, MT[2])
    box(img, 0, 1, 2, 2, MT[4])
    box(img, 2, 3, 4, 5, MT[1])
    box(img, 4, 1, 10, 7, MT[2])
    box(img, 4, 1, 10, 2, MT[4])
    box(img, 4, 6, 10, 7, MT[0])
    box(img, 6, 3, 7, 4, PK[3])
    box(img, 10, 2, 11, 6, MT[3])
    box(img, 10, 3, 11, 5, CY[3] if f else CY[4])
    return img


# ------------------------------------------------------------------ the billboard's other pictures
FONT3 = {"N": ("#..#", "##.#", "#.##", "#..#", "#..#"), "E": ("###", "#..", "##.", "#..", "###"),
         "W": ("#...#", "#...#", "#.#.#", "#.#.#", ".#.#."), "C": (".##", "#..", "#..", "#..", ".##"),
         "O": (".#.", "#.#", "#.#", "#.#", ".#."), "I": ("###", ".#.", ".#.", ".#.", "###"),
         "V": ("#.#", "#.#", "#.#", "#.#", ".#."), "S": (".##", "#..", ".#.", "..#", "##."),
         "P": ("##.", "#.#", "##.", "#..", "#.."), "1": (".#", "##", ".#", ".#", ".#"), "U": ("#.#", "#.#", "#.#", "#.#", "###")}


def text3(img, s, x, y, col):
    for ch in s:
        g = FONT3[ch]
        stamp(img, pix(g, {"#": col}), x, y)
        x += len(g[0]) + 1


def bb_case(w=88, h=50):
    """The billboard's case and its screen, empty: violet above, magenta below, a tube of pink light round it."""
    img = blank(w, h)
    box(img, 0, 0, w, h, MT[1])
    box(img, 0, 0, w, 1, MT[3])
    for yy in range(2, h - 2):
        t = (yy - 2) / (h - 4)
        box(img, 2, yy, w - 2, yy + 1, VI[0] if t < .38 else (56, 20, 62) if t < .68 else PK[0])
    for x0, y0, x1, y1 in ((5, 4, w - 5, 5), (5, h - 5, w - 5, h - 4), (4, 5, 5, h - 5), (w - 5, 5, w - 4, h - 5)):
        box(img, x0, y0, x1, y1, PK[2])
    return img


def billboard_tea():
    """The billboard's second picture: a cup of bubble tea (a dome lid, a pink straw, milk tea with a head of foam,
    black pearls at the bottom), 茶 in jade and NEW under it."""
    img = bb_case()
    x, y = grid(88, 50)
    cx = 28
    for i in range(10):                                    # the straw, slanting out of the lid
        box(img, cx + 2 + i // 2, 13 - i, cx + 4 + i // 2, 14 - i, PK[3] if i % 3 else PK[4])
    hw = 10.5 - (y - 15) * .09                             # the cup narrows to its foot
    cup = (y >= 15) & (y < 42) & (np.abs(x - cx - .5) < hw)
    put(img, cup, LN[3])
    put(img, cup & (y < 19), LN[4])
    put(img, cup & (np.abs(x - cx - .5) > hw - 1), CY[4])
    put(img, cup & (np.abs(x - cx - 6.5) < .6) & (y > 20) & (y < 33), LN[4])
    for px_, py_ in ((cx - 6, 37), (cx - 2, 38), (cx + 2, 37), (cx + 6, 38), (cx - 4, 34), (cx + 1, 34), (cx + 5, 35)):
        box(img, px_, py_, px_ + 2, py_ + 2, INK)
        box(img, px_, py_, px_ + 1, py_ + 1, LN[2])
    lid = ell(x, y, cx + .5, 14.5, 11, 5) & (y < 15)
    put(img, lid, CY[3])
    put(img, lid & ~ell(x, y, cx + .5, 14.8, 10, 4.2), CY[4])
    box(img, cx - 11, 14, cx + 12, 15, CY[4])
    box(img, cx - 9, 23, cx + 10, 27, PK[3])               # the label: a pink band with a heart
    box(img, cx - 1, 24, cx + 1, 25, PK[4])
    box(img, cx + 1, 24, cx + 3, 25, PK[4])
    box(img, cx, 25, cx + 2, 26, PK[4])
    stamp(img, pix(G_CHA, {"#": JD[3]}), 59, 6)
    text3(img, "NEW", 63, 34, PK[4])
    return img


def billboard_fish():
    """The third picture: an advertisement for hologram fish: a koi drawn in lines of cyan light with pink patches,
    and 投影魚 down the right."""
    img = bb_case()
    x, y = grid(88, 50)
    X, Y = (x - 5) / 1.25, (y - 12) / 1.25
    body, fins, mid, half = koi_shape(X, Y, .5)
    shape = body | fins
    er = np.zeros_like(shape)
    er[1:-1, 1:-1] = shape[1:-1, 1:-1] & shape[:-2, 1:-1] & shape[2:, 1:-1] & shape[1:-1, :-2] & shape[1:-1, 2:]
    put(img, fins & ~er, PK[3])
    put(img, body & ~er, CY[4])
    put(img, body & er & (Y < mid - 1.6) & (np.sin(X * .8 + .6) > .5) & (X < 28), PK[2])
    put(img, (np.abs(X - 32.5) < .5) & (np.abs(Y - mid + 1.4) < .5), CY[4])
    for bx, by in ((54, 10), (57, 6), (55, 2)):            # bubbles
        put(img, ell(x, y, bx, by + 3, 1.6, 1.6) & ~ell(x, y, bx, by + 3, .7, .7), CY[3])
    for i, g in enumerate((G_TOU, G_YING, G_YU)):
        stamp(img, pix(g, {"#": PK[4]}), 67, 6 + 13 * i)
    return img


def bb_noise(src, seed):
    """Between two pictures the screen tears: the picture in bands pushed sideways, and lines of static over it."""
    img = tear(src, ((.08, .28, 7), (.4, .52, -9), (.62, .82, 5)), 2, 86)
    rnd = random.Random(seed)
    for yy in range(3, 47):
        if rnd.random() < .5:
            x0 = rnd.randrange(3, 70)
            box(img, x0, yy, min(x0 + rnd.randrange(4, 24), 85), yy + 1, rnd.choice((CY[3], PK[3], VI[3], CY[1], PK[4])))
    return img


# ------------------------------------------------------------------ the arcade's three games
def mon_blocks(f, w=16, h=11):
    """Falling blocks: a well of 5 x 5 cells (2 px each); a piece of two cells falls into the gap in the bottom row,
    the row flashes and is gone, and the rest drops."""
    img = blank(w, h)
    box(img, 0, 0, w, h, CY[0])
    box(img, 2, 0, 3, h, CY[1])
    box(img, 13, 0, 14, h, CY[1])
    box(img, 14, 1, 16, 2, CY[2])
    box(img, 14, 3, 15, 4, CY[2])

    def cell(c, r, col):
        if 0 <= r < 5:
            box(img, 3 + 2 * c, 1 + 2 * r, 5 + 2 * c, 3 + 2 * r, col)
            box(img, 3 + 2 * c, 1 + 2 * r, 4 + 2 * c, 2 + 2 * r, CY[4] if col is CY[3] else col)
    if f < 5:
        for c in (0, 1, 2, 4):
            cell(c, 4, CY[4] if f == 4 else CY[3])
        for c in (0, 1):
            cell(c, 3, CY[3])
        r = min(f, 3)
        cell(3, r, CY[4])
        cell(3, r - 1, CY[4])
    else:
        for c in (0, 1, 3):
            cell(c, 4, CY[3])
    return img


def mon_pong(f, n=6, w=16, h=11):
    """Pong: two paddles, a dashed net, the ball crossing from the left paddle to the right over n frames (the
    scene plays them back and forth); each paddle follows the ball."""
    img = blank(w, h)
    box(img, 0, 0, w, h, CY[0])
    for yy in range(0, h, 2):
        box(img, 7, yy, 8, yy + 1, CY[1])
    bx = 2 + round(f * 11 / (n - 1))
    by = round(5 + 3.4 * np.sin(np.pi * f / (n - 1) * 1.5 + .4))
    by = int(np.clip(by, 1, h - 2))
    box(img, bx, by, bx + 1, by + 1, CY[4])
    ly = int(np.clip(round(by - 1 + (n - 1 - f) * .2), 0, h - 3)) if f < 3 else 3
    ry = int(np.clip(by - 1, 0, h - 3)) if f > 2 else 5
    box(img, 1, ly, 2, ly + 3, CY[3])
    box(img, 14, ry, 15, ry + 3, CY[3])
    box(img, 3, 0, 4, 1, CY[2])
    box(img, 11, 0, 13, 1, CY[2])
    return img


def mon_coin(f, w=16, h=11):
    """INSERT COIN, the waiting screen: COIN blinking over a coin."""
    img = blank(w, h)
    box(img, 0, 0, w, h, CY[0])
    text3(img, "COIN", 0, 1, CY[4] if f == 0 else CY[1])
    x, y = grid(w, h)
    put(img, ell(x, y, 8, 8.5, 2.2, 2.2), CY[3])
    put(img, (np.abs(x - 8) < .6) & (np.abs(y - 8.5) < 1.3), CY[1])
    return img


# ------------------------------------------------------------------ signs upstairs
def vsign(glyphs, rp):
    """A sign of characters one over the other, in tubes of one colour on a dark plate."""
    w = max(len(g[0]) for g in glyphs) + 6
    h = sum(len(g) for g in glyphs) + 2 * len(glyphs) + 4
    img = plate(w, h, rp[1])
    yy = 3
    for g in glyphs:
        stamp(img, pix(g, {"#": rp[3]}), (w - len(g[0])) // 2, yy)
        yy += len(g) + 2
    return img


def hsign(glyphs, rp):
    """... and side by side."""
    w = sum(len(g[0]) for g in glyphs) + 2 * len(glyphs) + 4
    h = max(len(g) for g in glyphs) + 6
    img = plate(w, h, rp[1])
    xx = 3
    for g in glyphs:
        stamp(img, pix(g, {"#": rp[3]}), xx, (h - len(g)) // 2)
        xx += len(g[0]) + 2
    return img


def pawn(f):
    """當, a pawnshop: the character in pink inside a ring of violet neon, 28 x 30, hung from a bracket. Its tubes
    light one after another: f = 0 all dark, 1 the ring, 2 the ring and the character."""
    w, h = 28, 30
    x, y = grid(w, h)
    img = blank(w, h)
    r = np.hypot(x - 14, y - 16)
    put(img, r <= 13.7, PLATE)
    put(img, (r <= 13.7) & (r > 12.3), VI[3] if f else VI[1])
    put(img, (r <= 12.3) & (r > 11.5), VI[1] if f else PLATE)
    stamp(img, pix(G_DANG, {"#": PK[3] if f == 2 else PK[1]}), 7, 8)
    box(img, 13, 0, 15, 3, MT[3])
    return img


# ------------------------------------------------------------------ soft pieces
def cone(w=24, h=13):
    """A projector's beam: from a point at its left middle it widens to the right and fades out."""
    x, y = grid(w, h)
    r = x / w
    off = np.abs(y - h / 2) / (h / 2)
    lim = .18 + .82 * r
    img = blank(w, h)
    img[..., :3] = (170, 250, 245)
    img[..., 3] = 255 * np.clip(1 - r, 0, 1) ** .9 * np.clip(1 - (off / lim) ** 2, 0, 1)
    return soften(img)


def vfade(w=5, h=14):
    """The lane's dark, deepening upward: laid over the upper storeys, so that they go darker with height. (Its border
    rows and columns are doubled and the scene looks only at the inside, as with the shade.)"""
    img = blank(w, h)
    img[..., :3] = LANE
    a = np.clip((h - 2.5 - np.arange(h)) / (h - 3), 0, 1) ** 1.1 * .62
    a[0], a[-1] = a[1], a[-2]
    img[..., 3] = 255 * a[:, None]
    return soften(img, levels=14, step=1)


# ------------------------------------------------------------------ sheets
def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


KEEP = [BONE, BONE_D, EYE, BLUSH, CAP, CAP_CORE, STEM, *MOSS,
        *(tuple(int(v) for v in c) for c in (LN[3], LN[4], CY[3], CY[4], JD[3], JD[4], PK[1], PK[3], PK[4], VI[1], VI[3], PLATE,
                                             CY[2], JD[2], PK[2], VI[2], VI[4]))]


def reduce_palette(a, k=64, iters=24):
    """Snap the sheet to k colours. Alpha is kept as a fourth channel. The colours in KEEP stay as they are, whatever
    their transparency: the creatures' and the lights' tones are few pixels each, and averaging by count would merge
    them into their neighbours."""
    flat = np.clip(a, 0, 255).astype(np.uint8).reshape(-1, 4)
    levels = np.array([0, 70, 120, 175, 255])
    flat[:, 3] = levels[np.abs(flat[:, 3:4].astype(int) - levels[None, :]).argmin(1)]
    flat[flat[:, 3] == 0] = 0
    vis = flat[flat[:, 3] > 0]
    cols, inv, cnt = np.unique(vis, axis=0, return_inverse=True, return_counts=True)
    if len(cols) <= k:
        return flat.reshape(a.shape).astype(np.float32)
    kept = {tuple(c) for c in KEEP}
    free = np.array([tuple(int(v) for v in c[:3]) not in kept for c in cols])
    pts = cols[free].astype(np.float32)
    wts = cnt[free]
    kk = k - int((~free).sum())
    rng = np.random.default_rng(1)
    cen = pts[np.argsort(-wts)[:kk]].copy()
    for _ in range(iters):
        d = ((pts[:, None, :] - cen[None, :, :]) ** 2).sum(-1)
        lab = d.argmin(1)
        for j in range(kk):
            sel = lab == j
            if sel.any():
                cen[j] = np.average(pts[sel], axis=0, weights=wts[sel])
            else:
                cen[j] = pts[rng.integers(len(pts))]
    d = ((pts[:, None, :] - cen[None, :, :]) ** 2).sum(-1)
    new = cols.copy()
    new[free] = np.round(cen[d.argmin(1)]).astype(np.uint8)
    out = flat.copy()
    out[flat[:, 3] > 0] = new[inv.reshape(-1)]
    return out.reshape(a.shape).astype(np.float32)


PITCH = 64        # animated sprites: frames sit this far apart, starting at x = 0 (a wider one's: pitch())
COLW = 346        # width of the part of the sheet that holds the still sprites (tools/pack.py tries others)
# holograms: under the row of a sprite's frames lie two more, the same frames torn sideways (tear()) and the same
# frames dimmer (dim()); the scene's frame animation shows them for a moment now and then: a glitch, a flicker.
# (Done in the frames, not by an opacity or a transform animated beside them: those cost the graphics card a layer
# in every frame)
TORN = {"Ko", "Bt", "Tt", "Ry", "Jf"}
TALL = {"Wa", "Wb", "Wc", "Wd", "Ka", "Kb", "Kc", "Kd", "Ua", "Ub", "Uc", "Ud", "Xa", "Xb", "Xc", "Xd"}     # round 8: laid out side by side under the animated rows
TALL_REGION = None       # (y0, y1, x0, x1) of the sheet where they lie: build_theme reduces their colours on their own
LIGHT_REGION = None      # (round 8, stage B) ... and the part of it from the first X (the lane's light), reduced apart


def dim(img):
    """The same frame a step fainter: a hologram's flicker."""
    out = img.copy()
    a = out[..., 3]
    out[..., 3] = np.select([a == 255, a == 175, a == 120, a == 70], [175, 120, 70, 0], a)
    out[out[..., 3] == 0] = 0
    return out


def pitch(w):
    """How far apart a sprite's frames sit on the sheet."""
    return PITCH if w < PITCH else w + 1


# the storeys, each a variant of one plaster or one tiled storey: windows (see window()), extras (see extras()) and
# damp under the sills. Sa and Ta are the storeys of rounds 1 to 6
LEFT = {
    "Sa": ("blind", "", (), ()),
    "Sb": ("", "drape", (("patch", 18, 64, 22, 8), ("crack", 100, 4, 14), ("conduit", 146, 0, 66)), ((7, 16),)),
    "Sc": ("blind", "", (("patch", 44, 4, 12, 12), ("crack", 52, 61, 10), ("jbox", 140, 12)), ()),
    "Sd": ("bars", "blind", (("ac", 106, 34),), ((19, 14), (17, 8))),
    "Se": ("drape", "", (("jbox", 46, 4, 6, 7), ("conduit", 48, 11, 18), ("patch", 98, 6, 18, 14)), ()),
    "Sf": ("", "board", (("ac", 106, 34), ("crack", 30, 62, 9)), ((6, 16),)),
    "Si": ("blind", "bars", (("bracket", 106, 53), ("crack", 90, 2, 16)), ()),
    "Sj": ("drape", "half", (("conduit", 50, 0, 62), ("patch", 100, 40, 20, 10)), ((15, 12),)),
}
RIGHT = {
    "Ta": ("bars", "vent", (), ()),
    "Tb": ("half", "vent", (("holes", 100, 8, 5),), ((8, 15),)),
    "Tc": ("bars", "vent", (("holes", 124, 62, 4), ("conduit", 110, 0, 44), ("jbox", 107, 44)), ()),
    "Td": ("drape", "vent", (("odd", 112, 6, 5),), ((9, 12),)),
    "Te": ("bars", "blind", (("holes", 100, 62, 4),), ()),
    "Tf": ("blind", "bars", (("ac", 112, 30), ("odd", 100, 4, 4)), ()),
    "Th": ("vent", "drape", (("bracket", 112, 50), ("holes", 4, 62, 3)), ((20, 14),)),
    "Tj": ("bars", "blind", (("conduit", 106, 0, 80), ("odd", 118, 60, 6)), ()),
    "Tk": ("board", "bars", (("ac", 112, 30),), ()),
}


def sprites():
    """The sprites in the order they are laid out on the sheet. The order decides how well the sheet compresses:
    tools/pack.py searched this one."""
    import robots as R
    noodles, tea = R.board_ramen(), R.board_tea()      # (round 8: their words in Japanese and English)
    anim = [
        ("Ch", [chevrons(f) for f in range(3)]),
        ("Ko", [koi(f) for f in range(6)]),
        ("Mt", [moth(f) for f in range(3)]),
        ("Fn", [rotor(f) for f in range(3)]),
        ("Ma", [mon_blocks(f) for f in range(6)]),
        ("Mb", [mon_pong(f) for f in range(6)]),
        ("Mc", [mon_coin(f) for f in range(2)]),
        ("Rp", [ripple(f) for f in range(3)]),
        ("Sn", [snail(f) for f in range(3)]),
        ("Cr", [cross(f) for f in range(3)]),
        ("Bt", [betta(f) for f in range(6)]),
        # (round 8: the school of neon tetras round the light box went, at the user's word; tetras() is kept, unused)
        ("Ry", [ray(f) for f in range(6)]),
        ("Jf", [jelly(f) for f in range(6)]),
        ("Pw", [R.bath(f) for f in range(3)]),           # (round 8: ゆ, a bathhouse, in place of 當)
        ("Pj", [projector(f) for f in range(2)]),
        ("Bb", [noodles, bb_noise(noodles, 1), tea, bb_noise(tea, 2), R.board_fish()]),
        ("Sx", [splashes(f) for f in range(4)]),
        ("Fg", [frog(f) for f in range(3)]),
        ("Sk", [sparks(f) for f in range(4)]),
        ("Vt", [vent(f) for f in range(5)]),
        # round 8, stage B (robots.py): the pair watching television, its programme (each picture's two frames one
        # over the other: the scene steps across the pictures and up and down between the two), the buyer at the
        # vending machine, the one at the window, and the machines' running lights
        ("Pr", [R.pair(f) for f in range(7)]),
        ("Tv", [np.concatenate([R.tv(a), blank(R.TV_W, 1), R.tv(b)]) for a, b in ((0, 1), (2, 3), (4, 5), (6, 6))]),
        ("By", [R.buyer(f) for f in range(7)]),
        ("Wn", [R.window_bot(f) for f in range(8)]),
        ("Vr", [R.vend_runs(f) for f in range(4)]),
    ]
    stat = [
        ("Gl", R.ground_left()),          # (round 8: the arcade's new inside)
        ("Cg", cage()),
        ("Ny", R.sushi()),
        ("Nd", R.game()),
        ("Sg", sign()),
        ("Nj", bar_ring()),
        ("Ac", ac()),
        ("Gr", ground_right()),
        ("Mh", manhole()),
        ("Gk", gecko()),
        ("Vm", vending()),
        ("Kg", keg()),
        ("Aw", awning()),
        ("Lv", R.hotel()),
        ("Wk", R.net()),
        ("Yk", R.dental()),
        ("Xl", R.repair()),
        ("Rl", road(1)),
        ("Rr", road(-1)),
        ("Rm", road_mid()),
        ("Cn", can()),
        # (round 8: the mid-distance signs hang on the side walls now, side.signs(); mid_signs() is kept, unused)
    ]
    # round 8: the side walls of the lane, each in a near and a far piece (side.py), and the signs that hang on them,
    # near and far. They are tall: build() lays them out under the animated rows (TALL)
    import side
    (wa, _, _), (wb, _, _) = side.pieces(-1)
    (wc, _, _), (wd, _, _) = side.pieces(1)
    stat += [("Wa", wa), ("Wb", wb), ("Wc", wc), ("Wd", wd)]
    stat += [(k + "abcd"[i], side.signs(sd, g, part)[0]) for k, part in (("K", 0), ("U", 1))
             for i, (sd, g) in enumerate(((-1, 1), (-1, 2), (1, 1), (1, 2)))]
    # (round 8, stage B) the lane's light in wide columns: what side.LitWall adds to each wall, near and far. Laid out
    # after the walls and their signs (LIGHT_REGION), so that those keep their places and colours of stage A
    stat += [("X" + "abcd"[2 * (sd > 0) + part], side.light_overlay(sd, part)[0]) for sd in (-1, 1) for part in (0, 1)]
    stat += [(k, storey_a(*v)) for k, v in LEFT.items()] + [(k, storey_t(*v)) for k, v in RIGHT.items()]
    return anim, stat


def build():
    """Returns (crisp sheet, cells), (soft sheet, cells). cells: name -> (x, y, w, h, frames)."""
    anim, stat = sprites()
    cells, placed = {}, []
    y = 0
    for name, frames in anim:
        h, w = frames[0].shape[:2]
        cells[name] = (0, y, w, h, len(frames))
        for i, fr in enumerate(frames):
            placed.append((i * pitch(w), y, fr))
            if name in TORN:
                placed.append((i * pitch(w), y + h + 1, tear(fr)))
                placed.append((i * pitch(w), y + 2 * h + 2, dim(fr)))
        y += (h + 1) * (3 if name in TORN else 1)
    anim_h = y
    x0 = max(PITCH * 3, *(pitch(c[2]) * (c[4] - 1) + c[2] + 1 for c in cells.values()))
    global TALL_REGION
    tx, ty, tall_h = 1, anim_h + 1, 0
    for name, fr in stat:
        if name in TALL:
            h, w = fr.shape[:2]
            cells[name] = (tx, ty, w, h, 1)
            placed.append((tx, ty, fr))
            tx += w + 1
            tall_h = max(tall_h, h)
    TALL_REGION = (ty, ty + tall_h, 1, tx)
    global LIGHT_REGION
    LIGHT_REGION = (ty, ty + tall_h, min(c[0] for n, c in cells.items() if n[0] == "X" and n in TALL), tx)
    x, y, shelf = x0, 0, 0
    for name, fr in stat:
        if name in TALL:
            continue
        h, w = fr.shape[:2]
        if x + w > x0 + COLW:
            x, y, shelf = x0, y + shelf + 1, 0
        cells[name] = (x, y, w, h, 1)
        placed.append((x, y, fr))
        x += w + 1
        shelf = max(shelf, h)
    sheet = np.zeros((max(anim_h, y + shelf, ty + tall_h), x0 + COLW, 4), np.float32)
    for px_, py_, fr in placed:
        h, w = fr.shape[:2]
        sheet[py_:py_ + h, px_:px_ + w] = fr

    # the soft sheet: each piece two rows or columns away from its neighbours, so that a window never touches them
    pieces = [
        # (the far lane, "ft" until stage A, is painted by paint.py since stage B)
        ("vg", glow(12, col=(150, 96, 255), white=.45)),                # violet neon
        ("cg", glow(12, col=(14, 196, 199), white=.5)),                 # the cyan of the light boxes and screens
        ("jg", glow(12, col=(22, 184, 116), white=.5)),                 # jade
        ("pg", glow(12, col=(255, 70, 160), white=.4)),                 # pink neon
        ("sm", glow(12, col=(236, 220, 204), white=0., strength=.9, fall=1.8)),   # steam
        ("sh", shade()),
        ("cn", cone()),
        ("vf", vfade()),
    ]
    sc = {}
    x, y, shelf = 0, 0, 0
    for name, im in pieces:
        h, w = im.shape[:2]
        if x + w > 64:
            x, y, shelf = 0, y + shelf + 2, 0
        sc[name] = (x, y, w, h, 1)
        x += w + 2
        shelf = max(shelf, h)
    soft = np.zeros((y + shelf, 64, 4), np.float32)
    for name, im in pieces:
        px_, py_, w, h, _ = sc[name]
        soft[py_:py_ + h, px_:px_ + w] = im
    # the scene looks at the middle of the shade only (see shade())
    for k in ("sh", "vf"):
        px_, py_, w, h, _ = sc[k]
        sc[k] = (px_ + 1, py_ + 1, w - 2, h - 2, 1)
    return (sheet, cells), (soft, sc)


# 慢 (slow) for the road marking: Microsoft JhengHei Light at 96 px averaged down to 40 x 28 (wider than high: it lies on
# the road) and cut at 60 of 255
G_MAN = ('.....###.......####################.....', '.....###......#####################.....', '.....###......##.................##.....', '.....###......##.................##.....', '.....###......##..#############..##.....', '.....####.....##.................##.....', '..#..######...##.................##.....', '..##.###.###..##..#############..##.....', '..##.###..###.##.................##.....', '.###.###...#............................', '.##..###.....########################...', '.##..###....##########################..', '###..###....##......##......##.....###..', '##...###....##......##......##.....###..', '.#...###....##......##......##.....###..', '.....###....##########################..', '.....###....##########################..', '.....###................................', '.....###................................', '.....###....########################....', '.....###......####..............###.....', '.....###........###...........####......', '.....###.........#####......####........', '.....###...........#####.#####..........', '.....###..............######............', '.....###..........##############........', '.....###....#########.......###########.', '.....###...#####..................######')

# ================================================================== round 7, stage B
# ------------------------------------------------------------------ the road (B1)
# The road is land: asphalt with a surface, and water standing on it. Three sprites make it, each opaque, with the
# puddles as holes in it (the scene draws the foot of each building upside down under them, so a hole shows what
# stands over it): one tied to the left edge, one to the right, and a tile repeated between them. They begin at the
# road's top (ROAD, under the kerb) and are RH rows high. Puddles are given as in the earlier rounds, as bands of
# (height, left, right) from the far edge toward us, begun at (0, row); on the right x counts from the right edge.
RH = 144                 # rows: the road, from under the kerb to the frame's bottom
RS = 300                 # the width of each side's piece
RT = 150                 # the width of the tile between them, which is also the period of the asphalt's grain
PONDS_L = (
    ((0, 6), ((3, 22, 110), (5, 6, 150), (7, 2, 166), (6, 8, 142), (4, 20, 120), (3, 40, 88))),
    ((0, 62), ((2, 132, 160), (4, 124, 176), (3, 136, 170))),
    ((0, 100), ((2, 56, 100), (4, 36, 128), (5, 24, 140), (4, 30, 122), (2, 52, 96))),
    # (stage B) two small ones
    ((0, 47), ((1, 99, 113), (2, 95, 118), (1, 98, 114))),
    ((0, 84), ((1, 188, 198), (2, 185, 202), (1, 188, 199))),
)
PONDS_R = (
    ((0, 6), ((3, -128, -40), (5, -150, -14), (7, -162, -4), (6, -146, -10), (4, -120, -30), (3, -96, -52))),
    ((0, 98), ((2, -104, -54), (4, -126, -34), (5, -138, -22), (4, -120, -30), (2, -96, -58))),
    ((0, 45), ((1, -118, -104), (2, -122, -100), (1, -117, -103))),
)
GUTTER = (22, 150)       # the water in the gutter along the kerb, from the grate (at 6 .. 20 from the edge) inward
GRATE = (6, 20)
ASPH = np.array(((27, 22, 40), (32, 27, 46), (23, 19, 34), (39, 33, 52), (21, 17, 31), (15, 12, 23)), np.float32)
#                 the asphalt, a paler grain, a darker one, a stone, a mended patch, a crack
RIM, RIM_TOP, WET = np.array((58, 51, 80)), np.array((72, 64, 98)), np.array((22, 18, 33))
LINE, LINE_W = np.array((94, 80, 36)), np.array((70, 60, 30))          # the double yellow line, and where it is worn


def pond_rows(bands, seed):
    """A puddle's edges row by row: the bands' edges joined smoothly through their middles, with a little wobble,
    and drawn in at its first and last rows, so that it lies like water that has found its level. Returns
    [(row, left, right), ...] from its first row (0)."""
    centre, ls, rs, at = [], [], [], 0
    for h, l, r in bands:
        centre.append(at + (h - 1) / 2)
        ls.append(l)
        rs.append(r)
        at += h
    H = at
    out = []
    rnd = random.Random(seed)
    wob = [rnd.uniform(-1, 1) for _ in range(H + 2)]
    lobe = rnd.uniform(0, 6.3)
    for j in range(H):
        l, r = np.interp(j, centre, ls), np.interp(j, centre, rs)
        # ends: drawn in, more the nearer the first or the last row
        e = min(j + .5, H - j - .5) / max(H / 2, 1)
        k = (1 - min(e * 2.2, 1)) ** 2 * .22 * (r - l)
        # the edge wanders: a slow swell (water creeping along a dip) and a little roughness
        sw = min(3., .06 * (r - l)) * np.sin(j / max(H, 1) * 5.5 + lobe)
        w = 1.4 * (wob[j] + wob[j + 1]) / 2
        out.append((j, int(round(l + k + w + sw)), int(round(r - k + 1.2 * wob[j + 2] + .7 * sw))))
    # no end comes to a point: each row reaches as far as the farther of its neighbours (a puddle's end is round)
    if H > 2:
        out = [(j, min(out[i][1] for i in range(max(j - 1, 0), min(j + 2, H))) + (j in (0, H - 1)),
                max(out[i][2] for i in range(max(j - 1, 0), min(j + 2, H))) - (j in (0, H - 1))) for j, _, _ in out]
    return out


def pond_mask(w, h, ponds, x0=0):
    """The puddles' pixels in a piece w x h whose column 0 is at x0."""
    m = np.zeros((h, w), bool)
    for i, ((_, y0), bands) in enumerate(ponds):
        for j, l, r in pond_rows(bands, 40 + i + (x0 < 0) * 10):
            yy = y0 + j
            if 0 <= yy < h:
                m[yy, max(l - x0, 0):max(min(r - x0, w), 0)] = True
    return m


def erode(m):
    o = np.zeros_like(m)
    o[1:-1, 1:-1] = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
    return o


def dilate(m):
    o = m.copy()
    o[1:] |= m[:-1]
    o[:-1] |= m[1:]
    o[:, 1:] |= m[:, :-1]
    o[:, :-1] |= m[:, 1:]
    return o


def asphalt(w, x0):
    """The asphalt's grain over w columns from x0: a paler and a darker grain, some of it two pixels wide (we look
    along the road, so what lies on it is foreshortened), a stone here and there; a seam where two widths of asphalt
    meet, and the double yellow line (worn) along the kerb. The grain is a cell of 75 x 48 that repeats (a fifth of
    the bytes of one that does not; brightened four times the repeat still does not show); RT and RS are multiples
    of 75, so the pieces join without a seam."""
    X, Y = np.meshgrid(np.arange(x0, x0 + w) % 75, np.arange(RH) % 48)
    u = hash2(X, Y, 3.)
    v = hash2(np.floor(X / 2), Y, 7.)
    img = blank(w, RH)
    img[..., :3] = ASPH[0]
    img[..., 3] = 255
    for m, c in (((u < .045) | (v < .03), 1), ((u > .945) | (v > .975), 2), (hash2(X, Y, 11.) > .992, 3)):
        img[m, :3] = ASPH[c]
    for row in (2, 5):                                     # the double yellow line
        img[row, :, :3] = np.where((hash2(X[row], row, 5.) < .2)[:, None], LINE_W, LINE)
    seam = (np.arange(RH)[:, None] == 88) & (hash2(np.floor(X / 5), 1, 9.) > .25)
    img[seam, :3] = ASPH[2]
    return img


def crack_line(img, pts, seed, col=None):
    """A crack: a line of single pixels wandering through the given points, with a short branch or two."""
    col = ASPH[5] if col is None else col
    rnd = random.Random(seed)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n_ = max(abs(bx - ax), abs(by - ay), 1)
        for i in range(n_ + 1):
            x = int(round(ax + (bx - ax) * i / n_ + rnd.choice((0, 0, 0, 1, -1)) * .5))
            y = int(round(ay + (by - ay) * i / n_))
            if 0 <= y < img.shape[0] and 0 <= x < img.shape[1] and img[y, x, 3] == 255:
                img[y, x, :3] = col


def mended(img, x0, y0, w, h, seed):
    """A patch where the road was dug up and mended: darker and smoother asphalt in a ragged rectangle, its edge
    sealed with a paler line along the top and a dark one along the bottom."""
    rnd = random.Random(seed)
    m = np.zeros(img.shape[:2], bool)
    a, b = x0, x0 + w
    for yy in range(y0, y0 + h):                           # its sides cut a little crooked
        if rnd.random() < .25:
            a += rnd.choice((-1, 1))
        if rnd.random() < .25:
            b += rnd.choice((-1, 1))
        m[yy, a:b] = True
    img[m, :3] = ASPH[4]
    pts = np.argwhere(m)
    for yy, xx in pts[np.random.default_rng(seed).random(len(pts)) < .06]:
        img[yy, xx, :3] = ASPH[0]
    edge = dilate(m) & ~m                                  # the seal round it, worn
    keep = np.random.default_rng(seed + 1).random(edge.shape) < .7
    img[edge & keep, :3] = (34, 29, 47)


def road_marking(img, x0, y0, seed=8):
    """慢 (slow) in road paint, lying on the road: the character foreshortened (wider than it is high), the paint pale
    and worn through in places."""
    m = pix(G_MAN, {"#": (255, 255, 255)})[..., 3] > 0
    h, w = m.shape
    rnd = np.random.default_rng(seed)
    wear = rnd.random(m.shape)
    x, y = grid(w, h)
    worn = wear < .16 + .22 * (hash2(np.floor(x / 4), np.floor(y / 2), 4.) > .7)
    sub = img[y0:y0 + h, x0:x0 + w]
    sub[m & ~worn, :3] = (112, 106, 124)
    sub[m & worn & (wear > .08), :3] = (68, 62, 80)


def grate(img, x0, y0=0):
    """The drain at the kerb: an iron grate in the gutter, its slots dark, its frame a little lit."""
    w = GRATE[1] - GRATE[0]
    img[y0:y0 + 6, x0:x0 + w, :3] = (44, 40, 56)
    img[y0, x0:x0 + w, :3] = (66, 60, 80)
    for xx in range(x0 + 2, x0 + w - 1, 2):
        img[y0 + 1:y0 + 5, xx, :3] = (8, 6, 12)
    img[y0 + 5, x0:x0 + w, :3] = (14, 11, 20)


def water(img, m):
    """Puddles: holes in the asphalt, a pale rim, paler along the far edge (it catches the light), the asphalt round
    them dark with wet."""
    inner = erode(m)
    wet = dilate(m) & ~m
    img[wet, :3] = WET
    border = m & ~inner
    top = border & ~np.vstack([np.zeros((1, m.shape[1]), bool), m[:-1]])
    img[border, :3] = RIM
    img[top, :3] = RIM_TOP
    img[inner] = 0


def road(side):
    """One side's piece of the road (side 1 left, -1 right), RS x RH, with that side's puddles, the gutter's water and
    its grate, cracks, a mended patch; on the left the road marking."""
    x0 = 0 if side > 0 else -RS
    img = asphalt(RS, x0 % RT)
    ponds = PONDS_L if side > 0 else PONDS_R
    m = pond_mask(RS, RH, ponds, x0)
    # the gutter's water, a long shallow puddle along the kerb, and the grate it runs to
    g = np.zeros_like(m)
    ga, gb = GUTTER
    for row, inset in ((0, 6), (1, 0), (2, 0), (3, 10)):
        a, b = (ga + inset // 2, gb - inset) if side > 0 else (-gb + inset, -ga - inset // 2)
        g[row, a - x0:b - x0] = True
    if side > 0:
        mended(img, 200, 22, 62, 22, 5)
        crack_line(img, [(166, 22), (178, 26), (190, 25), (199, 30)], 1)
        crack_line(img, [(24, 112), (14, 118), (9, 126), (3, 129)], 2)
        crack_line(img, [(262, 40), (276, 47), (281, 58)], 3)
        import robots
        robots.road_text(img, robots.G_TOMARE, 27, 46)      # (round 8: 止まれ, in place of 慢)
    else:
        mended(img, -88 - x0, 54, 70, 26, 6)
        crack_line(img, [(-138 - x0, 108), (-150 - x0, 113), (-166 - x0, 112), (-180 - x0, 120)], 4)
        crack_line(img, [(-162 - x0, 22), (-172 - x0, 30), (-188 - x0, 33)], 5)
        crack_line(img, [(-30 - x0, 80), (-26 - x0, 88), (-28 - x0, 94)], 6)
    water(img, m | g)
    # the double yellow line goes on under the gutter's shallow water: seen through it, darker
    for row in (2,):
        img[row, g[row], :3] = (58, 50, 28)
        img[row, g[row], 3] = 255
    grate(img, (GRATE[0] if side > 0 else -GRATE[1]) - x0)
    return img


def road_mid():
    """The tile between the two sides: the asphalt's grain and the yellow line, nothing else (the message box and the
    reading column lie over it)."""
    return asphalt(RT, 0)


def splashes(f, n=4, w=340, per=15):
    """Rain striking the road, over n frames (round and round): in each frame `per` drops strike at scattered places
    (a dot and a tiny crown), and those of the frame before have become two droplets flying apart. Kept off the
    puddles (their rings are drawn by the scene) and off the gutter, on both sides: the scene draws the right side's
    copy mirrored."""
    rnd = random.Random(77)
    ml = pond_mask(w, RH, PONDS_L, 0)
    mr = pond_mask(w, RH, PONDS_R, -w)[:, ::-1]
    bad = dilate(dilate(ml | mr))
    bad[:6] = True
    sets = []
    for k in range(n):
        s = []
        while len(s) < per:
            x, y = rnd.randrange(3, w - 4), rnd.randrange(8, RH - 3)
            if not bad[y - 2:y + 2, x - 3:x + 4].any():
                s.append((x, y))
        sets.append(s)
    img = blank(w, RH)
    for x, y in sets[(f - 1) % n]:                         # last frame's: two droplets flying apart, fading
        for dx in (-3, 3):
            img[y - 2, x + dx, :3] = (150, 170, 210)
            img[y - 2, x + dx, 3] = 120
    for x, y in sets[f]:                                   # this frame's: the drop strikes and flattens, a little crown
        img[y, x - 1:x + 2, :3] = (190, 210, 245)
        img[y, x - 1:x + 2, 3] = 120
        img[y, x, 3] = 175
        for dx in (-2, 2):
            img[y - 1, x + dx, :3] = (170, 190, 230)
            img[y - 1, x + dx, 3] = 175
    return img


def can():
    """An empty drink can, crushed and lying on its side, 9 x 5: a pink label with a pale band, the round silver end
    toward us at its right, a dent."""
    return pix(("..######.",
                ".#ppwppps",
                "#pppwpppS",
                ".kpkwpkps",
                "..######."),
               {"#": (40, 30, 46), "p": PK[2], "k": PK[1], "w": (200, 196, 210), "s": (150, 146, 164), "S": (210, 206, 220)})


def flat_box():
    """A cardboard box flattened and left on the pavement, 28 x 9, lying flat and so foreshortened: four panels with
    the folds between them, the flaps along both long edges cut apart at the folds, a strip of tape along the middle,
    a little print on one panel, a wet corner."""
    return pix((".aaaaa.aaaaaa.aaaaaa.aaaaa..",
                ".bbbbbfbbbbbbfbbbbbbfbbbbb..",
                "bbbbbbfbbbbbbfbbbbbbfbbbbbb.",
                "bpppbbfbbbbbbfbbbbbbfbbbbbb.",
                "tttttttttttttttttttttttttttt",
                "bpbpbbfbbbbbbfbbbbbbfbbbbwww",
                "bbbbbbfbbbbbbfbbbbbbfbbbwwww",
                ".bbbbbfbbbbbbfbbbbbbfbbbwww.",
                "..ddddd.dddddd.dddddd.dddd.."),
               {"a": (120, 94, 70), "b": (90, 70, 54), "f": (64, 49, 40), "t": (132, 120, 102), "p": (46, 36, 34),
                "w": (62, 49, 45), "d": (58, 45, 38)})


# MingLiU's one-bit strikes (tools/glyphs.py 13 and 12) for the mid-distance signs
G13 = {
    '書': ('.....#......', '.#########..', '.....#...#..', '############', '.....#...#..', '.#########..', '.....#......', '############', '..#......#..', '..########..', '..#......#..', '..########..'),
    '冰': ('#......#....', '.#.....#....', '.#.....#....', '...###.#..#.', '.....#.#.#..', '.....#.##...', '..#..#.##...', '..#.#..#.#..', '.#..#..#..#.', '.#.#...#...#', '#......#....', '#....###....'),
    '室': ('......#.....', '.###########', '.#........#.', '#.########..', '.....#......', '....#....#..', '..#########.', '......#.....', '..########..', '......#.....', '......#.....', '############'),
    '眼': ('.....#....#.', '####.#######', '#..#.#....#.', '#..#.######.', '####.#....#.', '#..#.######.', '#..#.#.#...#', '####.#..#.#.', '#..#.#..##..', '#..#.#...#..', '####.#..#.#.', '.....###...#'),
    '鏡': ('..#.....#...', '..##.#######', '.#..#.#...#.', '#......#.#..', '.###.#######', '..#...#...#.', '#####.#####.', '..#.#.#...#.', '#.##..#####.', '.##....#.#..', '..###.#..#.#', '##..##...###'),
    '電': ('.#########..', '.....#......', '############', '#.#..#.#...#', '#..#.#..#..#', '.#########..', '.#...#...#..', '.#########..', '.#...#...#..', '.#########.#', '.....#.....#', '.....#######'),
    '器': ('.#..#..#..#.', '.#####.#####', '.#..#..#..#.', '.####..####.', '.....#..#...', '############', '...#...#....', '..#.....#...', '#####..#####', '.#..#..#..#.', '.####..####.', '.#..#..#..#.'),
    '花': ('..#......#..', '#####..#####', '..#......#..', '............', '...#..#.....', '...#..#..#..', '..#...#####.', '.##...#.....', '#.#...#.....', '..#...#....#', '..#...#....#', '..#...######'),
    '藥': ('..#......#..', '#####..#####', '..#..#...#..', '.#.######..#', '.##.#..####.', '..#.####.#.#', '#####..#####', '....####....', '############', '.....#......', '..##.#..##..', '##...#....##'),
}
G12 = {
    '書': ('.....#.....', '..#######..', '###########', '.....#..#..', '.########..', '.....#.....', '###########', '..#.....#..', '..#######..', '..#.....#..', '..#######..'),
    '錶': ('..#....#...', '.#.#.######', '#......#...', '.###..####.', '..#....#...', '####.######', '..#....#...', '#.##..#.#..', '.##..##.#.#', '..##..#..#.', '##....##..#'),
    '花': ('..#.....#..', '#####.#####', '..#.....#..', '...........', '...#..#....', '..#...#....', '.##...####.', '#.#...#....', '..#...#...#', '..#...#...#', '..#...#####'),
    '藥': ('...#...#...', '#####.#####', '..#..#...#.', '.#.####.#.#', '..#.#.#..#.', '.#.##.#.#.#', '.######.###', '.....#.....', '###########', '..##.#.##..', '##...#...##'),
}

# ------------------------------------------------------------------ the far lane (B2)
# The signs of the lane in the middle distance: crisp, about two thirds of the near signs' size and dimmer, stacked
# from high (near the mouth) to low (farther in), overlapping a little as signs do. Each: the side (-1 left, 1 right),
# where its left edge is from the middle of the column, its top, its characters, upright or across, its colours, and
# the size of the strike. They lie 278 to 392 pixels from the middle: only a wide window shows them, beside the near
# buildings; in a narrower one the buildings stand in front of them. Their haloes are painted into the far lane's
# picture (paint.py), from MID_HALOS.
MID_SIGNS = (
    (-1, -392, 112, "冰室", "up", PK, 13),       # an ice room (a cafe)
    (-1, -354, 166, "眼鏡", "across", CY, 13),   # spectacles
    (-1, -318, 203, "書", "up", VI, 13),         # books
    (-1, -294, 244, "錶", "up", LN, 12),         # watches: amber, small, far
    (1, 374, 100, "電器", "up", CY, 13),         # electrical goods
    (1, 338, 150, "藥", "up", JD, 13),           # a chemist's
    (1, 314, 196, "花", "up", PK, 12),           # flowers
)


def lane_sign(text, way, rp, size):
    """One mid-distance sign: a dark plate, a tube round its edge in the darker tone, the characters in the middle
    tone (the near signs have the brighter one)."""
    gl = [(G13 if size == 13 else G12)[ch] for ch in text]
    gw, gh = len(gl[0][0]), len(gl[0])
    n_ = len(gl)
    w, h = (gw + 4, gh * n_ + 2 * n_ + 2) if way == "up" else (gw * n_ + 2 * n_ + 2, gh + 4)
    img = blank(w, h)
    box(img, 0, 0, w, h, rp[0] * .55 + PLATE * .45)
    box(img, 1, 1, w - 1, h - 1, PLATE)
    for i, g in enumerate(gl):
        x, y = (2, 2 + i * (gh + 2)) if way == "up" else (2 + i * (gw + 2), 2)
        stamp(img, pix(g, {"#": rp[2]}), x, y)
    return img


def mid_signs(side):
    """All the mid-distance signs of one side as one sprite (so that they are one element), and its top left corner
    from the middle of the column."""
    items = [(x, y, lane_sign(t, wy, rp, sz)) for s, x, y, t, wy, rp, sz in MID_SIGNS if s == side]
    x0, y0 = min(x for x, _, _ in items), min(y for _, y, _ in items)
    x1 = max(x + im.shape[1] for x, _, im in items)
    y1 = max(y + im.shape[0] for _, y, im in items)
    img = blank(x1 - x0, y1 - y0)
    for x, y, im in items:
        stamp(img, im, x - x0, y - y0)
    return img, (x0, y0)


def _halos():
    out = []
    for s, x, y, t, wy, rp, sz in MID_SIGNS:
        im = lane_sign(t, wy, rp, sz)
        h, w = im.shape[:2]
        out.append((x + w / 2, y + h / 2, w * .9, h * .9, tuple(int(v) for v in rp[2])))
    return tuple(out)


MID_HALOS = _halos()



# ------------------------------------------------------------------ small stories (B3)
FROG_W, FROG_H = 22, 12          # one cell of the frog; its cells are stacked four high in each frame (see frog())
FROG_C = (.6, 1., .8)            # how far its throat swells in the three frames


def _frog_sit(f):
    """A frog sitting, seen from the side, facing left, in a 22 x 12 cell with its feet on the bottom row: a wide
    head with the eye standing up on it, a fat body, the hind leg folded beside it, a thin front leg; green with a
    paler back, a pale throat that swells and sinks (f), a gold eye with a black pupil."""
    w, h = FROG_W, FROG_H
    x, y = grid(w, h)
    img = blank(w, h)
    body = ell(x, y, 12.3, 7.4, 5.4, 3.3)
    head = ell(x, y, 7.4, 6.6, 3.9, 2.7)
    thigh = ell(x, y, 14.6, 8.9, 3.3, 2.3)
    eye = ell(x, y, 7.6, 4.3, 1.8, 1.7)
    throat = ell(x, y, 6.3, 8.7, 2.3 * FROG_C[f], 1.5 * FROG_C[f])
    leg = (np.abs(x - 7.5) < .6) & (y > 8) & (y < 11.6)
    feet = ((y > 10.4) & (x > 4.6) & (x < 8.4)) | ((y > 10.4) & (x > 11.6) & (x < 18.4))
    m = body | head | thigh | eye | leg | feet
    edge = m & ~erode(m)
    put(img, m, (56, 112, 64))
    put(img, (body | head) & (y < 6.2), (104, 164, 88))
    put(img, thigh, (64, 124, 70))
    put(img, ell(x, y, 14.6, 9.4, 2.4, 1.2), (44, 92, 54))
    put(img, edge, (24, 54, 36))
    put(img, throat & (y > 7.6), (200, 198, 140))
    put(img, (np.abs(y - 7.6) < .5) & (x > 3.6) & (x < 9), (24, 54, 36))      # the mouth's line
    put(img, eye, (232, 198, 76))
    put(img, (np.abs(x - 7.5) < .6) & (np.abs(y - 4.5) < .6), INK)
    put(img, (np.abs(x - 6.5) < .6) & (np.abs(y - 3.5) < .6), (255, 250, 220))
    put(img, (body | thigh) & ~edge & (y < 5.6) & (x > 10), (120, 190, 120))  # neon catching its back
    return img


def _frog_jump():
    """The frog in the air, leaping to the left: stretched long, the hind legs kicked out behind, the front legs
    reaching down."""
    w, h = FROG_W, FROG_H
    x, y = grid(w, h)
    img = blank(w, h)
    body = ell(x, y, 10.5, 5.6, 6.2, 2.5)
    head = ell(x, y, 5.6, 5.0, 3.4, 2.3)
    eye = ell(x, y, 5.8, 3.0, 1.6, 1.5)
    hind = (np.abs(y - (6.2 + (x - 15) * .45)) < .8) & (x > 15) & (x < 21.5)
    front = (np.abs(x - (4.8 - (y - 7) * .6)) < .6) & (y > 7) & (y < 10)
    m = body | head | eye | hind | front
    edge = m & ~erode(m)
    put(img, m, (56, 112, 64))
    put(img, (body | head) & (y < 4.6), (104, 164, 88))
    put(img, edge, (24, 54, 36))
    put(img, (body | head) & (y > 6.6), (200, 198, 140))
    put(img, eye, (232, 198, 76))
    put(img, (np.abs(x - 5.5) < .6) & (np.abs(y - 3.5) < .6), INK)
    return img


def _frog_head(ring=None):
    """Only the frog's head out of the water: the top of its head and its eye, a pale line where it meets the water;
    ring 0, 1, 2: the water it fell into strikes and spreads round it (as ripple())."""
    w, h = FROG_W, FROG_H
    x, y = grid(w, h)
    img = blank(w, h)
    head = ell(x, y, 10.6, 8.4, 3.6, 2.4) & (y < 8.6)
    eye = ell(x, y, 10.2, 6.4, 1.6, 1.5)
    m = head | eye
    put(img, m, (56, 112, 64))
    put(img, m & ~erode(m), (24, 54, 36))
    put(img, eye, (232, 198, 76))
    put(img, (np.abs(x - 9.5) < .6) & (np.abs(y - 6.5) < .6), INK)
    put(img, (np.abs(y - 8.5) < .5) & (np.abs(x - 10.6) < 4.6), (150, 200, 210), 175)
    if ring is not None:
        rx, ry = ((5.5, 1.6), (7.6, 2.3), (10.2, 3.1))[ring]
        r = np.hypot((x - 10.6) / rx, (y - 8.7) / ry)
        disc = r <= 1
        put(img, disc & ~erode(disc) & ~head & ~eye, CY[4], (255, 175, 120)[ring])
        if ring == 0:
            for dx, dy in ((-4, -2), (4, -2), (-2, -3), (3, -4)):
                put(img, (np.abs(x - 10.6 - dx) < .6) & (np.abs(y - 8.5 - dy) < .6), CY[4], 175)
    return img


def frog(f):
    """Frame f of the frog: four cells one under the other (sitting, leaping, the head in the water with a ring
    spreading, the head in calm water); the scene shows one cell at a time and steps the frames (the throat, the
    ring) across."""
    cells = (_frog_sit(f), _frog_jump(), _frog_head(f), _frog_head())
    img = blank(FROG_W, 4 * FROG_H + 3)
    for i, c_ in enumerate(cells):
        img[i * (FROG_H + 1):i * (FROG_H + 1) + FROG_H] = c_
    return img


def sparks(f):
    """Sparks falling from a cable's junction, 12 x 24: f = 0 none; 1 a burst at the top; 2 falling and spreading,
    each with a short trail; 3 low down, dying."""
    img = blank(12, 24)
    hot, warm = LN[4], LN[3]
    pts = {1: ((6, 1, 255), (5, 0, 175), (7, 0, 175), (4, 2, 175), (8, 2, 175), (6, 3, 120)),
           2: ((4, 7, 255), (8, 6, 255), (2, 10, 175), (10, 9, 175), (6, 8, 175)),
           3: ((3, 16, 175), (9, 14, 175), (1, 20, 120), (11, 19, 120), (6, 17, 120))}.get(f, ())
    for x, y, a in pts:
        box(img, x, y, x + 1, y + 1, hot if a == 255 else warm, a)
        if f == 2:
            box(img, x, y - 1, x + 1, y, warm, 120)
    return img


def vent(f):
    """A vent pipe's mouth on the tiled wall, 16 x 30: a round steel cap with its dark opening, on a bracket; f > 0:
    a puff of steam, which comes out (1), swells as it rises (2), goes on up thinning (3), and is a faint wisp (4)."""
    w, h = 16, 30
    x, y = grid(w, h)
    img = blank(w, h)
    puffs = {1: ((8, 22, 2.6, 2., 175),), 2: ((8, 17, 3.6, 3., 175), (7, 21, 2., 1.6, 120)),
             3: ((9, 11, 4.4, 3.6, 120), (7, 16, 2.6, 2.2, 120)), 4: ((10, 5, 4.6, 3.6, 70), (8, 10, 2.8, 2.4, 70))}.get(f, ())
    for cx, cy, rx, ry, a in puffs:
        m = ell(x, y, cx, cy, rx, ry)
        put(img, m, (200, 196, 222), a)
        put(img, m & ell(x, y, cx - .6, cy - .9, rx * .6, ry * .5), (226, 222, 242), a)
    box(img, 5, 24, 11, 30, MT[2])                         # the pipe out of the wall, and its cap
    box(img, 5, 24, 11, 25, MT[4])
    put(img, ell(x, y, 8, 25.5, 3.2, 1.6), MT[3])
    put(img, ell(x, y, 8, 25.5, 2., .9), INK)
    box(img, 4, 28, 12, 29, MT[0])
    return img



# ------------------------------------------------------------------ finer versions (B4): same places, sizes and colours
def vending():
    """A vending machine, 26 x 48 (stage B: finer). A steel case with a bevelled edge; at the top a lit panel with
    the maker's mark; a lit window with three shelves of cans, each can round (a bright edge, a dark one, a lid), a
    price strip under each shelf; down the right the coin slot, a small display and a button for each shelf; under
    the window the dark tray and the flap with its push plate; two streaks of reflection across the glass. Its light
    is cyan; the scene turns the second one pink."""
    w, h = 26, 48
    img = blank(w, h)
    box(img, 0, 0, w, h - 1, MT[1])
    box(img, 0, 0, w, 1, MT[4])
    box(img, 0, 1, 1, h - 1, MT[3])
    box(img, 1, 1, 2, h - 1, MT[2])
    box(img, w - 1, 1, w, h - 1, MT[0])
    box(img, 1, h - 1, 4, h, INK)
    box(img, w - 4, h - 1, w - 1, h, INK)
    box(img, 2, 2, w - 2, 10, CY[1])                       # the panel
    box(img, 3, 3, w - 3, 9, CY[3])
    box(img, 3, 3, w - 3, 4, CY[4])
    for xx, ya, yb in ((6, 5, 8), (9, 6, 8), (12, 5, 7), (15, 6, 8), (18, 5, 8)):
        box(img, xx, ya, xx + 2, yb, CY[4] if xx % 2 else CY[2])
    box(img, 2, 11, 20, 35, MT[0])                         # the window's frame
    box(img, 3, 12, 19, 34, CY[4])
    cans = (PK[3], LN[3], JD[3], PK[2], CY[2])
    for r in range(3):
        yy = 13 + 7 * r
        for c_ in range(5):
            col = cans[(c_ + 2 * r) % 5]
            x0 = 3 + 3 * c_
            box(img, x0, yy + 1, x0 + 2, yy + 5, col)
            box(img, x0 + 1, yy + 1, x0 + 2, yy + 5, np.array(col) * .7)          # its shaded side
            box(img, x0, yy, x0 + 2, yy + 1, (200, 206, 214))                     # its lid
        box(img, 3, yy + 5, 19, yy + 6, CY[1])                                     # the price strip
        for xx in range(4, 19, 3):
            box(img, xx, yy + 5, xx + 1, yy + 6, CY[4])
    for i in range(4):                                     # reflections across the glass
        box(img, 12 + i, 14 + 3 * i, 13 + i, 16 + 3 * i, (230, 255, 252), 175)
    box(img, 5, 28, 6, 33, (230, 255, 252), 120)
    box(img, 20, 11, 25, 35, MT[2])                        # the coin slot, the display, a button per shelf
    box(img, 20, 11, 21, 35, MT[3])
    box(img, 21, 12, 24, 15, INK)
    box(img, 22, 13, 23, 14, CY[4])
    box(img, 22, 17, 23, 20, MT[0])
    for yy, c_ in ((22, PK[3]), (26, CY[3]), (30, LN[3])):
        box(img, 21, yy, 24, yy + 2, MT[0])
        box(img, 22, yy, 23, yy + 1, c_)
    box(img, 2, 35, 20, 37, MT[0])                         # the tray
    box(img, 3, 38, 20, 45, MT[0])                         # the flap and its push plate
    box(img, 3, 38, 20, 39, MT[3])
    box(img, 4, 40, 19, 44, MT[1])
    box(img, 9, 41, 14, 42, MT[3])
    box(img, 2, 45, 24, 46, MT[3])                         # the kick plate's edge
    return img


def keg():
    """A metal keg, 18 x 23, seen a little from above (stage B: finer): the chime round its top, its flat lid with
    the bung (where the snail lives), the body bulging a little with a shine down its lit side, two hoops each with
    a bright edge and a shadow under it, dents, the foot ring."""
    w, h = 18, 23
    x, y = grid(w, h)
    img = blank(w, h)
    c_ = w / 2
    bulge = .5 * np.sin(np.pi * np.clip((y - 3) / (h - 3), 0, 1))
    body = (y >= 3) & (np.abs(x - c_) <= c_ - .6 + bulge) & ~((y > h - 1) & (np.abs(x - c_) > c_ - 1.6))
    u = (x - c_) / c_
    L = np.clip(.62 - .55 * np.abs(u - .25) + .12 * np.cos((x - c_) * 2.3) * .3, .05, .95)
    paint(img, body, L, KG)
    put(img, body & (np.abs(u - .3) < .09) & (np.floor(y) % 8 > 2), KG[3])     # the shine, broken by the hoops
    put(img, body & (np.abs(u + .62) < .08), KG[1])
    for hy in (7, 15):
        hoop = body & (y >= hy) & (y < hy + 2)
        paint(img, hoop, np.clip(L + .22, 0, .99), KG)
        put(img, body & (y >= hy + 2) & (y < hy + 3), KG[0])
    put(img, body & (y >= h - 2), KG[1])
    put(img, body & (y >= h - 1), KG[0])
    for dx, dy in ((5, 11), (12, 19)):                     # dents
        put(img, (np.abs(x - dx - .5) < .6) & (np.abs(y - dy - .5) < .6), KG[1])
    top = ell(x, y, c_, 2.6, c_, 2.6)
    put(img, top, KG[3])
    put(img, top & (y < 1.4), KG[4])
    put(img, ell(x, y, c_, 2.7, c_ - 1.6, 1.6), KG[1])
    put(img, ell(x, y, c_, 2.9, c_ - 2.6, 1.1), KG[2])
    put(img, ell(x, y, c_ + 2.5, 2.8, 1.2, .7), KG[0])                 # the bung
    return img


def manhole():
    """A manhole cover in the road, 28 x 9 (a circle seen from where we stand; stage B: finer): a dark gap round it,
    the frame's rim, the cover cast with a ring and a grid of studs inside it, two lifting holes, the far edge
    catching the light, wet sheen in streaks."""
    w, h = 28, 9
    x, y = grid(w, h)
    img = blank(w, h)
    cx, cy = w / 2, h / 2
    put(img, ell(x, y, cx, cy, cx, cy), INK)
    frame = ell(x, y, cx, cy, cx - .6, cy - .4)
    put(img, frame, MT[1])
    put(img, frame & (y < cy - 1.4), MT[3])
    cover = ell(x, y, cx, cy + .2, cx - 2.2, cy - 1.4)
    put(img, cover, MT[2])
    put(img, cover & ~ell(x, y, cx, cy + .2, cx - 3.2, cy - 2), MT[1])       # the cast ring
    inner = ell(x, y, cx, cy + .2, cx - 4.6, cy - 2.4)
    put(img, inner & ((np.floor(x) % 3 == 0) & (np.floor(y) % 2 == 1)), MT[3])  # studs
    for hx in (cx - 6, cx + 5):
        put(img, (np.abs(x - hx) < .6) & (np.abs(y - cy - .5) < .6), INK)
    put(img, cover & (y < 2.6) & (np.abs(x - cx) < 7), MT[4])                # the far edge, lit
    put(img, cover & (np.abs(y - x * .28 - 1) < .5) & (x > 15) & (x < 21), (96, 90, 120))  # wet sheen
    return img


def show(name, img, zoom=6, bg=(30, 19, 28)):
    import pathlib
    im = to_img(img)
    back = Image.new("RGBA", im.size, (*bg, 255))
    back.alpha_composite(im)
    out = pathlib.Path(__file__).parent / f"preview_{name}.png"
    back.resize((im.width * zoom, im.height * zoom), Image.BILINEAR if name == "soft" else Image.NEAREST).save(out)
    print(name, im.size, "->", out)


if __name__ == "__main__":
    import sys
    want = sys.argv[1:]
    (cs, cc), (ss, sc) = build()
    if not want:
        show("sheet", reduce_palette(cs), zoom=3)
        show("soft", ss, zoom=8)
        for k, v in {**cc, **sc}.items():
            print(" ", k, v)
    for name in want:
        if name in cc:
            x, y, w, h, nf = cc[name]
            show(name, cs[y:y + (3 * h + 2 if name in TORN else h), x:x + pitch(w) * (nf - 1) + w], zoom=8 if w * nf < 100 else 5)
        elif name in sc:
            x, y, w, h, nf = sc[name]
            show(name, ss[y:y + h, x:x + w], zoom=12)
