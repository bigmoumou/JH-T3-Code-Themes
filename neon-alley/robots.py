# -*- coding: utf-8 -*-
"""Round 8, stage B: the robots who live in the lane, the arcade's new inside with its television, the running
lights on the vending machines, and the signs' new lettering (only 酒 stays Chinese; the rest is Japanese with kana,
or English). In art.py's manner: numpy RGBA, one art pixel per array cell. art.sprites() lays them on the sheet.

First painted as separate sketches; this module is that work moved into the theme folder and repainted:
  robots       lighter steel (the ramp SB: lit plates as light as the vending machines' cases look on the wall),
               near-black only for joints and the side away from the light; a pixel of highlight along each head and
               each pair of shoulders; a coloured rim on the side of the nearest neon. Larger heads; the buyer
               sturdier and lit cyan by the machine he faces; the one at the window with a larger head, forearms on
               the sill and a look that moves by 2 px
  lettering    ゲーム and ネット redrawn with diagonal strokes three pixels across (two thick), so that they hold up
               beside すし and the old signs; ラーメン two pixels further from the billboard's frame
"""
import numpy as np

import art
from art import (CY, GL, INK, JD, LN, MT, PK, PLATE, TD, TI, VI, blank, box, ell, grid, pix, plate, put, ramp, stamp)

TOP = 466                        # the top of the ground floors (build_theme.TOP): ground_left() is drawn from it
PALE = (200, 206, 214)           # the pale steel of a can's lid (art.vending() uses it): a highlight, a few pixels
# the robots' steel: 0 joints, 1 the side away from the light, 2 body in shade, 3 body lit, 4 lit plate, 5 highlight
SB = ramp("#1b1925 #312d40 #4b4760 #6b6683 #928dab #c6c1dc")
CS = ramp("#3f6f7c #66a4b0 #9fdde0")      # steel lit cyan by a machine's window: shade, lit, the edge toward it
BAYER = np.array(((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5)), np.float32) / 16 + 1 / 32


# ------------------------------------------------------------------ small helpers
def dot(img, x, y, col, a=255.):
    h, w = img.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        img[y, x, :3] = col
        img[y, x, 3] = a


def seg(img, x0, y0, x1, y1, col, w=1):
    """A straight tube from (x0, y0) to (x1, y1), w pixels thick (its top left pixel follows the line)."""
    n = int(max(abs(x1 - x0), abs(y1 - y0)))
    for i in range(n + 1):
        t = i / max(n, 1)
        x, y = int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))
        for dx in range(w):
            for dy in range(w):
                dot(img, x + dx, y + dy, col)


def rr(shape, x0, y0, rw, rh, cut=1):
    """A rounded rectangle as a mask: rw x rh from (x0, y0), its corners cut by `cut` steps."""
    H, W = shape
    Y, X = np.mgrid[0:H, 0:W]
    m = (X >= x0) & (X < x0 + rw) & (Y >= y0) & (Y < y0 + rh)
    dx = np.minimum(X - x0, x0 + rw - 1 - X)
    dy = np.minimum(Y - y0, y0 + rh - 1 - Y)
    return m & (dx + dy >= cut)


def rbox(shape, cx, cy, w, h, ang, cut=1.):
    """A rectangle w across and h along, turned by ang degrees (0: upright), its middle at (cx, cy); corners cut."""
    H, W = shape
    Y, X = np.mgrid[0:H, 0:W] + .5
    a = np.radians(ang)
    u = (X - cx) * np.cos(a) + (Y - cy) * np.sin(a)          # across
    v = -(X - cx) * np.sin(a) + (Y - cy) * np.cos(a)         # along
    m = (np.abs(u) <= w / 2) & (np.abs(v) <= h / 2)
    return m & ((w / 2 - np.abs(u)) + (h / 2 - np.abs(v)) >= cut)


def shift(m, dx, dy):
    """shift(m, dx, dy)[y, x] = m[y - dy, x - dx] (False where it comes from outside)."""
    out = np.zeros_like(m)
    H, W = m.shape
    out[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = m[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]
    return out


def edge(m, dx, dy):
    """The pixels of m whose neighbour toward (dx, dy) is outside it: the side that faces that way."""
    return m & ~shift(m, -dx, -dy)


def rows(m):
    return np.mgrid[0:m.shape[0], 0:m.shape[1]][0]


def cols(m):
    return np.mgrid[0:m.shape[0], 0:m.shape[1]][1]


# ================================================================== the pair at the arcade, seen from behind
PAIR_W, PAIR_H = 44, 38
PAIR_AT = (23, 512)              # left-tied; its bottom row lies on the alcove's floor (y 549); the pointing hand
                                 # reaches its top row, just under the television's lower edge (y 512)
BENCH = 29                       # the bench's top row


def crate_plastic(img, x0, y0, w, h, rp):
    """A plastic bottle crate seen from its long side: a bright top rim, a hand hole, a grid of openings."""
    box(img, x0, y0, x0 + w, y0 + h, rp[1])
    box(img, x0, y0, x0 + w, y0 + 1, rp[2])
    box(img, x0 + w // 2 - 3, y0 + 2, x0 + w // 2 + 3, y0 + 3, rp[0])         # the hand hole
    for yy in range(y0 + 4, y0 + h - 1, 3):
        for xx in range(x0 + 2, x0 + w - 2, 4):
            box(img, xx, yy, xx + 3, yy + 2, rp[0])
    box(img, x0, y0 + 1, x0 + 1, y0 + h, rp[2])
    box(img, x0 + w - 1, y0 + 1, x0 + w, y0 + h, rp[0])
    box(img, x0, y0 + h - 1, x0 + w, y0 + h, INK)


def _speech(img, x, y, col, big, way):
    """Words flashing beside a speaker's head: an arc three pixels high (way = 1: opening to the right), and when
    big a second, wider one outside it."""
    for dx, dy in ((0, 0), (1, 1), (1, 2), (0, 3)):
        dot(img, x + way * dx, y + dy, col)
    if big:
        for dx, dy in ((2, -1), (3, 0), (3, 1), (3, 2), (3, 3), (2, 4)):
            dot(img, x + way * dx, y + dy, col)


def _trunk_back(img, x0, top, w, h, panel, rim_l, rim_r):
    """A robot's trunk from behind: a box with rounded shoulders, lit from above (a highlight along the shoulders),
    a back panel with a status light or a vent, its sides lit by what is beside it."""
    m = rr(img.shape[:2], x0, top, w, h, 2)
    y = rows(m)
    put(img, m, SB[3])
    put(img, m & (y >= top + h - 3), SB[2])
    put(img, edge(m, 0, -1), SB[5])
    put(img, m & (y == top + 1), SB[4])
    put(img, edge(m, -1, 0) & (y > top + 1), rim_l if rim_l is not None else SB[1])
    put(img, edge(m, 1, 0) & (y > top + 1), rim_r if rim_r is not None else SB[1])
    px, py = x0 + w // 2 - 2, top + 3
    if panel == "light":                                    # a panel with a status light
        box(img, px - 1, py, px + 5, py + 5, SB[2])
        box(img, px, py + 1, px + 4, py + 4, SB[0])
        box(img, px + 1, py + 2, px + 3, py + 3, CY[4])
    else:                                                   # a vent: three slots
        for k in range(3):
            box(img, px - 1, py + 1 + 2 * k, px + 6, py + 2 + 2 * k, SB[1])
    box(img, x0 + 2, top + h - 1, x0 + w - 2, top + h, SB[0])


def _arm_back(img, sx, sy, hx, hy, rim=None):
    """An arm hanging beside the trunk, two pixels thick, lit along its outer side; a dark joint at the shoulder."""
    seg(img, sx, sy, hx, hy, SB[3], 2)
    seg(img, sx + (0 if hx <= sx else 1), sy + 1, hx + (0 if hx <= sx else 1), hy, rim if rim is not None else SB[4])
    box(img, sx, sy, sx + 2, sy + 1, SB[0])
    box(img, hx, hy + 1, hx + 2, hy + 2, SB[2])


def _dome(img, cx, top, turn, ant, rim_l):
    """The cyan one's head from behind: a dome 15 wide, ear bolts, a vent on the back, an antenna with a light.
    turn = 1: turned to its right (to the other), so that its visor shows at the right edge, glowing."""
    x, y = grid(img.shape[1], img.shape[0])
    head = ell(x, y, cx + .5, top + 7.4, 7.6, 7.4) & (y < top + 11)
    put(img, head, SB[3])
    put(img, head & (y >= top + 9), SB[2])
    put(img, head & ell(x, y, cx + .5 - 1.5 * turn, top + 4.5, 4.6, 3.2), SB[4])
    put(img, edge(head, 0, -1), SB[5])                                  # the screen's light along its crown
    put(img, edge(head, -1, 0) & (y > top + 3), rim_l)
    put(img, edge(head, 1, 0) & (y > top + 3), SB[1])
    vx = cx - 3 - 2 * turn                                              # a vent on the back of the head
    for k in (6, 8):
        box(img, vx, top + k, vx + 8, top + k + 1, SB[1])
    if turn:
        box(img, cx - 8, top + 5, cx - 6, top + 9, SB[1])               # the left bolt comes round toward us
        dot(img, cx - 7, top + 6, SB[5])
        box(img, cx + 4, top + 4, cx + 9, top + 8, CY[3])               # the visor, seen from the side
        box(img, cx + 5, top + 5, cx + 9, top + 7, CY[4])
        dot(img, cx + 9, top + 4, CY[2])
    else:
        for bx in (cx - 8, cx + 8):
            box(img, bx, top + 5, bx + 2, top + 9, SB[1])
            dot(img, bx + (1 if bx > cx else 0), top + 6, SB[5])
    ax = cx - turn
    box(img, ax, top - 3, ax + 1, top, SB[4])                           # the antenna
    box(img, ax - (1 if ant else 0), top - 5 - (1 if ant else 0), ax + 2, top - 3, CY[4] if ant else SB[2])
    if ant:
        dot(img, ax - 2, top - 5, CY[2])
        dot(img, ax + 3, top - 6, CY[2])


def _flat(img, cx, top, turn, ant, rim_r):
    """The pink one's head from behind: wide and flat, 17 x 8, a seam and two bolts on the back, a stub on each
    side, a short antenna at one corner. turn = -1: turned to its left (to the other), its visor at the left edge."""
    m = rr(img.shape[:2], cx - 8, top, 17, 8, 2)
    y = rows(m)
    put(img, m, SB[3])
    put(img, m & (y >= top + 6), SB[2])
    put(img, m & (y == top + 1), SB[4])
    put(img, edge(m, 0, -1), SB[5])
    put(img, edge(m, 1, 0) & (y > top), rim_r)
    put(img, edge(m, -1, 0) & (y > top), SB[1])
    sx = cx - 5 - 2 * turn                                              # (turn is -1: the seam moves right)
    box(img, sx, top + 4, sx + 10, top + 5, SB[1])
    for bx in (sx + 1, sx + 8):
        dot(img, bx, top + 2, SB[5])
    if turn:
        box(img, cx + 9, top + 2, cx + 10, top + 6, SB[2])              # the right stub comes round
        box(img, cx - 10, top + 2, cx - 5, top + 5, PK[3])              # the visor, seen from the side
        box(img, cx - 10, top + 2, cx - 6, top + 4, PK[4])
        dot(img, cx - 11, top + 3, PK[2])
    else:
        for bx in (cx - 10, cx + 9):
            box(img, bx, top + 2, bx + 2, top + 6, SB[1])
            dot(img, bx + (1 if bx > cx else 0), top + 3, SB[4])
    ax = cx - 6 - 2 * turn
    box(img, ax, top - 2, ax + 1, top, SB[4])
    box(img, ax - 1, top - 4 - (1 if ant else 0), ax + 2, top - 2, PK[4] if ant else SB[2])
    if ant:
        dot(img, ax - 2, top - 4, PK[2])
        dot(img, ax + 2, top - 5, PK[2])


PAIR_FRAMES = (
    # (a's head turned, a's antenna lit, b's head turned, b's antenna lit, b nods, b points, speech: (who, big))
    (0, 0, 0, 0, 0, 0, None),               # 0 both watch the screen
    (1, 1, 0, 0, 0, 0, ("a", 0)),           # 1 the cyan one turns to the other and speaks
    (1, 1, 0, 0, 0, 0, ("a", 1)),           # 2 ... (its words flash)
    (1, 0, -1, 1, 0, 0, ("b", 0)),          # 3 the pink one turns and answers; the cyan one listens
    (1, 0, -1, 1, 0, 0, ("b", 1)),          # 4 ...
    (1, 1, -1, 0, 2, 0, ("a", 0)),          # 5 the cyan one speaks again, the pink one nods (its head 2 px lower)
    (0, 0, 0, 1, 0, 1, None),               # 6 the pink one points at the screen (its antenna lit)
)


def pair(f):
    """Frame f of the two robots watching television in the arcade, seen from behind, on a bench of two plastic
    crates (pink under the cyan one, cyan under the pink one). 44 x 38. See PAIR_FRAMES and PAIR_ROUND."""
    ta, aa, tb, ab, nod, point, say = PAIR_FRAMES[f]
    img = blank(PAIR_W, PAIR_H)
    crate_plastic(img, 0, BENCH, 21, 9, PK)
    crate_plastic(img, 22, BENCH, 22, 9, CY)
    # the cyan one (left): a dome on a slim trunk; the pink of the cabinet's marquee on its left side
    ca = 11
    _arm_back(img, ca - 8, 21, ca - 9, 28, PK[3])
    _arm_back(img, ca + 6, 21, ca + 7, 28, SB[2])
    _trunk_back(img, ca - 6, 19, 13, 10, "light", PK[2], None)
    box(img, ca - 1, 17, ca + 2, 19, SB[0])                             # the neck
    dot(img, ca, 18, SB[2])
    _dome(img, ca, 6, ta, aa, PK[3])
    # the pink one (right): a wide flat head on a broad trunk; the monitors' cyan on its right side
    cb = 33
    if not point:
        _arm_back(img, cb - 9, 20, cb - 10, 28, SB[2])
    _arm_back(img, cb + 7, 20, cb + 8, 28, CY[3])
    _trunk_back(img, cb - 7, 18, 15, 11, "vent", None, CY[2])
    box(img, cb - 1, 16, cb + 2, 18, SB[0])
    _flat(img, cb, 8 + nod, tb, ab, CY[3])
    if say:
        who, big = say
        if who == "a":
            _speech(img, 21, 7, CY[4], big, 1)
        else:
            _speech(img, 22, 8, PK[4], big, -1)
    if point:                                                           # its left arm raised, pointing at the screen
        for (x0, y0, x1, y1) in ((cb - 8, 20, cb - 12, 10), (cb - 12, 10, cb - 15, 2)):
            seg(img, x0, y0, x1, y1, SB[4], 3)
            seg(img, x0, y0, x1, y1, SB[5])
        box(img, cb - 8, 20, cb - 6, 22, SB[0])                         # the shoulder
        box(img, cb - 13, 10, cb - 10, 12, SB[2])                       # the elbow
        box(img, cb - 17, 1, cb - 14, 4, SB[5])                         # the hand, a finger up
        box(img, cb - 17, 0, cb - 16, 1, SB[5])
        dot(img, cb - 14, 3, PK[3])
    return img


# (frame, seconds): about 24 s. They watch; the cyan one turns and says something; the pink one answers; the cyan
# one again, and the pink one nods; they watch; the pink one points at the screen and says something; they watch.
PAIR_ROUND = ((0, 6.0),
              (1, .35), (2, .35), (1, .35), (2, .35), (1, .35), (2, .45),
              (3, .35), (4, .35), (3, .35), (4, .35), (3, .35), (4, .35), (3, .6),
              (5, .5), (1, .35), (5, .5), (1, .4),
              (0, 7.0),
              (6, 1.4), (0, 2.65))


# ------------------------------------------------------------------ the television and the arcade's new inside
TV = (32, 492)                   # the case's top left corner (30 x 20), left-tied
TV_SCREEN = (34, 494)            # where tv(f) goes (26 x 16)
TV_W, TV_H = 26, 16
SCREENS_NEW = ((70, 517), (11, 496), (70, 497))     # the three game screens: the pong (pink) moves into a cabinet

DIG = {"1": (".#.", "##.", ".#.", ".#.", "###"), "8": ("###", "#.#", "###", "#.#", "###")}


def _tv_bg(top, bottom):
    img = blank(TV_W, TV_H)
    for yy in range(TV_H):
        box(img, 0, yy, TV_W, yy + 1, top if yy < 9 else bottom)
    return img


def tv(f):
    """The television's programme, 26 x 16, two frames for each picture so that it moves a little:
    0, 1  the weather: a cloud, rain falling out of it (moving down), 18 and a degree sign
    2, 3  the news: a robot reading it at a desk, a picture beside it, a ticker running along the bottom
    4, 5  an advertisement for the machines' can: a pink can, bubbles rising, POP; in 5 a glint runs over the can
    6     noise, between two pictures"""
    if f in (0, 1):
        img = _tv_bg(VI[0], TI[1])
        x, y = grid(TV_W, TV_H)
        cloud = ell(x, y, 7, 5.6, 4.2, 2.6) | ell(x, y, 10.8, 4.2, 3.6, 3) | ell(x, y, 13.6, 6, 3, 2.1)
        cloud &= y < 8
        put(img, cloud, CY[4])
        put(img, cloud & (y > 6), CY[3])
        for i, cx_ in enumerate((5, 8, 11, 14)):
            yy = 9 + (2 * f + 3 * i) % 5
            box(img, cx_, yy, cx_ + 1, yy + 2, CY[3])
        stamp(img, pix(DIG["1"], {"#": LN[4]}), 18, 4)
        stamp(img, pix(DIG["8"], {"#": LN[4]}), 22, 4)
        dot(img, 25, 3, LN[4])
        box(img, 18, 11, 25, 12, LN[2])                                 # a bar for the day
        box(img, 18, 13, 22, 14, CY[2])
        return img
    if f in (2, 3):
        img = _tv_bg(TI[1], TI[1])
        box(img, 0, 0, TV_W, 1, PK[2])
        # the newsreader: a box head with two lamp eyes, an antenna, shoulders, a desk
        hm = rr((TV_H, TV_W), 4, 3, 9, 6, 1)
        put(img, hm, MT[4])
        put(img, edge(hm, 1, 0), MT[3])
        box(img, 6, 5, 7, 6, CY[4])
        box(img, 10, 5, 11, 6, CY[4])
        box(img, 7, 7, 10, 8, MT[2])
        box(img, 8, 1, 9, 3, MT[4])
        dot(img, 8, 1, PK[4])
        box(img, 3, 9, 14, 12, MT[3])
        box(img, 7, 9, 10, 10, MT[4])
        box(img, 1, 11, 16, 12, PK[1])
        # the picture beside: lit windows of a far street
        box(img, 16, 2, 24, 9, CY[1])
        box(img, 16, 2, 24, 3, CY[3])
        for wx, wy in ((17, 4), (19, 6), (21, 4), (22, 6)):
            box(img, wx, wy, wx + 1, wy + 1, LN[4])
        # the ticker
        box(img, 0, 13, TV_W, 16, PK[2])
        for xx in range(-6, TV_W, 6):
            sx = xx - 3 * (f - 2)
            box(img, max(sx, 0), 14, max(min(sx + 4, TV_W), 0), 15, PK[4])
        box(img, 0, 13, 3, 16, LN[3])
        return img
    if f in (4, 5):
        img = _tv_bg(PK[0], (56, 20, 62))
        x, y = grid(TV_W, TV_H)
        can = (x > 5) & (x < 13) & (y > 2) & (y < 15)
        put(img, can, PK[3])
        put(img, can & (x > 11), PK[2])
        put(img, can & (x < 7), PK[4])
        put(img, can & (y > 6) & (y < 9), PALE)
        box(img, 6, 2, 12, 3, PALE)
        box(img, 7, 1, 11, 2, (150, 146, 164))
        box(img, 6, 14, 12, 15, PK[1])
        if f == 5:                                                      # a glint runs down it, a star beside
            box(img, 8, 3, 9, 13, PK[4])
            for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
                dot(img, 4 + dx, 4 + dy, PALE)
        for bx, by in (((14, 12), (14, 7)) if f == 4 else ((14, 10), (14, 5))):
            dot(img, bx, by, CY[4])
        art.text3(img, "POP", 15, 2, LN[4])
        box(img, 16, 9, 25, 10, LN[3])
        box(img, 16, 11, 23, 12, PK[4])
        return img
    img = _tv_bg(MT[1], MT[1])                                          # noise
    rnd = np.random.default_rng(31)
    for yy in range(TV_H):
        for _ in range(3):
            x0 = int(rnd.integers(0, TV_W - 2))
            box(img, x0, yy, min(x0 + int(rnd.integers(2, 9)), TV_W), yy + 1,
                (CY[1], CY[3], PK[3], VI[3], PALE)[int(rnd.integers(0, 5))])
    return img


# (frame, seconds) for the television: weather 7.2 s, noise, news 9 s, noise, the advertisement 4.4 s, noise
TV_ROUND = tuple([(0, .6), (1, .6)] * 6 + [(6, .2)] + [(2, .5), (3, .5)] * 9 + [(6, .2)]
                 + [(4, .7), (5, .4)] * 4 + [(6, .2)])


def tv_case(img, x0, y0):
    """The television, 30 x 20, on a bracket from the ceiling: a dark case, its screen (left dark: tv() goes there),
    a standby light that is green while it plays."""
    box(img, x0 + 13, y0 - 13, x0 + 15, y0, MT[2])                     # the bracket's pole, and its foot
    box(img, x0 + 13, y0 - 13, x0 + 14, y0, MT[3])
    box(img, x0 + 10, y0 - 2, x0 + 20, y0, MT[1])
    box(img, x0, y0, x0 + 30, y0 + 20, MT[1])
    box(img, x0, y0, x0 + 30, y0 + 1, MT[3])
    box(img, x0, y0 + 19, x0 + 30, y0 + 20, INK)
    box(img, x0 + 29, y0 + 1, x0 + 30, y0 + 19, MT[0])
    box(img, x0 + 1, y0 + 1, x0 + 29, y0 + 19, MT[0])                   # the bezel
    box(img, x0 + 2, y0 + 2, x0 + 28, y0 + 18, CY[0])                   # the screen (tv() covers it)
    box(img, x0 + 25, y0 + 18, x0 + 27, y0 + 19, JD[3])                 # the standby light


def cabinet(img, x0, y0):
    """An upright arcade cabinet, 20 x 61: a lit marquee, the screen in a bezel (the pong game goes there: its
    16 x 11 at (x0 + 2, y0 + 7)), the control panel with a stick and two buttons, the coin door; violet sides."""
    w, h = 20, 61
    box(img, x0, y0, x0 + w, y0 + h, VI[0])
    box(img, x0, y0, x0 + 1, y0 + h, VI[1])
    box(img, x0 + w - 1, y0 + 4, x0 + w, y0 + h, MT[0])
    box(img, x0 + 1, y0 + 1, x0 + w - 1, y0 + 4, PK[2])                 # the marquee
    box(img, x0 + 3, y0 + 2, x0 + w - 3, y0 + 3, PK[4])
    box(img, x0 + 1, y0 + 6, x0 + w - 1, y0 + 19, MT[0])                # the bezel
    box(img, x0 + 2, y0 + 7, x0 + 18, y0 + 18, CY[0])
    box(img, x0, y0 + 20, x0 + w, y0 + 23, MT[2])                       # the control panel
    box(img, x0, y0 + 20, x0 + w, y0 + 21, MT[4])
    box(img, x0 + 4, y0 + 18, x0 + 5, y0 + 21, MT[3])                   # the stick
    box(img, x0 + 3, y0 + 17, x0 + 6, y0 + 18, PK[3])
    box(img, x0 + 10, y0 + 21, x0 + 12, y0 + 22, CY[3])
    box(img, x0 + 14, y0 + 21, x0 + 16, y0 + 22, PK[3])
    box(img, x0 + 6, y0 + 36, x0 + 14, y0 + 44, MT[1])                  # the coin door
    box(img, x0 + 8, y0 + 38, x0 + 9, y0 + 41, LN[3])
    box(img, x0 + 11, y0 + 38, x0 + 12, y0 + 41, LN[3])
    for yy in range(y0 + 26, y0 + h - 2, 6):                            # a stripe of neon art down its side
        box(img, x0 + 1, yy, x0 + 2, yy + 3, VI[2])
    box(img, x0, y0 + h - 1, x0 + w, y0 + h, INK)


def steel_cab(img, x0, y0, w, h):
    """A low steel cabinet (under the two stacked monitors, where a wooden crate was): a lit top edge, vent slots,
    a small cyan light."""
    box(img, x0, y0, x0 + w, y0 + h, MT[1])
    box(img, x0, y0, x0 + w, y0 + 1, MT[3])
    box(img, x0, y0 + h - 1, x0 + w, y0 + h, INK)
    for yy in range(y0 + 4, y0 + h - 3, 3):
        box(img, x0 + 4, yy, x0 + w - 10, yy + 1, MT[0])
    box(img, x0 + w - 6, y0 + 4, x0 + w - 4, y0 + 5, CY[3])
    box(img, x0 + 1, y0 + 1, x0 + 2, y0 + h - 1, MT[2])


def ground_left():
    """The left ground floor (art.ground_left()) with the arcade's inside new: what lies within the cyan tube of its
    mouth (x 9 to 111, y 479 to 549; the first sketch's arcade_room(), which was to be drawn over the old ground
    floor, is here painted into it, which saves a sprite and its bytes). The pair and the game screens go over it,
    the television's programme into its case. From the left: an
    upright arcade cabinet (the pong game moves into it: SCREENS_NEW[1]), the television on its bracket over the
    pair's place, the two stacked monitors as before, now on a steel cabinet, and at the right a pink plastic crate
    on a cyan one where the small wooden crate was. The rack and the wooden crates are gone."""
    full = art.ground_left()
    box(full, 9, 10, 112, art.GROUND, art.DARK)                         # empty the alcove
    box(full, 12, 14, 108, 64, (17, 12, 26))                            # its back wall
    box(full, 12, 63, 108, 64, (24, 18, 36))                            # a skirting where it meets the floor
    cabinet(full, 9, 23)
    # the television's light on the back wall round it: cyan, in flat steps with a checker between them
    yy, xx = np.mgrid[0:full.shape[0], 0:full.shape[1]] + .5
    f = np.clip(1 - np.hypot((xx - 47) / 30, (yy - 38) / 22), 0, 1) * .5
    by = BAYER[np.arange(full.shape[0])[:, None] % 4, np.arange(full.shape[1])[None, :] % 4]
    f = np.floor(f / .1 + by) * .1
    wall_ = (xx >= 12) & (xx < 108) & (yy >= 14) & (yy < 63)
    full[..., :3] = np.where(wall_[..., None], full[..., :3] + np.array((14, 150, 156), np.float32) * f[..., None] * .55, full[..., :3])
    tv_case(full, TV[0], TV[1] - TOP)
    for (sx, sy) in ((70, 51), (70, 31)):                               # the two stacked monitors, as they were
        art.monitor(full, sx - 4, sy - 3)
    steel_cab(full, 64, 68, 30, 16)
    art.sag(full, 92, 60, 104, 74, 6, INK)                              # the lead
    crate_plastic(full, 96, 75, 14, 9, CY)
    crate_plastic(full, 97, 67, 12, 8, PK)
    return full


# ================================================================== the buyer at the vending machine
BUY_W, BUY_H = 42, 42
BUY_AT = (-140, 514)             # right-tied; its feet on the pavement's line (its last row is y 555)
MX = -114 - BUY_AT[0]            # the mirrored machine's left edge in the sprite (26): its slot at MX + 2 .. MX + 4,
                                 # rows 11 to 13; its buttons rows 15, 18, 21, 24; its tray from MX + 6, rows 29 and 30
BUY_FRAMES = ("stand", "coin", "button", "wait", "tray", "can", "cheers")


def _capsule(img, hx, hy, tilt, bright, ant):
    """The jade-eyed one's head seen from its right side, facing right (toward the machine): a capsule 13 x 12, an
    ear disc, a visor band round its front, an antenna at the back. tilt: -1 looking up, 1 looking down."""
    m = rr(img.shape[:2], hx, hy, 13, 12, 3)
    x, y = cols(m), rows(m)
    put(img, m, SB[3])
    put(img, m & (x < hx + 4), SB[2])
    put(img, m & (y >= hy + 9) & (x < hx + 9), SB[2])
    put(img, edge(m, 0, -1), SB[5])
    put(img, edge(m, -1, 0), SB[1])
    put(img, m & (x >= hx + 10), CS[1])                                 # the machine's light on its face
    put(img, edge(m, 1, 0), CS[2])
    box(img, hx + 3, hy + 5, hx + 7, hy + 9, SB[1])                     # the ear disc
    box(img, hx + 4, hy + 6, hx + 6, hy + 8, SB[2])
    dot(img, hx + 4, hy + 6, SB[4])
    vy = hy + 4 + tilt
    box(img, hx + 8, vy, hx + 13, vy + 3, JD[3] if bright else JD[2])   # the visor, round the front
    box(img, hx + 9, vy + 1, hx + 13, vy + 2, JD[4] if bright else JD[3])
    dot(img, hx + 12, vy + 1, JD[4])
    if bright:
        dot(img, hx + 13, vy + 1, JD[4])
        dot(img, hx + 13, vy - 1, JD[2])
        dot(img, hx + 13, vy + 3, JD[2])
    ax = hx + 3
    box(img, ax, hy - 3, ax + 1, hy, SB[4])
    box(img, ax - (1 if ant else 0), hy - 4, ax + 2, hy - 3, JD[4] if ant else SB[2])


def _side_trunk(img, tx, ty, w=13, h=13, ang=0., plate=True):
    """Its trunk from the side, w across and h tall, turned by ang (bent at the hip): lit steel, the front (toward
    the machine) cyan, a pack on its back, a light on its chest."""
    cx, cy = tx + w / 2, ty + h / 2
    m = rbox(img.shape[:2], cx, cy, w, h, ang, 2.)
    a = np.radians(ang)
    X, Y = np.mgrid[0:img.shape[0], 0:img.shape[1]][::-1] + .5
    u = (X - cx) * np.cos(a) + (Y - cy) * np.sin(a)
    v = -(X - cx) * np.sin(a) + (Y - cy) * np.cos(a)
    put(img, m, SB[3])
    put(img, m & (u < -w / 2 + 3.5), SB[2] if not ang else SB[4])       # its back, away from the machine (bent: lit
                                                                        # from above)
    put(img, m & (v > h / 2 - 3), SB[2])
    put(img, m & (u > w / 2 - 3.5), CS[1])                             # its front, lit by the machine
    put(img, m & (u > w / 2 - 1.5), CS[2])
    put(img, m & (v < -h / 2 + 1.6) & (u < w / 2 - 2), SB[5])          # the shoulders
    if plate:
        put(img, m & (np.abs(u + 1) < 2.2) & (np.abs(v - 1) < 2.2), SB[2])  # a plate on its side, with a bolt
        put(img, m & (np.abs(u + 1) < 1) & (np.abs(v - 1) < 1), SB[4])
    pack = rbox(img.shape[:2], cx - np.cos(a) * (w / 2 + .8), cy - np.sin(a) * (w / 2 + .8), 3, h - 4, ang, .5)
    put(img, pack & ~m, SB[1])
    if ang:
        put(img, edge(m, 0, -1), SB[5])
    light = rbox(img.shape[:2], cx + np.cos(a) * (w / 2 - 2.5) + np.sin(a) * 3, cy + np.sin(a) * (w / 2 - 2.5) - np.cos(a) * 3,
                 1.6, 2.6, ang, 0)
    put(img, light, JD[4])
    return m


def _leg(img, hx, hy, kx, ky, fx, fy, near):
    c, hi = (SB[3], SB[4]) if near else (SB[1], SB[2])
    seg(img, hx, hy, kx, ky, c, 3)
    seg(img, kx, ky, fx, fy, c, 3)
    seg(img, kx + 2, ky, fx + 2, fy, CS[1] if near else SB[2])        # its front, toward the machine
    box(img, kx, ky + 1, kx + 3, ky + 2, SB[0])                         # the knee
    box(img, fx - 1, fy + 2, fx + 6, fy + 4, c)                         # the foot
    box(img, fx - 1, fy + 2, fx + 6, fy + 3, hi)


def _arm(img, sx, sy, ex, ey, hx, hy):
    seg(img, sx, sy, ex, ey, SB[4], 2)
    seg(img, ex, ey, hx, hy, SB[4], 2)
    seg(img, sx, sy, ex, ey, SB[5])
    seg(img, ex, ey, hx, hy, SB[5])
    box(img, sx, sy, sx + 3, sy + 3, SB[1])                             # the shoulder joint
    box(img, sx + 1, sy + 1, sx + 2, sy + 2, SB[4])
    box(img, ex, ey, ex + 2, ey + 2, SB[1])                             # the elbow
    box(img, hx, hy, hx + 3, hy + 3, CS[2])                             # the hand, lit by the machine


def buyer(f):
    """Frame f of the robot at the vending machine, seen from its right side, facing the machine (the machine is
    mirrored by the scene, so that its coin slot and buttons are on its left, at MX of this sprite). 40 x 42.
      0 standing, looking at the machine      1 its arm up, a coin at the slot      2 a finger on the top button
      3 waiting, its head tilted down to the tray      4 bent at the hip, its head low, a hand in the tray
      5 upright, a can in its hand      6 the can raised, its visor brighter (pleased)"""
    pose = BUY_FRAMES[f]
    img = blank(BUY_W, BUY_H)
    if pose == "tray":
        # bent: the hips pushed back, the trunk forward over the knees, the head lower than the back, one arm down
        # into the tray
        hip, a, L = (11.5, 29.), 50., 13
        sa, ca_ = np.sin(np.radians(a)), np.cos(np.radians(a))
        _leg(img, 9, 28, 11, 33, 8, 37, False)
        _leg(img, 11, 28, 14, 33, 12, 37, True)
        _side_trunk(img, hip[0] + sa * L / 2 - 6.5, hip[1] - ca_ * L / 2 - L / 2, 13, L, a, plate=False)
        nx, ny = hip[0] + sa * L, hip[1] - ca_ * L                      # the neck, at the trunk's top, bent down
        box(img, int(nx) - 1, int(ny) - 1, int(nx) + 3, int(ny) + 3, SB[0])
        _capsule(img, int(nx) - 1, int(ny) + 1, 1, False, False)
        _arm(img, int(nx) - 3, int(ny) - 2, int(nx) + 6, int(ny) + 4, MX + 9, 28)
        return img
    tx, ty = 8, 15
    _leg(img, 9, 28, 9, 34, 9, 37, False)
    _leg(img, 13, 28, 14, 34, 13, 37, True)
    box(img, tx + 2, 27, tx + 11, 29, SB[1])                            # the hips
    _side_trunk(img, tx, ty, 13, 13)
    hx, hy = tx + (1 if pose == "wait" else 0), 2
    tilt = {"coin": -1, "wait": 1}.get(pose, 0)
    box(img, tx + 4, 13, tx + 8, 15, SB[0])                             # the neck
    _capsule(img, hx, hy + (1 if pose == "wait" else 0), tilt, pose == "cheers", pose == "cheers")
    sx, sy = tx + 5, ty + 2
    if pose in ("stand", "wait"):
        _arm(img, sx, sy, sx + 2, sy + 6, sx + 3, sy + 10)
    elif pose == "coin":
        _arm(img, sx, sy, sx + 8, sy + 1, MX, 11)
        box(img, MX + 2, 11, MX + 4, 13, LN[4])                         # the coin, at the slot
    elif pose == "button":
        _arm(img, sx, sy, sx + 8, sy + 4, MX, 14)
        box(img, MX + 2, 15, MX + 4, 16, PALE)                          # a finger on the top button
    elif pose == "can":
        _arm(img, sx, sy, sx + 2, sy + 7, sx + 9, sy + 5)
        box(img, sx + 11, sy, sx + 14, sy + 6, PK[3])                   # the can, upright in its hand
        box(img, sx + 11, sy, sx + 14, sy + 1, PALE)
        box(img, sx + 13, sy + 1, sx + 14, sy + 6, PK[2])
        dot(img, sx + 12, sy + 3, PK[4])
    elif pose == "cheers":
        _arm(img, sx, sy, sx + 7, sy - 2, sx + 10, sy - 9)
        box(img, sx + 11, sy - 14, sx + 14, sy - 8, PK[3])
        box(img, sx + 11, sy - 14, sx + 14, sy - 13, PALE)
        box(img, sx + 13, sy - 13, sx + 14, sy - 8, PK[2])
        dot(img, sx + 12, sy - 11, PK[4])
    return img


# (frame, seconds): 30 s, the purchase about 8
BUY_ROUND = ((0, 12.0), (1, 1.2), (2, 1.0), (3, 2.6), (4, 1.2), (5, 1.0), (6, 1.6), (5, 1.4), (0, 8.0))


# ================================================================== the one at the window (right building, UP[3])
WIN_W, WIN_H = 44, 48
WIN_AT = (-102, 242)             # right-tied; the window's frame is at x 4 to 33, rows 2 to 41 of the sprite
WX, WY = 4, 2                    # the window's top left corner in the sprite (frame x -98, y 244)


def _room(img):
    """What the open casements show: the room, lit teal by a screen out of sight (darker at the edges)."""
    x0, y0 = WX + 1, WY + 13
    box(img, x0, y0, x0 + 28, y0 + 26, TD[1])                         # the far wall
    box(img, x0, y0 + 3, x0 + 13, y0 + 21, TD[2])                     # brighter toward the screen, at the left
    box(img, x0, y0, x0 + 28, y0 + 3, TD[0])                          # the ceiling's shadow
    box(img, x0 + 15, y0 + 8, x0 + 28, y0 + 9, TD[3])                 # a shelf, things on it against the wall
    for bx, bw, bh in ((16, 2, 4), (19, 3, 2), (24, 2, 5)):
        box(img, x0 + bx, y0 + 8 - bh, x0 + bx + bw, y0 + 8, TD[0])
    box(img, x0, y0 + 21, x0 + 28, y0 + 26, TD[0])                     # a sideboard's dark front, its lit top
    box(img, x0, y0 + 21, x0 + 28, y0 + 22, TD[3])


def _casements_open(img):
    """Each casement swung outward and seen nearly edge on: the left one a thin strip against the left of the
    opening, the right one standing out past the frame over the tiles; their outer edges lie a little higher (they
    come toward us)."""
    for i, (x, c) in enumerate(((WX + 1, MT[3]), (WX + 2, GL[2]), (WX + 3, MT[4]))):
        box(img, x, WY + 13 - (i + 1) // 2, x + 1, WY + 39 - (i + 1) // 2, c)
    box(img, WX + 1, WY + 38, WX + 4, WY + 39, MT[2])
    for i, c in enumerate((MT[3], GL[3], GL[2], GL[3], MT[4])):
        x = WX + 29 + i
        box(img, x, WY + 13 - i // 2, x + 1, WY + 39 - i // 2, c)
    box(img, WX + 34, WY + 14, WX + 35, WY + 38, INK)                   # its shadow on the tiles


def _box_head(img, hx, hy, look, rim_r=True, bright=False):
    """The violet-eyed one's head from the front: a rounded box 14 x 11, two round lamp eyes (look: where they
    look, -2..2 across, and up or down), a grille for a mouth, an ear disc on each side, a bent antenna; lit from
    behind by the room (teal along its top and left) and from the right by the pink sign."""
    gx, gy = look
    m = rr(img.shape[:2], hx, hy, 14, 11, 2)
    y = rows(m)
    put(img, m, SB[3])
    put(img, m & (y >= hy + 8), SB[2])
    put(img, edge(m, 0, -1), SB[5])
    put(img, edge(m, -1, 0), TD[3])
    if rim_r:
        put(img, edge(m, 1, 0), PK[3])
    box(img, hx + 2, hy + 2, hx + 12, hy + 7, SB[1])                    # the face plate, darker, the eyes in it
    ex, ey = hx + 4 + gx, hy + 3 + gy
    for dx in (0, 5):
        box(img, ex + dx - 1, ey, ex + dx + 2, ey + 2, VI[3] if not bright else VI[4])
        dot(img, ex + dx + (1 if gx >= 0 else -1) * 0 + (1 if gx > 0 else 0), ey, VI[4] if not bright else (255, 255, 255))
    for dx in (5, 7, 9):                                                # the grille
        dot(img, hx + dx, hy + 9, SB[1])
    box(img, hx - 1, hy + 3, hx, hy + 7, SB[1])
    box(img, hx + 14, hy + 3, hx + 15, hy + 7, PK[2] if rim_r else SB[1])
    seg(img, hx + 9, hy - 1, hx + 10 + gx // 2, hy - 3, SB[4])
    box(img, hx + 10 + gx // 2, hy - 5, hx + 12 + gx // 2, hy - 3, VI[4] if bright else VI[2])


def window_bot(f):
    """Frame f of the window on the right building's fourth storey (its glass 28 x 38 at (-97, 245)) and the robot
    who opens it and leans out. 44 x 48. Lit from behind by the room's teal, from the right by the pink sign.
      0 shut (nothing: the storey's own window shows)   1 the casements ajar   2 open, swung out, seen edge on
      3 its head coming up to the sill   4 leaning out on its forearms, looking down and to the left at the street
      5 looking to the right at the fish   6 looking up, one hand held out palm up in the rain, a drop on it
      7 pulling back, a hand on the right casement"""
    img = blank(WIN_W, WIN_H)
    if f == 0:
        return img
    if f == 1:                                                          # ajar: the meeting stiles part
        box(img, WX + 13, WY + 13, WX + 17, WY + 39, TD[1])
        box(img, WX + 12, WY + 13, WX + 13, WY + 39, MT[3])
        box(img, WX + 17, WY + 13, WX + 18, WY + 39, MT[4])
        box(img, WX + 18, WY + 13, WX + 19, WY + 39, MT[2])
        return img
    _room(img)
    if f in (3, 7):                                                     # inside, behind the sill
        hy = WY + 29 if f == 3 else WY + 25
        _box_head(img, WX + 8, hy, (0, 0) if f == 3 else (2, -1), False)
        if f == 7:
            m = rr(img.shape[:2], WX + 5, hy + 11, 20, 8, 2) & (rows(img[..., 0]) < WY + 39)
            put(img, m, SB[3])
            put(img, edge(m, 0, -1), SB[5])
            seg(img, WX + 21, hy + 12, WX + 26, hy + 5, SB[4], 2)
            seg(img, WX + 26, hy + 5, WX + 29, hy + 1, SB[4], 2)
            box(img, WX + 29, hy, WX + 32, hy + 3, SB[5])
        box(img, WX, WY + 39, WX + 30, WY + 40, MT[3])                 # the frame's bottom stays in front
        _casements_open(img)
        return img
    _casements_open(img)
    if f == 2:
        return img
    # leaning out: shoulders over the sill, forearms laid along it, the head out in front of the opening
    look = {4: (-2, 1), 5: (2, 0), 6: (0, -1)}[f]
    hx, hy = WX + 8 + look[0] // 2, WY + 20 + (1 if f == 4 else 0)
    tm = rr(img.shape[:2], WX + 5, WY + 32, 20, 8, 3)                   # the shoulders and chest
    put(img, tm, SB[3])
    put(img, edge(tm, 0, -1), SB[5])
    put(img, edge(tm, -1, 0), TD[3])
    put(img, edge(tm, 1, 0), PK[3])
    box(img, WX + 12, WY + 34, WX + 18, WY + 37, SB[1])                # a plate on its chest, a light
    box(img, WX + 14, WY + 35, WX + 16, WY + 36, VI[3])
    box(img, hx + 5, hy + 11, hx + 9, hy + 12, SB[0])                  # the neck
    _box_head(img, hx, hy, look, True, f == 6)
    for (ax, bx) in ((WX + 2, WX + 11), (WX + 28, WX + 18)):            # forearms on the sill, hands toward the middle
        if f == 6 and ax > WX + 20:
            continue
        x0, x1 = min(ax, bx), max(ax, bx) + 2
        box(img, x0, WY + 38, x1, WY + 41, SB[4])
        box(img, x0, WY + 38, x1, WY + 39, SB[5])
        box(img, x0, WY + 40, x1, WY + 41, SB[2])
        box(img, ax, WY + 37, ax + 3, WY + 41, SB[1])                   # the elbows
        box(img, bx - 1, WY + 40, bx + 3, WY + 44, SB[4])               # the hands, over the edge
        box(img, bx - 1, WY + 43, bx + 3, WY + 44, SB[2])
    if f == 6:                                                          # its right hand out in the rain, palm up
        seg(img, WX + 22, WY + 35, WX + 31, WY + 35, SB[4], 2)
        seg(img, WX + 31, WY + 35, WX + 36, WY + 30, SB[4], 2)
        box(img, WX + 30, WY + 35, WX + 32, WY + 37, SB[1])
        box(img, WX + 35, WY + 29, WX + 40, WY + 31, SB[5])             # the open hand
        dot(img, WX + 35, WY + 28, SB[5])
        dot(img, WX + 39, WY + 28, SB[5])
        dot(img, WX + 37, WY + 26, CY[4])                               # a drop falling on to it
        dot(img, WX + 37, WY + 25, CY[3], 175)
    return img


# (frame, seconds): 40 s; the robot is out for about 25 of them
WIN_ROUND = ((0, 11.0), (1, 1.0), (2, 1.2), (3, 1.0), (4, 8.0), (5, 7.0), (6, 6.0), (4, 2.0), (7, 1.0), (2, .8),
             (1, .6), (0, .4))


# ================================================================== the vending machine's running lights
RUN_AT = (20, 11)                # the overlay's place in art.vending() as it is (unmirrored); mirrored: (1, 11)
RUN_W, RUN_H = 5, 24


def vend_run(f, n=4, pink=False):
    """Frame f of the machine's button column (5 x 24, at RUN_AT in the machine): the display shows a bar that
    fills and blinks out; four buttons light one after another down the column. In cyan, or in pink for the pink
    machine (painted so, not turned by a hue rotation: a filter over something animated cost drawing time)."""
    CY = PK if pink else art.CY
    img = blank(RUN_W, RUN_H)
    box(img, 0, 0, RUN_W, RUN_H, MT[2])
    box(img, 0, 0, 1, RUN_H, MT[3])
    box(img, 1, 1, 4, 4, INK)                                           # the display
    for i in range(min(f + 1, 3) if f < 3 else 0):
        dot(img, 1 + i, 2, CY[4])
    if f == 3:
        box(img, 1, 1, 4, 2, CY[1])
    box(img, 2, 6, 3, 9, MT[0])                                         # the coin slot
    for k in range(n):                                                  # the buttons
        yy = 10 + 3 * k
        box(img, 1, yy, 4, yy + 2, MT[0])
        if k == f:
            box(img, 1, yy, 4, yy + 2, CY[2])
            box(img, 2, yy, 3, yy + 2, CY[4])
        else:
            dot(img, 2, yy, CY[1])
    return img


RUNS_W = 54                      # vend_runs(): from the cyan machine's button column (it is mirrored: at its left
                                 # edge, VEND[0]) to the pink one's (VEND[1] + RUN_AT[0]), both in one sprite


def vend_runs(f):
    """Frame f of both machines' button columns in one sprite (RUNS_W x 24, its left edge at the cyan machine's
    left edge, RUN_AT[1] down): the cyan one mirrored, the pink one half a round behind. (One animated sprite for
    the two: four copies of one, with the mirror in the puddle, cost the graphics card about 4 % more.)"""
    img = blank(RUNS_W, RUN_H)
    img[:, :RUN_W] = vend_run(f)[:, ::-1]
    img[:, RUNS_W - RUN_W:] = vend_run((f + 2) % 4, pink=True)
    return img


# ================================================================== lettering
# Hand-made from Yu Gothic Bold drawn with no smoothing, then mended: strokes two pixels wide, diagonals three across
# a row so that they are as heavy as the upright ones.
# ゲーム, upright: ゲ with its two dots apart, the long mark as an upright stroke, ム
G_GE = ("....###...##.##.", "....###...##.##.", "...###..........", "...############.", "..#############.",
        "..###.....###...", ".###......###...", ".##.......###...", "###......###....", "##.......###....",
        ".........###....", "........###.....", ".......###......", ".....####.......", "...####.........",
        "..###...........")
G_CHOON_V = ("##",) * 10
G_MU = ("....###.......", "....###.......", "...###........", "...###........", "..###.........",
        "..###....###..", ".###......###.", ".###.......###", "###.........##", "###.........##",
        "##############", "##############")
# すし: two large glyphs, 19 x 20 each (as 夜 and 市)
G_SU = (".........##........", ".........##........", "###################", "###################",
        ".........##........", ".........##........", "......#####........", ".....######........",
        "....##...##........", "....##...##........", "....##...##........", ".....##.###........",
        "......#####........", ".........##........", "........##.........", ".......###.........",
        "......###..........", "....####...........", "..####.............", "..##...............")
G_SHI_K = ("....##.............", "....##.............", "....##.............", "....##.............",
           "....##.............", "....##.............", "....##.............", "....##.............",
           "....##.............", "....##.............", "....##.............", "....##.............",
           "....##.............", "....##..........##.", "....##.........##..", "....###.......###..",
           ".....###.....###...", "......#########....", "........#####......", "...................")
# ネット, upright (the small ッ sits toward the right of its line)
G_NE = ("......##......", "......###.....", ".############.", ".############.", ".........###..",
        "........###...", "......####....", "....######....", "..####.##.###.", "####...##..###",
        "##.....##...##", ".......##.....", ".......##.....", ".......##.....")
G_TSU_S = ("##...##....##", ".##...##...##", "..##...##..##", "..........###", ".........###.",
           ".......####..", "....#####....", "..####.......")
G_TO = ("##.......", "##.......", "##.......", "##.......", "####.....", "#####....", "##.####..", "##..####.",
        "##....###", "##.......", "##.......", "##.......", "##.......", "##.......")
# ゆ in the ring (in place of 當)
G_YU_K = (".......##.....", "##.....##.....", "##..########..", "##.##..##..##.", "####...##...##",
          "###....##...##", "##.....##...##", "##.....##...##", "##.....##..##.", "##...#######..",
          "......###.....", ".....##.......", "...###........", "..##..........")
# ラーメン on the billboard: 11 x 11 each, two by two
G_RA = (".#########.", ".#########.", "...........", "###########", "###########", ".........##",
        "........##.", ".......##..", ".....###...", "..####.....", ".##........")
G_CHOON_H = ("...........",) * 4 + ("###########",) * 2 + ("...........",) * 5
G_ME = ("........##.", "........##.", "..##...##..", "...##.##...", "....###....", "....###....",
        "...##.##...", "..##...##..", ".##........", "##.........", "#..........")
G_N = ("##.........", ".##........", "..##......#", ".........##", "........##.", ".......##..",
       "......##...", "....###....", "..###......", "###........", "#..........")

# capitals in tubes two pixels wide, 8 high
BLK = {
    "A": ("..###..", ".##.##.", "##...##", "##...##", "#######", "#######", "##...##", "##...##"),
    "D": ("#####..", "######.", "##..###", "##...##", "##...##", "##..###", "######.", "#####.."),
    "E": ("######", "######", "##....", "#####.", "#####.", "##....", "######", "######"),
    "H": ("##...##", "##...##", "##...##", "#######", "#######", "##...##", "##...##", "##...##"),
    "I": ("##",) * 8,
    "L": ("##....",) * 6 + ("######",) * 2,
    "N": ("##...##", "###..##", "####.##", "##.####", "##..###", "##...##", "##...##", "##...##"),
    "O": (".#####.", "#######", "##...##", "##...##", "##...##", "##...##", "#######", ".#####."),
    "P": ("######.", "#######", "##...##", "#######", "######.", "##.....", "##.....", "##....."),
    "R": ("######.", "#######", "##...##", "######.", "#####..", "##.###.", "##..###", "##...##"),
    "T": ("########", "########", "...##...", "...##...", "...##...", "...##...", "...##...", "...##..."),
}
# small capitals, one pixel wide, 4 x 7 (for the billboard's HOLO FISH)
SML = {
    "H": ("#..#", "#..#", "#..#", "####", "#..#", "#..#", "#..#"),
    "O": (".##.", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."),
    "L": ("#...", "#...", "#...", "#...", "#...", "#...", "####"),
    "F": ("####", "#...", "#...", "###.", "#...", "#...", "#..."),
    "I": ("###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"),
    "S": (".###", "#...", "#...", ".##.", "...#", "...#", "###."),
}


def tall(g, dup=(2, 5)):
    """A capital made two rows taller by doubling two of its rows (for TEA on the billboard)."""
    out = []
    for i, r in enumerate(g):
        out.append(r)
        if i in dup:
            out.append(r)
    return tuple(out)


def word(img, s, x, y, col, font, gap):
    for ch in s:
        g = font[ch]
        stamp(img, pix(g, {"#": col}), x, y)
        x += len(g[0]) + gap
    return x


def vletters(s, rp, gap=2):
    """English capitals one under another on a dark plate, in tubes of one colour (as art.vsign())."""
    gs = [BLK[c] for c in s]
    w = max(len(g[0]) for g in gs) + 6
    h = sum(len(g) for g in gs) + gap * (len(gs) - 1) + 6
    img = plate(w, h, rp[1])
    yy = 3
    for g in gs:
        stamp(img, pix(g, {"#": rp[3]}), (w - len(g[0])) // 2, yy)
        yy += len(g) + gap
    return img


def hletters(s, rp, gap=2):
    """... and side by side (as art.hsign())."""
    gs = [BLK[c] for c in s]
    w = sum(len(g[0]) for g in gs) + gap * (len(gs) - 1) + 6
    h = max(len(g) for g in gs) + 6
    img = plate(w, h, rp[1])
    word(img, s, 3, 3, rp[3], BLK, gap)
    return img


def game():
    """ゲーム (games), the arcade's sign: three glyphs one over the other in violet neon, 24 x 50 (7 taller than
    電玩's 24 x 43; hung at the same place, it reaches 7 lower)."""
    img = plate(24, 50, VI[1])
    stamp(img, pix(G_GE, {"#": VI[3]}), 4, 3)
    stamp(img, pix(G_CHOON_V, {"#": VI[3]}), 11, 22)
    stamp(img, pix(G_MU, {"#": VI[3]}), 5, 35)
    return img


SUSHI_LOW = (3, 26)              # where し begins in the sign (19 x 20): the same as art.NIGHT, so the patch fits


def sushi():
    """すし (sushi), in place of 夜市: two glyphs one over the other in pink neon, 25 x 49, the same size; the lower
    one (し, at SUSHI_LOW) goes out now and then under the same 21 x 22 patch."""
    img = plate(25, 49, PK[1])
    stamp(img, pix(G_SU, {"#": PK[3]}), 3, 3)
    stamp(img, pix(G_SHI_K, {"#": PK[3]}), *SUSHI_LOW)
    return img


def hotel():
    """HOTEL in jade, one letter under another, 14 x 54 (旅店 was 22 x 42)."""
    return vletters("HOTEL", JD)


def net():
    """ネット (internet) in violet, upright, 20 x 46 (網咖 was 21 x 40)."""
    return art.vsign((G_NE, G_TSU_S, G_TO), VI)


def dental():
    """DENTAL in cyan, one letter under another, 14 x 64 (牙科 was 22 x 42)."""
    return vletters("DENTAL", CY)


def repair():
    """REPAIR in cyan, across, 47 x 14 (修理 was 40 x 22). The scene's stutter patch covers the I: REPAIR_PATCH."""
    return hletters("REPAIR", CY, gap=1)


REPAIR_PATCH = (34, 3, 2, 8)     # x, y, w, h of the I in repair(): the stutter puts it out (REPA R), as neon does


def bath(f):
    """ゆ (hot water: a bathhouse) in place of 當: the glyph in pink in the same ring of violet neon, 28 x 30, the
    same frames (0 all dark, 1 the ring, 2 the ring and the glyph)."""
    w, h = 28, 30
    x, y = grid(w, h)
    img = blank(w, h)
    r = np.hypot(x - 14, y - 16)
    put(img, r <= 13.7, PLATE)
    put(img, (r <= 13.7) & (r > 12.3), VI[3] if f else VI[1])
    put(img, (r <= 12.3) & (r > 11.5), VI[1] if f else PLATE)
    stamp(img, pix(G_YU_K, {"#": PK[3] if f == 2 else PK[1]}), 7, 9)
    box(img, 13, 0, 15, 3, MT[3])
    return img


def _restore(img, x0, y0, x1, y1):
    """Put the billboard's empty screen back over a rectangle (to take a picture's old lettering off)."""
    case = art.bb_case()
    img[y0:y1, x0:x1] = case[y0:y1, x0:x1]


def board_ramen():
    """The billboard's first picture: the bowl as before; ラー over メン in cyan (11 x 11 each) where 麵 was, 24H under
    it as before (two pixels further from the frame than in the first sketch)."""
    img = art.billboard()
    _restore(img, 57, 5, 83, 45)
    for g, (gx, gy) in ((G_RA, (57, 6)), (G_CHOON_H, (70, 6)), (G_ME, (57, 19)), (G_N, (70, 19))):
        stamp(img, pix(g, {"#": CY[4]}), gx, gy)
    stamp(img, pix(("###.#.#.#.#", "..#.#.#.#.#", "###.###.###", "#.....#.#.#", "###...#.#.#"), {"#": PK[4]}), 63, 34)
    return img


def board_tea():
    """The second picture: the cup as before; TEA in jade (capitals ten high) where 茶 was; NEW under it."""
    img = art.billboard_tea()
    _restore(img, 57, 5, 83, 31)
    word(img, "TEA", 57, 13, JD[3], {k: tall(v) for k, v in BLK.items()}, 1)        # (2 px in from the frame)
    return img


def board_fish():
    """The third picture: the koi in lines of light as before; HOLO over FISH in pink where 投影魚 was."""
    img = art.billboard_fish()
    _restore(img, 60, 5, 83, 45)
    word(img, "HOLO", 63, 14, PK[4], SML, 1)
    word(img, "FISH", 63, 25, PK[4], SML, 1)
    return img


# ------------------------------------------------------------------ the road marking
# 止まれ (stop) for the road: Yu Gothic Bold drawn large, averaged down to 15 x 24 a glyph and cut, then mended by hand;
# three glyphs across, 49 x 24 with a gap of 2 between them
G_TOMARE = ('.......##..............###...........##..........', '.......##..............###...........###.........', '.......##..............###...........###.........', '.......##..............###...........###.........', '.......##.........#############......##....#.....', '.......##.........#############......###..###....', '..###..##.........############.......###.#####...', '..###..##..............###.........###########...', '..###..##..............###........########..##...', '...##..#######.........###........#######...##...', '...##..#######....#############......####...##...', '...##..#######....#############......###....##...', '...##..##.........############.......###....##...', '...##..##..............###..........###.....##...', '...##..##..............###..........###.....##...', '...##..##..............###.........####....###...', '...##..##..........#######.........####....###...', '...##..##.........##########......#####....##...#', '...##..##........#############....##.##....###.##', '...##..##........###....#######...##.##....######', '..###..##........##....###.#####...#.##.....####.', '###############..#########...###.....##.....####.', '###############...#######.....#......##..........', '###############....#####.............##..........')


def road_text(img, rows_, x0, y0, seed=8):
    """Rows of '#' in worn road paint (as art.road_marking() paints 慢)."""
    m = pix(rows_, {"#": (255, 255, 255)})[..., 3] > 0
    h, w = m.shape
    rnd = np.random.default_rng(seed)
    wear = rnd.random(m.shape)
    x, y = grid(w, h)
    worn = wear < .16 + .22 * (art.hash2(np.floor(x / 4), np.floor(y / 2), 4.) > .7)
    sub = img[y0:y0 + h, x0:x0 + w]
    sub[m & ~worn, :3] = (112, 106, 124)
    sub[m & worn & (wear > .08), :3] = (68, 62, 80)


def show(name, frames, zoom=8, bg=(30, 19, 28), path=None):
    """Frames side by side, enlarged, over a dark ground: for looking at a sprite on its own."""
    from PIL import Image
    h = max(f.shape[0] for f in frames)
    w = sum(f.shape[1] + 2 for f in frames)
    out = np.zeros((h, w, 3), np.float32) + bg
    x = 0
    for fr in frames:
        a = fr[..., 3:4] / 255.
        out[:fr.shape[0], x:x + fr.shape[1]] = fr[..., :3] * a + out[:fr.shape[0], x:x + fr.shape[1]] * (1 - a)
        x += fr.shape[1] + 2
    im = Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((w * zoom, h * zoom), Image.NEAREST)
    im.save(path or f"{name}.png")


if __name__ == "__main__":
    import pathlib
    out = pathlib.Path(__file__).parent / "work-round8" / "stageB"
    out.mkdir(parents=True, exist_ok=True)
    show("pair", [pair(f) for f in range(7)], path=out / "rb-pair.png")
    show("buyer", [buyer(f) for f in range(7)], path=out / "rb-buyer.png")
    show("window", [window_bot(f) for f in range(8)], path=out / "rb-window.png")
    show("signs", [game(), net(), sushi()], zoom=6, path=out / "rb-signs.png")
