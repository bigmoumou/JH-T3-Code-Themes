# -*- coding: utf-8 -*-
"""Procedural pixel art for the Corsair Cove theme (a night sea of pirates).

Every sprite is painted per art pixel (no anti-aliasing): a silhouette, a light value, a tone ramp, then a dark
lower edge and a lit upper edge. It is night: what gives no light is painted in dark, cool tones (lit only by the
moon); what stands near a flame is repainted in a warm ramp, in two clean bands, so that fire light shows on wood,
canvas and stone. The three heroes have painters of their own, drawn in more detail: the pirates' carrack, the port
and the skull island. build() returns two sheets:
  crisp - sprites shown pixel for pixel (nearest neighbour)
  soft  - tiny images that are stretched smoothly, which reads as blur or as light: a thin cloud, fog, the haze on the
          horizon, a far shore, the ghost ship and the discs of light
(The sky and the sea themselves are painted smooth in paint.py.)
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


# cold: lit by the moon only.  ...w: the same material next to a flame.
R = {
    "wood": ramp("#090b14 #141826 #242334 #3b3240 #5c474c"),
    "woodw": ramp("#3c1c12 #6c3416 #9c541e #cc7e2e #f2ae4e"),
    "crim": ramp("#140914 #26101e #3e1828 #5c2434 #7e3846"),
    "crimw": ramp("#4c1414 #7c2018 #aa3420 #d04c28 #ee7036"),
    "canvas": ramp("#162238 #273a58 #415b80 #6b8bb0 #a8c4e0"),
    "canvasw": ramp("#6e5244 #9a7450 #c49a62 #e6c07e #fbe0a2"),
    "stone": ramp("#080d1a #111a2c #1d2b44 #2e4160 #496284"),
    "stonew": ramp("#44261a #72401f #a05e28 #cc8638 #eeb052"),
    "rock": ramp("#060a14 #0e1624 #192538 #29384c #3f5064"),
    "fire": ramp("#5c1810 #a83818 #e8741e #ffbe44 #fff4c2"),
    "gold": ramp("#3d260c #784d14 #bd8420 #f2c444 #fff7b8"),
    "iron": ramp("#05070e #0c101c #161c2e"),
    "moon": ramp("#8fa6cc #b8cde8 #dceafa #f6fbff"),
    "sea": ramp("#050e1b #081526 #0b1a2e"),
}
INK = (6, 8, 16)
LEAF = ramp("#07121a #0c1c24 #142c32 #1e4044 #2c5a58")       # palm fronds by moonlight
FOAM = (150, 186, 226)
TEAL = (92, 216, 212)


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


def shift(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    xs = slice(max(dx, 0), w + min(dx, 0))
    xd = slice(max(-dx, 0), w + min(-dx, 0))
    ys = slice(max(dy, 0), h + min(dy, 0))
    yd = slice(max(-dy, 0), h + min(-dy, 0))
    out[ys, xs] = m[yd, xd]
    return out


def edges(img, dark=.5, lift=1.1, tint=(4, 8, 20), only=None):
    """Darken the lower and side outline, brighten the edge that faces up."""
    m = img[..., 3] > 0
    up = m & ~shift(m, 0, 1)                       # nothing above
    low = m & ~(shift(m, 0, -1) & shift(m, 1, 0) & shift(m, -1, 0)) & ~up
    if only is not None:
        up, low = up & only, low & only
    t = np.array(tint, np.float32)
    img[low, :3] = img[low, :3] * dark + t * (1 - dark)
    img[up, :3] = np.clip(img[up, :3] * lift, 0, 255)
    return img


def seg_dist(x, y, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    t = np.clip(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy + 1e-6), 0, 1)
    return np.hypot(x - ax - t * vx, y - ay - t * vy), t


def ell(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def tri(x, y, p, q, r):
    """Inside the triangle p q r."""
    def side(a, b):
        return (x - a[0]) * (b[1] - a[1]) - (y - a[1]) * (b[0] - a[0])
    d1, d2, d3 = side(p, q), side(q, r), side(r, p)
    return ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))


def poly(x, y, pts):
    """Inside the polygon pts (even-odd rule)."""
    inside = np.zeros(x.shape, bool)
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        if y0 == y1:
            continue
        cross = (y0 > y) != (y1 > y)
        xi = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
        inside ^= cross & (x < xi)
    return inside


def hash2(ix, iy, seed):
    v = np.sin(ix * 127.1 + iy * 311.7 + seed * 74.7) * 43758.5453
    return v - np.floor(v)


def lit(cold, warm, L, level):
    """Colour for light value L of a material: its cold ramp by moonlight, its warm ramp next to a flame (level 2),
    or half way between (level 1)."""
    n = len(cold)
    idx = np.clip((np.asarray(L, np.float32) * n).astype(int), 0, n - 1)
    c, w = cold[idx], warm[idx]
    lv = np.asarray(level)[..., None]
    return np.where(lv == 2, w, np.where(lv == 1, c * .45 + w * .55, c))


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


# ------------------------------------------------------------------ ships
# Carracks of the late Middle Ages, side on, bow to the right: the far trader, whose shape is also the ghost ship's.
# (The pirates' carrack, near, has a painter of its own: carrack() below.) A ship is described in its own frame: X
# runs from the stern to the bow, hh is the height above the waterline. What makes it a carrack: a tall sterncastle
# in steps, a low waist, a forecastle that juts out over the stem, one great main sail under a small topsail, a
# lateen on the mizzen, fenders down the side and no row of gun ports.
#   lamps: (X, hh, kind) with kind c = a cresset (an iron basket of fire on a post: bright), l = a lantern (bright,
#          small), b = a brazier on deck (dim: it lights only the wood next to it)
TRADER = dict(
    size=(62, 60), ox=3, wl=57,
    decks=((10, 21), (18, 17), (39, 8), (53, 14)),
    sheer=(2., 29, 25), stern=(8, 3.5, .07), bow=(46, 5, 13),
    beak=((47, 8), (56.5, 14.5), (57.5, 18), (50, 18.5), (48.5, 14.5)),
    tops=((29, 36, 2.5),),
    paint="stone", wale=5, fenders=(26, 32),
    windows=((6, 12, 2, 2), (9, 12, 2, 2)),
    masts=((29, 8, 55, 2), (45, 14, 34, 1), (14, 17, 38, 1)),
    sails=(
        (29, 34, 13, 9.5, 9, 3.5, 2, False),
        (29, 50, 38, 5.5, 5, 2., 1.2, False),
        (45, 29, 17, 6, 6, 2.5, 1.5, False),
    ),
    lateen=((19, 19), (6, 36), (5, 21)),
    sprit=((53, 17), (59, 23)),
    stays=((29, 55, 45, 34), (45, 34, 59, 23), (14, 38, 4, 22), (29, 34, 23, 9), (29, 34, 35, 9)),
    lamps=((3.5, 25, "l"),),
    sailramp="canvas", rim=((220, 234, 250), (150, 180, 214)), flag=(29, 55, (120, 150, 196)), trim=False,
)
REACH = {"c": (5., 12.), "l": (2.6, 6.), "b": (0., 3.2)}     # how far each kind of lamp lights the wood: fully, half


def ship(sp):
    w, h = sp["size"]
    x, y = grid(w, h)
    X = x - sp["ox"]
    hh = sp["wl"] - y
    img = blank(w, h)
    mat = np.zeros((h, w), np.int8)         # 0 nothing, 1 wood, 2 sail, 3 painted wood
    Lv = np.zeros((h, w), np.float32)

    def lay(mask, L, m):
        mat[mask] = m
        Lv[mask] = np.broadcast_to(np.asarray(L, np.float32), mask.shape)[mask]

    # ---- rigging first: it lies behind everything
    for x0, h0, x1, h1 in sp["stays"]:
        put(img, seg_dist(X, hh, x0, h0, x1, h1)[0] <= .5, INK, 175)

    # ---- masts and the bowsprit
    for mx, foot, top, th in sp["masts"]:
        m = (X >= mx - th / 2) & (X < mx + th / 2) & (hh >= foot - 2) & (hh <= top)
        lay(m, np.where(X < mx, .7, .42), 1)
    (bx0, bh0), (bx1, bh1) = sp["sprit"]
    lay(seg_dist(X, hh, bx0, bh0, bx1, bh1)[0] <= .8, .5, 1)

    # ---- sails, from the top down so that a lower sail hides the foot of the one above. They belly forward: both
    # sides lean toward the bow in the middle of their height, and the foot rises in the middle of its width
    glow = np.zeros((h, w), np.int8)
    for mx, yard, foot, aft, fwd, bulge, sag, deck in sorted(sp["sails"], key=lambda s: -s[1]):
        t = (yard - hh) / (yard - foot)                       # 0 at the yard, 1 at the foot
        tt = np.clip(t, 0, 1)
        lean = bulge * np.sin(np.pi * tt ** .85)
        xl = mx - aft * (.84 + .16 * tt) + lean * .42
        xr = mx + fwd * (.84 + .16 * tt) + lean
        u = np.clip((X - xl) / np.maximum(xr - xl, 1), 0, 1)
        edge = foot + sag * np.sin(np.pi * u)
        m = (t >= 0) & (X >= xl) & (X <= xr) & (hh >= edge)
        L = .22 + .5 * np.sin(np.pi * np.clip(u * .85 + .2, 0, 1)) ** 1.5 + .1 * (t < .14) - .1 * (t > .8)
        L = L - .12 * (np.floor(X - xl + .5) % 5 == 0)       # seams
        lay(m, np.clip(L, .05, .99), 2)
        if deck:                                             # the foot catches the fire light from the deck
            glow[m & (hh < edge + 4.5)] = 1
            glow[m & (hh < edge + 2.2)] = 2
        yd = (np.abs(hh - yard - .5) <= .5) & (X >= mx - aft - 2) & (X <= mx + fwd + 2)
        lay(yd, .3, 1)
    # the lateen on the mizzen: a triangle under a slanting yard
    (ax, ah), (px, ph), (cx, ch) = sp["lateen"]
    m = tri(X, hh, (ax, ah), (px, ph), (cx, ch))
    d, s = seg_dist(X, hh, ax, ah, px, ph)
    lay(m, np.clip(.62 - .05 * d + .1 * (s > .6), .12, .9) - .12 * (np.floor(d + .5) % 5 == 4), 2)
    lay(seg_dist(X, hh, ax + (ax - px) * .12, ah + (ah - ph) * .12, px, ph)[0] <= .6, .3, 1)

    # ---- the hull
    sa, smid, shalf = sp["sheer"]
    sheer = sa * ((X - smid) / shalf) ** 2
    top = np.zeros_like(X)
    for xe, dh in reversed(sp["decks"]):
        top = np.where(X < xe, dh, top)
    top = top + sheer
    sx, counter, rake = sp["stern"]
    bx, reach, bhh = sp["bow"]
    q = np.clip((hh - 2) / 12, 0, 1)
    stern = sx - counter * q * q * (3 - 2 * q) - rake * hh        # the counter sweeps aft above the water
    bow = bx + reach * np.clip(hh / bhh, 0, 1.3) ** .8
    hull = (X >= stern) & (X <= bow) & (hh <= top) & (hh > -2)
    plank = hh - sheer * np.clip(hh / 12, 0, 1)
    L = .3 + .4 * np.clip(hh / 24, 0, 1) - .16 * (np.floor(plank) % 3 == 0) + .1 * (X < stern + 2.5)
    lay(hull, np.clip(L, .05, .9), 1)
    lay(hull & ((np.abs(plank - sp["wale"]) <= .6) | (np.abs(plank - sp["wale"] - 4) <= .6)), .84, 1)
    waist = (X >= sp["decks"][-3][0]) & (X < sp["decks"][-2][0])
    castles = hull & (plank > sp["wale"] + 5.2) & (hh < top - 1) & ~waist
    lay(castles, np.clip(.46 + .3 * np.clip((hh - sp["wale"]) / 16, 0, 1) - .14 * (np.floor(plank) % 3 == 0), .1, .9), 3)
    for fx in sp["fenders"]:                                     # fenders: upright timbers down the side
        lay(hull & (np.abs(X - fx) <= .5) & (hh > 2) & (hh < top - 2), .62, 1)
    lay(hull & (np.abs(hh - top + 1.) <= .5), .8, 1)             # the rail
    lay(poly(X, hh, sp["beak"]) & ~hull, .56, 3)                 # the forecastle's point, out over the stem
    for tx, th_, tw in sp["tops"]:                               # the tops: a round basket on the mast
        lay((np.abs(X - tx) <= tw - (hh < th_ - 2) * 1.) & (hh >= th_ - 3) & (hh < th_), .5, 1)

    # ---- fire light: wood, paint and canvas near a flame or a window are repainted warm, in two bands
    level = glow.copy()
    for lx, lh, kind in sp["lamps"]:
        d = np.hypot(X - lx, (hh - lh) * 1.1)
        r2, r1 = REACH[kind]
        near = np.where(d <= r2, 2, np.where(d <= r1, 1, 0))
        near = np.where(mat == 2, (d <= r1 * .55) * 1, near)                         # canvas takes less of it
        level = np.maximum(level, near.astype(np.int8))
    for wx, wh, ww, wv in sp["windows"]:
        d = np.hypot(X - wx - ww / 2, hh - wh - wv / 2)
        level = np.maximum(level, np.where(d <= 1.9, 2, np.where(d <= 3.6, 1, 0)).astype(np.int8))
    sr = sp["sailramp"]
    for m_, cold, warm in ((1, R["wood"], R["woodw"]), (2, R[sr], R[sr + "w"]), (3, R[sp["paint"]], R[sp["paint"] + "w"])):
        sel = mat == m_
        img[sel, :3] = lit(cold, warm, Lv, level)[sel]
        img[sel, 3] = 255
    img = edges(img, dark=.6, lift=1.16, only=mat > 0)

    # ---- a thin rim of moonlight along the top and the aft edge of every sail
    sail = mat == 2
    upper = sail & ~shift(sail, 0, 1) & (level == 0)
    img[upper, :3] = sp["rim"][0]
    img[sail & ~shift(sail, 1, 0) & ~upper & (level == 0), :3] = sp["rim"][1]
    if sp["trim"]:                                               # a gilded line under the rail of the sterncastle
        put(img, hull & (np.abs(hh - top + 2.5) <= .5) & (X < sp["decks"][2][0]), R["gold"][2])

    # ---- under the water the hull shows faintly; a line of foam where it meets the water, thicker at the bow
    put(img, hull & (hh < 0), R["wood"][0], 120)
    foam = hull & (hh > -1) & (hh < 0) & ((hash2(np.floor(X / 2), 3, 5) > .45) | (X > bx - 5))
    put(img, foam, FOAM, 175)
    put(img, (hh > -1) & (hh < 0) & (X > bow) & (X < bow + 3), FOAM, 120)

    # ---- lit windows, flames
    for wx, wh, ww, wv in sp["windows"]:
        m = (X >= wx) & (X < wx + ww) & (hh >= wh) & (hh < wh + wv)
        put(img, m, R["fire"][3])
        put(img, m & (hh >= wh + wv - 1) & (X < wx + 1), R["fire"][4])
    for lx, lh, kind in sp["lamps"]:
        box = (np.abs(X - lx) <= 1)
        if kind == "c":
            put(img, (np.abs(X - lx + .5) <= .5) & (hh < lh - 1.5) & (hh > lh - 5), INK)
            put(img, box & (np.abs(hh - lh) <= 1.5), R["fire"][3])
            put(img, box & (hh < lh - .5) & (hh >= lh - 1.5), R["fire"][2])
            put(img, box & (hh > lh + .5) & (hh <= lh + 1.5) & (X < lx), R["fire"][4])
        elif kind == "l":
            put(img, box & (np.abs(hh - lh) <= 1), R["fire"][3])
            put(img, box & (hh > lh) & (hh <= lh + 1) & (X < lx), R["fire"][4])
        else:
            put(img, box & (np.abs(hh - lh) <= 1), R["fire"][2])
            put(img, box & (hh > lh) & (hh <= lh + 1) & (X < lx), R["fire"][3])
    if sp["flag"]:
        fx, fh, col = sp["flag"]
        put(img, (X >= fx - 6) & (X < fx - 1) & (hh > fh - 3) & (hh <= fh), col)
    return img


# ------------------------------------------------------------------ the pirates' carrack, near
# Drawn on its own, larger and in more detail than the generic ship() above (which still paints the far trader and
# the ghost). Side on, bow to the right; X from the sprite's left edge, hh the height above the waterline. The moon is
# high at the upper left, so upper and aft edges catch a cold rim; the fires on board warm what is near them.
CARRACK = dict(
    w=170, h=158, wl=148,
    main=(76, 144), fore=(118, 116), mizzen=(40, 116),          # masts: X, height of the masthead
    cressets=((9, 76), (33, 66), (141, 58)),                     # iron baskets of fire: X, hh of the flame's foot
    braziers=((63, 36), (98, 36)),                               # dim fires on the deck of the waist
    lantern=(4, 82),                                             # the great stern lantern: X, hh of its bracket
    toplamp=(76, 116),                                           # the lantern at the main top
    windows=((12, 50), (18, 50), (24, 50), (11, 60), (17, 60), (23, 60)),   # lit windows: x, hh of the sill
    gun=(158, 52), flag=(76, 144), bow=(153, 50),                # the gun's muzzle, the masthead, the green light
)


def carrack(f=1):
    """The pirates' carrack, in frame f of three (its sails breathe: they fill a little more in each, f = 1 is how
    they stand on average): a high sterncastle in two steps with mullioned lit windows and a great lantern, a low
    waist, a forecastle that juts out over the stem; three masts with tops and yards, shrouds with ratlines; dark
    red sails that belly, with folds, a cold rim where the moon strikes and warm light from below where fire burns;
    iron fire baskets on the castles, braziers in the waist, a gun on the forecastle, a few men, an anchor at the
    bow. Below the waterline its dark shape on the water, broken by the swell. (The flames' moving light, their
    reflections, the flag, the gun's flash and the green light are added in the scene.)"""
    cv = CARRACK
    w, h, wl = cv["w"], cv["h"], cv["wl"]
    x, y = grid(w, h)
    X, hh = x, wl - y
    img = blank(w, h)
    rim, rim2 = np.array((112, 132, 170.)), np.array((74, 88, 128.))
    sheer = 5.5 * ((X - 82) / 66.) ** 2

    # ---- warm light: distance to the nearest fire, in two bands (2 = in its light, 1 = at its edge)
    level = np.zeros((h, w), np.int8)
    fires = [(fx, fh + 2, 6., 14.) for fx, fh in cv["cressets"]] + [(fx, fh + 1, 3.5, 9.) for fx, fh in cv["braziers"]]
    fires += [(cv["lantern"][0] + 1, cv["lantern"][1] - 3, 5., 11.)] + [(wx + 1.5, wh + 2, 3., 5.5) for wx, wh in cv["windows"]]
    for fx, fh, r2, r1 in fires:
        d = np.hypot(X - fx, (hh - fh) * 1.15)
        level = np.maximum(level, np.where(d <= r2, 2, np.where(d <= r1, 1, 0)).astype(np.int8))

    def shade(mask, L, cold, warm, lv=None):
        lv = level if lv is None else lv
        img[mask, :3] = lit(cold, warm, np.clip(L, .02, .98), lv)[mask]
        img[mask, 3] = 255

    def line(ax, ah, bx, bh, wd=.5):
        return seg_dist(X, hh, ax, ah, bx, bh)[0] <= wd

    # ---- stays, behind everything
    mx, mtop = cv["main"]
    fx_, ftop = cv["fore"]
    zx, ztop = cv["mizzen"]
    for a in ((mx, mtop - 2, fx_, ftop - 6), (fx_, ftop - 2, 163, 60), (mx, 118, 150, 56), (zx, ztop - 2, mx, 112),
              (mx, mtop - 4, 20, 76), (zx, ztop - 4, 4, 74)):
        put(img, line(*a), INK, 150)

    # ---- masts, with a lit aft side
    for mxx, top, th in ((mx, mtop, 3), (fx_, ftop, 3), (zx, ztop, 2)):
        thin = np.where(hh > top - 34, th - 1, th)
        m = (X >= mxx - thin / 2) & (X < mxx + thin / 2) & (hh <= top) & (hh > 20)
        shade(m, np.where(X < mxx - thin / 2 + 1, .72, .4), R["wood"], R["woodw"])
    # (the bowsprit, up and forward from the forecastle)
    shade(line(140, 50, 166, 64, .8), np.where(hh > 50 + (X - 140) * .54, .7, .4), R["wood"], R["woodw"])

    # ---- square sails: from the top down, so a lower sail hides the foot of the one above. Each bellies toward us
    # and forward: its sides bow out, its foot rises in the middle. Lit from the upper left; folds run down it
    sails_mask = np.zeros((h, w), bool)

    fill = (.7, 1., 1.3)[f]

    def square(cx, yard, foot, half, belly, glow):
        t = np.clip((yard - hh) / (yard - foot), 0, 1)
        bow_ = belly * fill * np.sin(np.pi * t ** .9)
        xl, xr = cx - half - bow_ * .5, cx + half + bow_
        u = (X - xl) / np.maximum(xr - xl, 1)
        edge = foot + 3.2 * fill * np.sin(np.pi * np.clip(u, 0, 1))
        m = (hh <= yard - 1) & (hh >= edge) & (X >= xl) & (X <= xr)
        # a bellied cloth: the half toward the moon is lit, the far half falls into shade; folds hang from the yard
        uc = np.clip(u, 0, 1)
        # the swell of the cloth: brightest where it turns to the moon (a third in from the lit side), into shade
        # beyond its crown; brighter where it bellies most, half way down
        L = .3 + .46 * np.exp(-((uc - .3) / .3) ** 2) * (.7 + .3 * np.sin(np.pi * t)) - .16 * uc ** 2
        # broad folds that fan out from the ends of the yard, and fine creases under the yard where it is gathered
        fold = np.sin(2 * np.pi * (uc * 3.3 + .35 * t * (uc - .5)) + .6 + .5 * (fill - 1))
        L = L + .09 * fold * (.3 + .7 * t) - .1 * (yard - hh < 2.2) + .06 * ((yard - hh < 4) & (np.floor(X) % 2 == 0))
        L = L - .08 * (t > .88)
        lv = level.copy()
        if glow:                                    # fire light from the deck on its foot
            lv = np.maximum(lv, np.where(hh < edge + 3, 2, np.where(hh < edge + 7, 1, 0)).astype(np.int8))
        shade(m, L, R["crim"], R["crimw"], lv)
        sails_mask[m] = True
        top_ = m & ~shift(m, 0, 1) & (lv == 0)
        put(img, top_, rim)
        put(img, m & ~shift(m, 1, 0) & ~top_ & (lv == 0) & (u < .5), rim2)
        put(img, m & ~shift(m, -1, 0) & (u > .5), R["crim"][0])                # the far edge in shade
        # the yard over it
        yd = (np.abs(hh - yard) <= .5) & (X >= cx - half - 3) & (X <= cx + half + 3)
        shade(yd, np.where(X < cx, .62, .38), R["wood"], R["woodw"])
        return m
    square(mx + 2, mtop - 10, mtop - 34, 12, 2.5, False)            # main topsail
    square(mx + 1, mtop - 38, 50, 22, 5., True)                      # main course
    square(fx_ + 1, ftop - 8, ftop - 27, 9, 2., False)              # fore topsail
    square(fx_ + 1, ftop - 30, 58, 15, 4., True)                     # fore course

    # the lateen on the mizzen: a triangle under a slanting yard, its low end forward
    tack, peak, clew = (58, 68), (20, 124), (21, 76)
    m = tri(X, hh, tack, peak, clew)
    d, sl = seg_dist(X, hh, *tack, *peak)
    L = .64 - .045 * d + .08 * np.sin(d * 1.1 + sl * 5 + 2 * (fill - 1)) - .1 * (np.floor(d + .5) % 5 == 4)
    shade(m, L, R["crim"], R["crimw"])
    sails_mask |= m
    put(img, m & ~shift(m, 0, 1) & (level == 0), rim)
    shade(line(tack[0] + 4, tack[1] - 4.5, peak[0] - 2, peak[1] + 2, .6), .55, R["wood"], R["woodw"])

    # ---- tops: round baskets on the masts, with a rail
    for txx, th_, tw in ((mx, 114, 6), (fx_, 92, 4)):
        m = (np.abs(X - txx) <= tw - (hh < th_ - 2) * 1.) & (hh >= th_ - 3) & (hh < th_)
        shade(m, np.where(hh >= th_ - 1, .76, .42) - .12 * (np.floor(X) % 2 == 0), R["wood"], R["woodw"])

    # ---- the hull. Its rail rises in steps toward the stern (the quarterdeck, then the poop over the stern) and to
    # the forecastle; the sheer curves up toward both ends. Below the castles it is planked, strake on strake, each
    # lit along its upper edge (the hull is round and the moon is high), darker toward the water
    q = np.clip((hh - 2) / 14, 0, 1)
    stern = 21 - 6 * q * q * (3 - 2 * q) - .15 * np.clip(hh, 0, None)       # the counter sweeps aft above the water
    stem = 127 + 15 * np.clip(hh / 30, 0, 1.25) ** .8
    waist = 33 + sheer
    top = np.where(X < 27, 64 + (27 - X) * .25, np.where(X < 51, 55 + (51 - X) * .05, waist))
    top = np.where((X >= 51) & (X < 54), np.maximum(waist, 55 - (X - 51) * 7), top)       # the quarterdeck's front
    top = np.where(X >= 104, np.minimum(48 + (X - 104) * .05, waist + (X - 103) * 5), top)  # the forecastle
    hull = (X >= stern) & (X <= stem) & (hh <= top) & (hh > -2)
    plank = hh - sheer * np.clip(hh / 14, 0, 1)
    strake = np.floor(plank / 3)
    edge_ = (plank / 3 - strake) > .66                                        # the upper row of each strake
    L = .3 + .36 * np.clip(hh / 34, 0, 1) + .06 * (strake % 2) + .16 * edge_ + .12 * (X < stern + 2.5) - .1 * (X > stem - 3)
    shade(hull, L, R["wood"], R["woodw"])
    # two wales, heavy timbers along the sheer, lit along their top, and short fenders between them
    for wh in (9, 18.5):
        shade(hull & (np.abs(plank - wh) <= 1.1), np.where(plank > wh + .2, .95, .7), R["wood"], R["woodw"])
        shade(hull & (np.abs(plank - wh + 1.6) <= .5), .08, R["wood"], R["woodw"])     # its shadow on the planks
    for fxx in range(32, 126, 8):
        shade(hull & (np.abs(X - fxx) <= .5) & (plank > 10.2) & (plank < 17.4), .62, R["wood"], R["woodw"])
    # the castles: a band of painted red under each rail between gilded lines, dark timber below with posts
    ends = (X < 54) | (X >= 104)
    castle = hull & ends & (plank > 20)
    edge2 = (hh / 3 - np.floor(hh / 3)) > .66                               # (the castles are planked straight)
    shade(castle, .46 + .2 * edge2 + .1 * (X < stern + 2.5), R["wood"], R["woodw"])
    shade(castle & ((np.floor(X) - 2) % 8 < 1) & (hh < top - 5), .56, R["wood"], R["woodw"])
    band = hull & ends & (hh < top - 1) & (hh >= top - 6)
    shade(band, .5 + .22 * (hh > top - 3) - .2 * ((np.floor(X) - 2) % 8 < 1), R["crim"], R["crimw"])
    put(img, hull & ends & ((np.abs(hh - top + 1.5) <= .5) | (np.abs(hh - top + 6.5) <= .5)) & (level == 0), R["gold"][1])
    put(img, hull & ends & ((np.abs(hh - top + 1.5) <= .5) | (np.abs(hh - top + 6.5) <= .5)) & (level > 0), R["gold"][3])
    # open rails along every deck: a cap rail on posts, the sky through the gaps
    for x0, x1 in ((0, 27), (27, 51), (54, 104), (104, 152)):
        r = (X >= x0) & (X < x1) & (X >= stern) & (X <= stem + 1) & (hh > top) & (hh <= top + 3)
        posts = r & ((np.floor(X) % 3 == 0) | (hh > top + 2))
        shade(posts, np.where(hh > top + 2, .8, .5), R["wood"], R["woodw"])
    # pavises: a row of painted shields hung along the rail of the waist, red and gold by turns, lit from above
    sx_ = np.floor((X - 56) / 6)
    shield = (X >= 56) & (X < 102) & ((X - 56) % 6 < 4.5) & (hh > waist - 3) & (hh <= waist + 2.5)
    shield &= ~(((X - 56) % 6 < 1) | ((X - 56) % 6 >= 3.5)) | (hh > waist - 2)
    shade(shield & (sx_ % 2 == 0), .62 - .3 * (hh < waist - 1), R["crim"], R["crimw"])
    shade(shield & (sx_ % 2 == 1), .55 - .3 * (hh < waist - 1), R["gold"][:4] * .8, R["gold"])
    put(img, shield & ~shift(shield, 0, 1) & (level == 0), rim)
    # the forecastle juts out over the stem
    fc = poly(X, hh, ((126, 36), (152, 43), (153, 51), (124, 51)))
    shade(fc & ~hull, np.where(hh > 49, .7, .3 + .14 * (np.floor(hh) % 3 == 2)), R["wood"], R["woodw"])
    put(img, fc & ~hull & (hh > 44) & (hh <= 48), R["crim"][3])
    put(img, fc & ~hull & (np.abs(hh - 43.5) <= .5), R["gold"][1])
    # the cold rim of the moon along the top of everything wooden
    solid = img[..., 3] > 0
    wood_top = solid & ~shift(solid, 0, 1) & (level == 0) & (hh < 100)
    img[wood_top, :3] = np.clip(img[wood_top, :3] * .6 + rim * .5, 0, 255)

    # ---- windows of the sterncastle: mullioned, lit from within
    for wx, wh in cv["windows"]:
        m = (X >= wx) & (X < wx + 4) & (hh >= wh) & (hh < wh + 5)
        put(img, m, R["fire"][3])
        put(img, m & (X < wx + 2) & (hh < wh + 2), R["fire"][4])
        put(img, m & ((np.floor(X) == wx + 2) | (np.floor(hh) == wh + 2)), R["woodw"][0])
        frame = (X >= wx - 1) & (X < wx + 5) & (hh >= wh - 1) & (hh < wh + 6) & ~m
        put(img, frame & (hh < wh), R["gold"][1])
    # the great lantern on its iron bracket over the stern
    lx, lh = cv["lantern"]
    put(img, line(lx + 1, lh - 9, lx + 6, lh - 15, .6) | line(lx + 1, lh - 9, lx + 1, lh, .5), R["iron"][2])
    put(img, (X >= lx - 1) & (X < lx + 4) & (hh >= lh - 8) & (hh < lh - 1), R["fire"][3])
    put(img, (X >= lx) & (X < lx + 2) & (hh >= lh - 6) & (hh < lh - 3), R["fire"][4])
    put(img, (X >= lx - 1) & (X < lx + 4) & ((np.abs(hh - (lh - 9)) < .5) | (np.abs(hh - (lh - 1.5)) < .5)), R["iron"][2])
    put(img, (np.abs(X - lx - 1.5) < .5) & (hh >= lh - .5) & (hh < lh + 1.5), R["iron"][2])

    # ---- shrouds and ratlines: thin lines from each top down to the rail, in front of the sails; faint where they
    # cross the cloth, and the rungs only where they are seen against the sky
    cloth = sails_mask
    for txx, th_, feet, base in ((mx, 112, (60, 67, 88), 33), (fx_, 90, (110, 126), 48), (zx, 100, (31, 47), 56)):
        for fx2 in feet:
            g = base + 5.5 * ((fx2 - 82) / 66.) ** 2 + 1
            ln = line(txx + (1 if fx2 > txx else -1), th_ - 3, fx2, g, .45)
            put(img, ln & ~cloth, INK, 175)
        lo, hi = min(feet), max(feet)
        for k in range(int(base + 5), int(th_ - 4), 4):         # ratlines: short rungs between the shrouds
            tt = (th_ - 3 - k) / (th_ - 3 - base)
            a0, a1 = txx + (lo - txx) * tt, txx + (hi - txx) * tt
            put(img, (np.abs(hh - k - .5) <= .5) & (X > a0 + 1) & (X < a1 - 1) & ~cloth & (np.floor(X) % 2 == 0), INK, 120)

    # ---- fire: cressets (an iron basket on a post), braziers on the deck (low and dim)
    for fxx, fh in cv["cressets"]:
        c0 = fxx + .5
        put(img, (np.abs(X - c0) <= .5) & (hh < fh) & (hh > fh - 7), R["iron"][1])                 # the post
        bk = (np.abs(X - c0) <= 1.5 + (hh - fh) * .5) & (hh >= fh) & (hh < fh + 3)                 # the iron cage
        put(img, bk, R["fire"][2])
        put(img, bk & (hh >= fh + 1) & (np.abs(X - c0) <= 1), R["fire"][3])
        put(img, bk & ((np.floor(X) - np.floor(fxx)) % 2 == 1) & (hh < fh + 2), R["iron"][1])
        put(img, bk & (hh < fh + 1), R["iron"][2])
        fl = (np.abs(X - c0 + .5 * (hh - fh - 3)) <= 1.2 - .3 * (hh - fh - 3)) & (hh >= fh + 3) & (hh < fh + 7)
        put(img, fl, R["fire"][3])                                                               # the flame (it also
        put(img, fl & (hh < fh + 5) & (np.abs(X - c0) <= .5), R["fire"][4])                      # moves, in the scene)
    for fxx, fh in cv["braziers"]:
        put(img, (np.abs(X - fxx - .5) <= 1.5) & (hh >= fh - 1) & (hh < fh + 1), R["fire"][1])
        put(img, (np.abs(X - fxx - .5) <= .5) & (hh >= fh) & (hh < fh + 2), R["fire"][3])
    # the lantern at the main top
    tx, th2 = cv["toplamp"]
    put(img, (X >= tx + 2) & (X < tx + 4) & (hh >= th2) & (hh < th2 + 3), R["fire"][3])
    put(img, (X >= tx + 2) & (X < tx + 3) & (hh >= th2 + 1) & (hh < th2 + 2), R["fire"][4])

    # ---- the gun on the forecastle, its muzzle out over the beak, and the anchor at the cathead
    gx, gh = cv["gun"]
    barrel = (X >= gx - 10) & (X < gx) & (np.abs(hh - gh) <= 1 - .3 * (X > gx - 5))
    put(img, barrel, (30, 36, 52))
    put(img, barrel & ~shift(barrel, 0, 1), (112, 130, 166))
    put(img, (X >= gx - 1) & (X < gx) & (np.abs(hh - gh) <= 1.2), (52, 60, 82))                  # the muzzle's ring
    put(img, (X >= gx - 12) & (X < gx - 7) & (hh >= gh - 3) & (hh < gh - 1), R["woodw"][1])     # its carriage
    ax_, ah = 133.5, 31
    shank = (np.abs(X - ax_) <= .5) & (hh <= ah) & (hh > ah - 12)
    stock = (np.abs(hh - ah + 1.5) <= .5) & (np.abs(X - ax_) <= 3.5)
    arms = (np.abs(hh - (ah - 12 + .35 * (X - ax_) ** 2)) <= .7) & (np.abs(X - ax_) <= 4)
    flukes = (np.abs(X - ax_) >= 3.5) & (np.abs(X - ax_) <= 4.5) & (hh > ah - 9) & (hh <= ah - 7)
    anchor = shank | stock | arms | flukes
    put(img, anchor, (34, 40, 58))
    put(img, anchor & ~shift(anchor, 0, 1), (120, 138, 176))
    put(img, shank & (np.floor(X) == np.floor(ax_)), (78, 92, 124))
    put(img, (np.abs(X - ax_) <= .5) & (hh > ah) & (hh <= ah + 3), (34, 40, 58))     # the ring and its cable

    # ---- men: small dark figures, warm on the side toward a fire
    def man(cx, foot, facing, warm_side):
        body = (np.abs(X - cx - .5) <= 1.) & (hh >= foot) & (hh < foot + 4)
        head = (np.abs(X - cx - .5 - .5 * facing) <= .5) & (hh >= foot + 4) & (hh < foot + 6)
        fig = body | head
        put(img, fig, (14, 14, 22))
        put(img, fig & ~shift(fig, 0, 1), (90, 104, 140))                   # the moon on head and shoulders
        side = fig & (np.floor(X) == (np.floor(cx) + 1 if warm_side > 0 else np.floor(cx)))
        put(img, side & ~(fig & ~shift(fig, 0, 1)), R["woodw"][2])
        put(img, head & (np.floor(hh) == foot + 5), (52, 34, 32))
    man(gx - 14, gh + 1, 1, -1)                     # at the gun
    man(44, 57 + 1, 1, -1)                          # at the helm, on the quarterdeck
    man(mx + 3, 114, -1, 1)                         # the lookout in the main top
    man(92, 34 + 1, -1, 1)                          # in the waist, by the brazier

    # ---- under the waterline: the hull's dark shape on the water, broken by the swell; a line of foam
    for k in range(1, h - wl):
        row = np.floor(y) == wl + k
        mirror = (X >= 21 - 3 + k * .4) & (X <= 142 - k * 1.6)
        keep = hash2(np.floor(X / 3), k, 12) > .2 + k * .06
        put(img, row & mirror & keep, (4, 8, 16), 175 if k < 4 else 120 if k < 7 else 70)
    foam = (np.floor(y) == wl) & (X >= stern) & (X <= stem + 2) & ((hash2(np.floor(X / 2 + hash2(np.floor(X / 7), 1, 2) * 3), 3, 5) > .5) | (X > stem - 8))
    put(img, foam, FOAM, 175)
    put(img, (np.floor(y) == wl) & (X > stem + 2) & (X < stem + 7), FOAM, 120)
    put(img, (np.floor(y) == wl - 1) & (X > stem - 4) & (X < stem + 1), FOAM, 120)
    return img


# ------------------------------------------------------------------ flames, a flag, light on the water
def flames(w, h, nfr, tongues):
    """Tongues of flame that lean and change height from frame to frame. tongues: (x, heights by frame, half width)."""
    x, y = grid(w, h)
    g = h - .5
    frames = []
    for f in range(nfr):
        img = blank(w, h)
        lean = (-1.5, .3, 1.4)[f] * w / 16
        d = np.full(x.shape, 9., np.float32)
        tl = np.zeros(x.shape, np.float32)
        for bx, hts, hw in tongues:
            t = (g - y) / hts[f]                           # 0 at the foot of the flame, 1 at its tip
            prof = hw * np.sqrt(np.clip(1 - t, 0, 1)) * np.clip(t * 5 + .45, 0, 1)
            dd = np.where((t >= 0) & (t <= 1), np.abs(x - bx - lean * t * t) / np.maximum(prof, .01), 9.)
            tl = np.where(dd < d, t, tl)
            d = np.minimum(d, dd)
        paint(img, d <= 1, np.clip(1.04 - .62 * d - .34 * tl, .22, .99), R["fire"])
        frames.append(img)
    return frames


def flag(w, h, nfr):
    """A black flag streaming to the right, a wave running along it; a pale skull in the middle."""
    x, y = grid(w, h)
    cloth = ramp("#08080e #100f1a #1b1926 #2a2636")
    frames = []
    for f in range(nfr):
        img = blank(w, h)
        ph = 2 * np.pi * (x / 9 - f / 3)
        yy = y - 1.5 - np.round(1.3 * np.sin(ph) * np.clip(x / w * 1.5, 0, 1))
        m = (yy >= 0) & (yy < h - 3) & ~((x > w - 2.5) & (np.abs(yy - (h - 3) / 2) < 1))      # a swallow tail
        paint(img, m, np.clip(.5 + .34 * np.cos(ph), .05, .95), cloth)
        skull = ((np.abs(x - 4.5) <= 1) & (yy >= 1) & (yy < 3)) | ((np.abs(x - 4.5) <= .5) & (yy >= 3) & (yy < 4))
        put(img, m & skull, (206, 212, 230))
        frames.append(img)
    return frames


def reflect(w, h, nfr):
    """A flame's light on the water: broken warm dashes, short, with dark water between most rows, shorter and fainter
    with depth; each frame breaks them anew."""
    x, y = grid(w, h)
    row = np.floor(y)
    k = row / h
    frames = []
    for f in range(nfr):
        img = blank(w, h)
        half = (w / 2 - .5) * (1 - .45 * k) * (.2 + .6 * hash2(row, f, 3))
        cx = w / 2 + (hash2(row, f, 8) - .5) * 3.
        on = (hash2(row, f + 4, 1) > .25 + .4 * k) & (np.abs(x - cx) <= half) & ((row % 2 == 0) | (hash2(row, f, 6) > .7))
        col = np.where(k[..., None] < .3, R["fire"][3], np.where(k[..., None] < .65, R["fire"][2], R["fire"][1]))
        img[on, :3] = col[on]
        img[on, 3] = np.where(k < .3, 175, np.where(k < .65, 120, 70))[on]
        frames.append(img)
    return frames


# ------------------------------------------------------------------ the moon and the water
def moon(d):
    """The full moon, with uneven grey seas and tiny crater rims."""
    x, y = grid(d, d)
    c = d / 2
    img = blank(d, d)
    radius = np.hypot(x - c, y - c)
    dust = hash2(x, y, 19)
    L = .92 - .17 * (radius / c) ** 2 - .23 * np.clip(((x - c) * .6 + (y - c) * .8) / c, 0, 1)
    L += .14 * (dust - .5)
    for mx, my, rx, ry in ((.36, .34, .2, .14), (.6, .3, .12, .1), (.48, .6, .2, .13), (.26, .6, .08, .08), (.7, .56, .08, .1)):
        L -= (.23 + .13 * dust) * ell(x, y, mx * d, my * d, rx * d, ry * d)
    for mx, my, r in ((.34, .61, .055), (.58, .74, .075), (.69, .43, .045)):
        L += .24 * ell(x, y, (mx - .016) * d, (my + .016) * d, r * d, r * d)
        L -= .30 * ell(x, y, mx * d, my * d, .72 * r * d, .72 * r * d)
    paint(img, radius <= c - .4, np.clip(L, .05, .99), R["moon"])
    return img


def glints(w, h, seed, count, length, cols, alphas, spread=None, wrap=False):
    """Glints of light on the water: dashes one pixel high, short at the top of the tile and longer toward its foot
    (length: the longest at the top and at the foot). spread: None scatters them over the whole width (wrap: a
    dash that runs off one side comes in at the other, so the tile can be laid in a row); a number gathers them
    round the middle (its share of the half width as one standard deviation). Each dash takes one of cols and one
    of alphas, the brighter ones more often near the top."""
    img = blank(w, h)
    rnd = random.Random(seed)
    for _ in range(count):
        t = rnd.random() ** 1.3
        yy = int(t * (h - 1))
        ln = max(1, int(round(length[0] + (length[1] - length[0]) * t * rnd.uniform(.5, 1))))
        if spread is None:
            x0 = rnd.randrange(w)
        else:
            x0 = int(round(w / 2 + rnd.gauss(0, spread * w / 2) - ln / 2))
            if x0 < 0 or x0 + ln > w:
                continue
        k = min(len(cols) - 1, int(rnd.random() ** (1 + 2 * (1 - t)) * len(cols)))
        a = alphas[min(len(alphas) - 1, int(rnd.random() * len(alphas)))]
        xs = (x0 + np.arange(ln)) % w if wrap else np.arange(x0, x0 + ln)
        img[yy, xs] = (*cols[k], a)
    return img


def sea_glints(w, h, seed, count, length, cols, alphas, crowd=1.3):
    """A sparse field of glints for the whole width of the sea: dashes one pixel high, more of them and shorter toward
    the top of the tile (farther off), gathered in patches by a slow product of sines that repeats every w pixels;
    a dash that runs off one side comes in at the other, so the tile can be laid in a row. length: the longest at
    the top and at the foot."""
    img = blank(w, h)
    rnd = random.Random(seed)
    n = 0
    while n < count:
        t = rnd.random() ** crowd
        x0 = rnd.randrange(w)
        patch = (.5 + .5 * math.sin(math.tau * (2 * x0 / w + 1.3 * t + .1))) * (.55 + .45 * math.sin(math.tau * (3 * x0 / w - 2.1 * t)))
        if rnd.random() > .15 + .85 * patch:
            continue
        n += 1
        yy = int(t * (h - 1))
        ln = max(1, int(round(length[0] + (length[1] - length[0]) * t * rnd.uniform(.4, 1))))
        k = min(len(cols) - 1, int(rnd.random() ** 1.8 * len(cols)))
        a = alphas[min(len(alphas) - 1, int(rnd.random() ** 1.5 * len(alphas)))]
        img[yy, (x0 + np.arange(ln)) % w] = (*cols[k], a)
    return img


def starfield(x0, w, h, seed=9):
    """More stars for the right half of the sky (from x0 in the column), far from the moon: many dim ones of one
    pixel crowded into the painted cloud of stars, a few bright ones with four faint points. Only where the painted
    cloud cover leaves the sky clear. (Pixels, not text: a few dozen text specks more cost a third more raster.)"""
    import paint
    img = blank(w, h)
    rnd = random.Random(seed)
    dim, bright = 0, 0
    while dim < 110:
        x, y = rnd.uniform(0, w - 1), rnd.uniform(2, h - 2)
        cl = float(paint.star_cloud(np.array([x + x0]), np.array([y]))[0])
        if rnd.random() < .08 + 3 * cl and paint.stars_ok(x + x0, y):
            col = ((84, 98, 146), (110, 126, 176), (150, 166, 214))[min(2, int(rnd.random() ** 2 * 3))]
            img[int(y), int(x)] = (*col, 255)
            dim += 1
    while bright < 14:
        x, y = rnd.randrange(3, w - 3), rnd.randrange(3, h - 3)
        if paint.stars_ok(x + x0, y):
            img[y, x] = (236, 242, 255, 255)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                img[y + dy, x + dx] = (120, 140, 196, 120)
            bright += 1
    return img


# how a glint of a glittering path looks in each of the three frames of its set: 0 not there, 1 short and pale, 2 at
# its length, 3 longer still and white. Each frame shows about as many as the next (frames 0 and 2 hold twice as
# long as frame 1, because the frames are played forward and back), so the path is equally bright at every moment
# while single glints come up, lengthen and go out
LIFE = ((3, 1, 0), (0, 1, 3), (1, 3, 1), (2, 0, 2), (0, 2, 3), (3, 2, 0))


def glitter(w, h, seed, sets, length, rows, steady=.45, spread=.45, top=3., grow=.8):
    """A light's path on the water that glitters: a steady layer of dim dashes that never changes, and `sets` sets of
    three frames of bright glints over it, each glint going through one of the lives in LIFE. Crowded, small and
    many under the light (the top of the tile), longer, wider apart and fewer toward us. length: the longest dash at
    the top and at the foot; rows: rows between dashes at the top and at the foot; steady: the share of dashes in
    the steady layer; top: the half width at the top; grow: how the width grows toward the foot (a power of t).
    Returns (steady layer, [[frame 0, 1, 2] per set])."""
    rnd = random.Random(seed)
    base = blank(w, h)
    frames = [[blank(w, h) for _ in range(3)] for _ in range(sets)]
    dim = ((96, 136, 190, 120), (125, 168, 216, 175), (150, 190, 232, 175))
    pale, white, core = (168, 200, 240), (226, 238, 255), (250, 252, 255)
    yy = 0.
    while yy < h:
        t = yy / h
        half = top + (w / 2 - top - 1) * t ** grow
        for _ in range(1 + int(2.4 * (1 - t) + rnd.random() * 1.6)):
            ln = max(1, round(1 + (length[0] - 1 + (length[1] - length[0]) * t) * rnd.uniform(.45, 1)))
            c = rnd.gauss(0, half * spread)
            if abs(c) > half:
                continue
            x0, row = int(round(w / 2 + c - ln / 2)), int(yy)
            if rnd.random() < steady:
                col = dim[min(2, int(rnd.random() ** (1.5 + 2 * t) * 3))]
                base[row, max(0, x0):max(0, min(w, x0 + ln))] = col
                continue
            img = frames[rnd.randrange(sets)]
            for f, st in enumerate(LIFE[rnd.randrange(len(LIFE))]):
                if st == 0:
                    continue
                l2 = (max(1, ln // 2), ln, ln + 1 + ln // 2)[st - 1]
                a = int(round(w / 2 + c - l2 / 2))
                img[f][row, max(0, a):max(0, min(w, a + l2))] = (*((pale, white, white)[st - 1]), 255)
                if st == 3 and l2 > 2:
                    img[f][row, int(round(w / 2 + c))] = (*core, 255)
        yy += rows[0] + (rows[1] - rows[0]) * t + rnd.random() * (1 + t)
    return base, frames


def over(base, top):
    """top laid over base (both sprites of one size; pixels are either empty or opaque enough to win)."""
    out = base.copy()
    on = top[..., 3] > 0
    out[on] = top[on]
    return out


def swell(w, h):
    """The nearest water, along the bottom edge: a swell whose crests all differ in height and spacing (three trains
    of waves of different length, added up), with a body: a sheen along each crest that is brightest on the highest
    crests and fades out in the troughs (so that no line runs along the whole tile), a lighter face under it, a dark
    body below, and foam only on the highest crests. Repeats every w pixels."""
    x, y = grid(w, h)
    xn = x / w

    def train(k, ph, pw):                                  # a train of waves: round crests that lean forward, wide troughs
        th = 2 * np.pi * (xn * k + ph)
        return (.5 + .5 * np.cos(th + .7 * np.sin(th))) ** pw
    top = 11.5 - 5.2 * train(3, .13, 1.6) - 3. * train(5, .41, 1.4) - 1.6 * train(8, .77, 1.2) - 1.2 * np.sin(2 * np.pi * (xn * 2 + .7))
    top = np.round(np.maximum(top, 2.))
    d = y - .5 - top                                       # rows below the crest
    img = blank(w, h)
    put(img, d >= 0, (6, 13, 27))
    put(img, (d >= 0) & (d < 4.5), (9, 20, 38))
    put(img, (d >= 0) & (d < 2), (15, 31, 54))
    high = np.clip((10 - top) / 6, 0, 1)                   # 1 on the highest crests, 0 in the troughs
    sheen = (d >= 0) & (d < 1) & (high > .2)
    put(img, sheen, (34, 62, 96))
    put(img, sheen & (high > .55), (66, 104, 146))
    foam = (top <= 4) & (np.sin(2 * np.pi * (11 * xn + .22)) > -.05)
    put(img, foam & (d >= 0) & (d < 1), (150, 186, 226))
    put(img, foam & (d >= 1) & (d < 2) & (hash2(np.floor(x), 2, 9) > .5), (96, 132, 172))
    return img


# ------------------------------------------------------------------ the skull island
SKULL = dict(w=158, h=78, wet=3, cx=79, eye=(13., 37.))


def skull_isle():
    """The skull island, far off in the middle of the sea: a crag of rock worn into the shape of a great skull,
    standing in the water between lower, jagged rocks. The moon is on its left: the left of the dome and of each crag
    is lit, the right falls into shade. The rock is weathered: blocks of it stand forward and back, ledges run across,
    cracks split the dome. Fires burn in the hollows of its eyes (their flames and their light are added in the scene;
    the rock round each hollow is warm); the gaps between its teeth are caves at the waterline, a dim fire deep in the
    mouth."""
    w, h, wet, cx = (SKULL[k] for k in ("w", "h", "wet", "cx"))
    ex, eg = SKULL["eye"]
    k = 1.2                                                # (sizes are those of the first skull, times k)
    x, y = grid(w, h)
    gh = h - wet - y
    img = blank(w, h)
    # ---- the crags beside it: jagged peaks falling away from the skull; their faces toward the moon (rising to
    # the right) are lit, the others in shade; a few clefts run down them
    hgt = np.zeros(w, np.float32)
    xs = np.arange(w) + .5
    for p_, ht, wd in ((-36, 31, 10), (-47, 22, 9), (-58, 15, 10), (-69, 8, 7), (-28, 18, 6),
                       (36, 33, 11), (46, 24, 8), (57, 17, 10), (70, 9, 7), (29, 20, 6)):
        hgt = np.maximum(hgt, ht * np.clip(1 - np.abs(xs - cx - p_) / wd, 0, 1) ** 1.15)
    hgt = np.round(hgt + 3.2 * (hash2(np.floor(xs / 2), 0, 5) - .5) * (hgt > 2))
    slope = np.gradient(np.convolve(hgt, np.ones(3) / 3, "same"))
    H2, S2 = hgt[None, :].repeat(h, 0), slope[None, :].repeat(h, 0)
    rocks = (gh <= H2) & (gh > -wet)
    cleft = (np.abs((x * .8 + gh * .45) % 9 - 4.5) < .5) & (hash2(np.floor((x * .8 + gh * .45) / 9), np.floor(gh / 7), 6) > .5)
    Lc = .26 + .3 * np.clip(S2 * .7, -1, 1) + .34 * (H2 - gh < 1.6) * (S2 > -.4) - .14 * cleft - .12 * (gh < 5)         + .08 * (hash2(np.floor(x / 3), np.floor(gh / 3), 7) > .7)
    paint(img, rocks, np.clip(Lc, .05, .95), R["rock"])
    # ---- the skull: a dome and a face that narrows to the jaw, round and lit from the upper left
    dome = ell(x, gh, cx, 35 * k, 25 * k, 23 * k)
    face = (np.abs(x - cx) <= (20 - 4 * np.clip((18 - gh / k) / 18., 0, 1)) * k) & (gh <= 35 * k) & (gh > -wet)
    skull = dome | face
    nx, ny = (x - cx) / (25 * k), np.clip((gh - 35 * k) / (23 * k), -.15, 1)
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    L = .32 + .52 * (-.66 * nx + .48 * ny + .34 * nz) - .12 * (gh < 16)
    # weathering: blocks of rock that stand forward (lighter on their upper left) or sit back, ledges across
    bx_, by_ = np.floor((x + 1.5 * np.floor(gh / 4)) / 4), np.floor(gh / 4)
    blk = hash2(bx_, by_, 21)
    L = L + .07 * (blk > .75) - .07 * (blk < .2)
    L = L - .07 * ((gh % 8) < 1) * (hash2(np.floor(x / 7), np.floor(gh / 8), 22) > .5)
    paint(img, skull, np.clip(L, .06, .95), R["stone"])
    img = edges(img, dark=.7, lift=1.16)
    # a cold rim where the moon strikes the upper left of the dome
    rimm = skull & ~shift(skull, 0, 1) & (x < cx + 6)
    put(img, rimm | (skull & ~shift(skull, 1, 0) & (gh > 20)), (104, 128, 168))
    dark = (3, 5, 12)
    # cracks down the dome and the cheek, dark with a lit lip on their left
    for pts in (((cx - 5, 63), (cx - 9, 55), (cx - 6, 49), (cx - 11, 42)), ((cx + 15, 59), (cx + 19, 50), (cx + 17, 44)),
                ((cx - 24, 30), (cx - 20, 23), (cx - 22, 16)), ((cx + 4, 68), (cx + 6, 62))):
        for (ax, ag), (bx, bg) in zip(pts, pts[1:]):
            c_ = skull & (seg_dist(x, gh, ax, ag, bx, bg)[0] <= .5)
            put(img, c_, R["stone"][0])
            put(img, skull & ~c_ & shift(c_, -1, 0), R["stone"][3])
    # ---- the brow overhangs the eyes: a band of shade under it; the hollows droop outward, a fire in each
    for sgn in (-1, 1):
        sx = cx + sgn * ex
        socket = ell(x, gh, sx, eg, 7.8, 7.2) | ell(x, gh, sx + sgn * 2.6, eg - 3., 6., 5.2)
        brow = skull & ~socket & ell(x, gh, sx, eg + 3, 10.5, 9.5) & (gh > eg + 4)
        img[brow, :3] = img[brow, :3] * .62
        put(img, socket, dark)
        d = np.hypot(x - sx, (gh - eg + 3.5) * 1.2)
        put(img, socket & (d < 6.4), R["fire"][0])
        put(img, socket & (d < 4.5), R["fire"][1])
        put(img, socket & (d < 2.6), R["fire"][2])
        # the fire lights the underside of the brow inside the hollow, and the rim of its lower lid
        put(img, socket & ~shift(socket, 0, 1) & (np.abs(x - sx) < 5), R["stonew"][2])
        put(img, socket & ~shift(socket, 0, 1) & (np.abs(x - sx) < 3) & shift(socket, 0, -1), R["stonew"][3])
        put(img, skull & ~socket & shift(socket, 0, -1) & (np.abs(x - sx) < 4.5), R["stonew"][1])
    # the cheekbones catch the moon
    for sgn in (-1, 1):
        put(img, skull & (np.abs(gh - 24.5) < .5) & (np.abs(x - cx - sgn * 15) < 3) & (x < cx + 20), (92, 112, 148))
    put(img, tri(x, gh, (cx, 32), (cx - 4.5, 22), (cx + 4.5, 22)), dark)                     # the nose
    put(img, tri(x, gh, (cx - 1, 30), (cx - 4, 23), (cx - 1, 23)) & (x < cx - 2.5), (24, 30, 46))
    gaps = (np.abs(x - cx) <= 19) & (gh > 1) & (gh <= 13) & ((x - cx + 20) % 6 >= 4.2)
    cave = (np.abs(x - cx) <= 5.5) & (gh > -wet) & ((gh <= 14) | (np.hypot(x - cx, gh - 14) <= 5.5))
    put(img, gaps | cave, dark)
    put(img, skull & ~gaps & ~cave & (gh > 12) & (gh <= 13) & (np.abs(x - cx) <= 19), (70, 88, 122))   # the teeth's top edge
    put(img, cave & (np.hypot(x - cx, gh - 3) < 5), R["fire"][0])                                      # a fire deep in the mouth
    put(img, cave & (np.hypot(x - cx, gh - 2) < 2.6), R["fire"][1])
    put(img, skull & ~cave & (np.abs(x - cx) <= 9) & (gh < 18) & (gh > 13) & (np.abs(x - cx) > 5.5), R["stonew"][0])
    solid = img[..., 3] > 0
    put(img, solid & (gh <= -1), R["rock"][0], 120)
    put(img, solid & (gh > -1) & (gh <= 0) & (hash2(np.floor(x / 3), 2, 6) > .45), FOAM, 120)
    return img


# ------------------------------------------------------------------ the port: a tavern, a jetty, the hoard
def chest(w=30, h=24):
    """An open treasure chest: the lid thrown back, gold heaped up in it, a few jewels."""
    x, y = grid(w, h)
    g = float(h)
    c = w / 2
    img = blank(w, h)
    lid = ell(x, y, c, g - 12, 12.5, 11) & (y < g - 10)
    inner = ell(x, y, c, g - 12, 10.5, 9.2)
    paint(img, lid, .6, R["woodw"])
    paint(img, lid & inner, np.clip(.2 + .55 * (y - (g - 21)) / 11, .1, .8), R["crimw"])        # the lining, lit from below
    strap = (np.abs(x - c + 7.5) <= 1) | (np.abs(x - c - 7.5) <= 1)
    put(img, lid & ~inner & strap, R["iron"][2])
    box = (np.abs(x - c) <= 11.5) & (y >= g - 10)
    paint(img, box, np.clip(.58 - .3 * (y - (g - 10)) / 10 - .14 * (np.floor(y) % 3 == 0), .08, .9), R["woodw"])
    put(img, box & strap, R["iron"][2])
    put(img, (np.abs(x - c) <= 2) & (y >= g - 9) & (y < g - 4), R["gold"][2])
    put(img, (np.abs(x - c) <= .5) & (y >= g - 8) & (y < g - 5), INK)
    heap = ell(x, y, c, g - 10.5, 10.5, 6.) & (y < g - 9)
    spill = (x >= c + 5) & (x < c + 10) & (y >= g - 10) & (y < g - 6) & (hash2(np.floor(x), np.floor(y), 4) > .35)
    paint(img, heap | spill, np.clip(.42 + .5 * hash2(np.floor(x), np.floor(y), 8) + .25 * (y < g - 14), .2, .99), R["gold"])
    for px_, py_, col in ((10, 15, (226, 54, 80)), (19, 14, (62, 224, 140)), (15, 16, (96, 168, 255)), (13, 12, (226, 54, 80))):
        img[int(g) - py_, px_] = (*col, 255)
    return edges(img, dark=.72, lift=1.1, only=~(heap | spill))


def watchman():
    """A cloaked figure looking out to sea (to the left), a lantern in his hand, in three frames of a slow walk: the
    hem of the cloak and the lantern swing. (He walks the jetty in the scene; standing, the same frames read as the
    cloak stirring in the wind.)"""
    body = (
        "....mk...",
        "...mKKk..",
        "..mKKKk..",
        "..mffKk..",
        "..mffKk..",
        "..mKKKk..",
        ".mKKKKKk.",
        ".mKKKKKk.",
        ".mKKKKKk.",
        ".mKKKKKk.",
        ".mKKKKKk.",
        ".mKKKKKk.",
        ".mKKKKKk.",
    )
    hems = (("mKKKKKKk.", "mKKKKKKkk", "kk.kk.kkk"),
            (".mKKKKKkk", "mKKKKKKKk", "kkk.kkkk."),
            (".mKKKKKkk", ".mKKKKKKk", ".kkk.kkkk"))
    key = {"k": (9, 12, 24), "K": (26, 34, 58), "m": (70, 90, 128), "f": (148, 150, 170), "i": (40, 48, 70),
           "l": tuple(R["fire"][3]), "L": tuple(R["fire"][4])}
    frames = []
    for f, hem in enumerate(hems):
        rows = [r for r in body + hem]
        for j, ch in zip(range(8 + (f == 1), 12 + (f == 1)), "illL"):        # the lantern, at his seaward hand
            rows[j] = ch + rows[j][1:]
        frames.append(pix(rows, key))
    return frames


def deckhand():
    """A man on the carrack's deck with a lantern, walking toward the bow (to the right). Only his upper body shows
    over the shields along the rail, so he needs no frames of a walk. (Every animated element costs style work in
    every frame.)"""
    rows = (".hh..", ".hf..", "kKKk.", "kKKKi", ".KKkL", ".KK.l", ".k.k.")
    return pix(rows, {"h": (90, 104, 140), "f": tuple(R["woodw"][2]), "k": (14, 14, 22), "K": (30, 28, 40),
                      "i": tuple(R["iron"][2]), "l": tuple(R["fire"][3]), "L": tuple(R["fire"][4])})


def sparks(w=16, h=34, seed=5):
    """Sparks over the beacon's fire, in three frames: in each, a few at other heights, drifting to the right (down
    the wind) as they rise, yellow and bright low down, red and dim high up, the highest going out. Played forward
    and back, they read as sparks that keep flying up out of the basket."""
    rnd = random.Random(seed)
    frames = []
    for f in range(3):
        img = blank(w, h)
        for _ in range(5):
            t = rnd.random()
            yy = int((1 - t) * (h - 1))
            xx = min(w - 1, int(3 + t * (w - 6) * rnd.uniform(.5, 1) + rnd.uniform(-2, 2)))
            img[yy, xx] = (*R["fire"][4 if t < .3 else 3 if t < .65 else 2], 255 if t < .65 else 175)
        frames.append(img)
    return frames


def gull(f):
    """A gull wheeling, seen from below, wings in frame f of three beats (up, the bent M of a glide, down): pale
    above, warmed from below by fire light (the scene keeps them near the fires)."""
    rows = (("L.........L", ".L.......L.", "..L.....L..", "..wLL.LLw..", "....wBw....", ".....u....."),
            ("...........", ".LL.....LL.", "L..L...L..L", "...wLBLw...", ".....u.....", "..........."),
            ("...........", "...........", "...LLBLL...", "..Lw.u.wL..", ".L.......L.", "L.........L"))[f]
    return pix(rows, {"L": (186, 198, 222), "B": (236, 240, 248), "w": tuple(R["canvasw"][2]), "u": tuple(R["canvasw"][3])})


def door():
    """The tavern's doorway (PORT's door, 9 x 18) standing open: the room's light, brighter toward the lamp inside,
    the leaf thrown back against the jamb."""
    x, y = grid(9, 18)
    img = blank(9, 18)
    L = .98 - .045 * np.hypot(x - 6, (y - 6) * .8) - .25 * (y > 14)
    paint(img, x > 0, np.clip(L, .3, .99), R["fire"])
    put(img, x < 2, R["woodw"][1])                                  # the leaf, seen edge on
    put(img, (x < 2) & (np.floor(y) % 4 == 1), R["woodw"][0])
    return img


PORT = dict(w=222, h=190, wl=182,
            fire=(192., 158.), flag=(203, 172), win=(196., 46.), door=(168., 50.), sign=(196., 57.),
            chest=(141., 26.), man=(100.5, 26.), smoke=(214., 98.), lamps=((3.5, 34.), (63.5, 33.)), gun=(91., 32.),
            steps=(104, 124))


def port():
    """The old port on the shore at the right, built of wood on a little stone; the moon lights it from the left,
    its fires from within. From the left: a jetty on piles running out to sea, with a skiff moored at its head, a
    lantern on a post at each end, a boathouse, nets hung up to dry, crates and a barrel; steps up to a terrace of cut
    stone, whose front has a flight of steps down to the water where the rowing boat lands. On the terrace the
    watchman (a sprite of his own: he walks), a gun, the hoard (an open chest of gold, its lid thrown back) and the tavern: walls of planks under a
    roof of shingles, two lit windows, a door with a lantern over it, a sign on a bracket, a stone chimney. A palm
    leans out over the water. Behind them a dark hill of rock and scrub rising to the right edge, rimmed by the moon
    and warmed at its top by the beacon, the early lighthouse: a timber tower of four legs braced crosswise on a
    stone footing, with a ladder, a railed platform, an iron basket for the fire (its flames are a sprite of their
    own) and a pole for the black flag. Coordinates: x from the sprite's left edge, gh the height above the water.
    PORT gives the places the scene hangs its lights on."""
    w, h, wl = PORT["w"], PORT["h"], PORT["wl"]
    x, y = grid(w, h)
    gh = wl - y
    img = blank(w, h)
    mat = np.zeros((h, w), np.int8)         # 1 wood, 2 cut stone, 3 rock, 4 leaves, 5 shingles
    Lv = np.zeros((h, w), np.float32)
    rim = np.array((110, 130, 168.))

    def lay(mask, L, m):
        mat[mask] = m
        Lv[mask] = np.broadcast_to(np.asarray(L, np.float32), mask.shape)[mask]

    def box(x0, x1, g0, g1):
        return (x >= x0) & (x < x1) & (gh > g0) & (gh <= g1)

    def blocks(g0, ht, wd, off=0):
        row = np.floor((gh - g0) / ht)
        return ((gh - g0) % ht < 1) | ((x + off + (row % 2) * (wd // 2)) % wd < 1)

    def line(ax, ag, bx, bg, wd=.5):
        return seg_dist(x, gh, ax, ag, bx, bg)[0] <= wd

    fx, fg = PORT["fire"]
    # ---- the hill: rock rising to the right edge in ledges, a flat top for the beacon; scrub on its slopes
    xs = np.floor(x / 3) * 3
    th = np.clip((xs - 96) / 78., 0, 1)
    hill = 30 + 74 * th * th * (3 - 2 * th) + 3 * np.clip((x - 176) / 46., 0, 1) + 3.2 * (hash2(np.floor(x / 3), 2, 7) - .5)
    hill = np.round(hill)
    rock = (gh <= hill) & (gh > 20) & (x >= 90)
    dep = hill - gh + 4 * hash2(np.floor(x / 11), 4, 3)                                  # depth under the crest
    lip = (dep % 9 < 1.2) & (dep > 3)                                                      # a ledge's lit lip
    crack = (np.abs((x + .35 * gh) % 13 - 6) < .5) & (hash2(np.floor((x + .35 * gh) / 13), np.floor(gh / 6), 5) > .55)
    Lr = (.24 + .26 * np.exp(-dep / 14.) + .5 * (hill - gh < 1.6) + .34 * lip - .12 * (dep % 9 > 6) - .18 * crack
          + .08 * (hash2(np.floor(x / 5), np.floor(gh / 4), 8) > .6) + .1 * (x < 140))
    lay(rock, np.clip(Lr, .05, .92), 3)
    # scrub: dark round bushes along the slope, lit along their tops
    for bx, bg, br in ((112, 44, 4.5), (122, 57, 5.5), (139, 75, 4.5), (150, 87, 6), (165, 99, 4), (214, 108, 5.5), (172, 104, 3.5)):
        rag = 1 + .35 * (hash2(np.floor(x / 2), np.floor(gh / 2), int(bx)) - .5)
        bush = (((x - bx) / br) ** 2 + ((gh - bg) / (br * .7)) ** 2 <= rag) & (gh > bg - br * .5)
        lay(bush, np.clip(.35 + .5 * ((gh - bg) / (br * .7)) - .2 * (hash2(np.floor(x), np.floor(gh), 9) > .7), .05, .95), 4)

    # ---- the beacon on the hill top: a stone footing, four timber legs braced crosswise, a ladder, a railed
    # platform, the iron fire basket and the flag's pole
    lay(box(177, 208, 104, 113), .52 - .2 * blocks(104, 3, 8) + .3 * (gh > 112) + .14 * (x < 179), 2)
    legs = (np.abs(x - (180 + (gh - 113) * .12)) <= 1.) | (np.abs(x - (204 - (gh - 113) * .12)) <= 1.)
    inner = (np.abs(x - (187 + (gh - 113) * .05)) <= .5) | (np.abs(x - (197 - (gh - 113) * .05)) <= .5)
    tower = (gh > 113) & (gh <= 152)
    lay(tower & legs, np.where(x < 192, .8, .48), 1)
    lay(tower & inner & ~legs, .36, 1)
    bay = (gh - 113) % 13
    u = (x - 181) / 22.
    brace = tower & (x > 180) & (x < 204) & ((np.abs(bay / 13 - u) < .07) | (np.abs(bay / 13 - 1 + u) < .07))
    lay(brace & ~legs, .5, 1)
    lay(tower & (bay < 1.2) & (x > 179) & (x < 205), .62, 1)
    ladder = tower & ((np.abs(x - 207.5) <= .5) | (np.abs(x - 210.5) <= .5) | ((x > 207) & (x < 211) & (gh % 3 < 1)))
    lay(ladder | (box(207, 211, 104, 113) & ((np.abs(x - 207.5) <= .5) | (np.abs(x - 210.5) <= .5))), .6, 1)
    lay(box(176, 210, 152, 155), np.where(gh > 154, .86, .42), 1)                          # the platform
    lay(box(176, 210, 159, 160) | (box(176, 210, 155, 160) & (((x - 176) % 6 < 1) | (x >= 209))), .62, 1)   # its rail
    lay(box(203, 204, 155, 176), .55, 1)                                                     # the flag's pole

    # ---- the shore: the terrace of cut stone, its front a quay wall down to the water, with steps cut into it
    bv = hash2(np.floor((x + (np.floor((gh + 10) / 6) % 2) * 6) / 12), np.floor((gh + 10) / 6), 13)   # each block its own tone
    lay(box(84, w, -10, 26), .4 + .14 * (bv > .7) - .1 * (bv < .2) - .18 * blocks(-10, 6, 12) + .36 * (gh > 25)
        + .16 * (x < 86) - .16 * (gh < 4), 2)
    s0, s1 = PORT["steps"]
    nst = 8
    stop = (np.clip(np.floor((x - s0) / ((s1 - s0) / nst)), 0, nst - 1) + 1) * 26 / nst      # each step's top
    cut = (x >= s0) & (x < s1) & (gh <= 26) & (gh > -1)
    lay(cut & (gh > stop), .1 + .1 * (x < s0 + 1), 2)                                      # the shade of the cut
    lay(cut & (gh <= stop) & (gh > stop - 1), .86, 2)                                      # the treads, lit
    lay(cut & (gh <= stop - 1), .4 - .14 * ((x - s0) % ((s1 - s0) / nst) < 1), 2)

    # ---- the tavern: plank walls, a door with a lantern over it, two lit windows, a shingled roof, a chimney
    lay(box(158, w, 26, 64), .46 - .18 * ((x - 158) % 5 < 1) + .16 * (x < 160), 1)
    lay(box(158, w, 26, 28) | box(158, w, 62, 64), .3, 1)
    lay(box(163, 174, 26, 45), .66, 1)                                                      # the door's frame
    lay(box(164, 173, 26, 44), .14 + .08 * ((x - 164) % 3 < 1), 1)
    winm = box(180, 192, 38, 50) | box(200, 212, 38, 50)
    lay((box(179, 193, 37, 51) | box(199, 213, 37, 51)) & ~winm, .66, 1)
    lay(box(178, 194, 35, 37) | box(198, 214, 35, 37), .8, 1)                               # the sills
    ridge = 90 - 1.2 * np.sin((x - 160) / 14.)
    hip = x - 152 - (gh - 64) * .55                                                         # in from its hipped end
    rowi = np.floor((gh - 64) / 4)
    sh = (gh > 64) & (gh <= ridge) & (hip >= 0) & (x < w)
    Lsh = .3 + .05 * rowi - .16 * ((gh - 64) % 4 < 1) - .1 * ((x + rowi * 3) % 6 < 1) + .4 * (ridge - gh < 1.5) + .34 * (hip < 1.5)
    lay(sh, np.clip(Lsh, .05, .95), 5)
    lay(box(152, w, 63, 65) & (hip >= -2), .7, 1)                                          # the eaves
    lay(box(210, 218, 84, 100), .5 - .2 * ((gh - 84) % 4 < 1) + .2 * (x < 212), 2)            # the chimney
    lay(box(209, 219, 100, 102), .74, 2)
    # the sign: a board hung from a bracket beside the door
    sx_, sg_ = PORT["sign"]
    lay(line(sx_ - 3, sg_ + 5, sx_ + 3, sg_ + 5, .5), .6, 1)
    lay(box(sx_ - 3, sx_ + 3, sg_ - 3, sg_ + 3), .62 - .3 * (gh <= sg_ - 2), 1)

    # ---- the jetty: piles, a deck, a brace; a boathouse on it; nets; crates and a barrel; steps up to the terrace
    for px_, up in ((2, 33), (18, 14), (34, 14), (50, 14), (63, 33), (76, 14)):
        m = (x >= px_) & (x < px_ + 3) & (gh <= up) & (gh > -10)
        lay(m, np.where(x < px_ + 1, .74, np.where(x < px_ + 2, .5, .28)), 1)
    lay(box(2, 79, 4, 5.5) | (line(5, 5, 19, 12, .5) | line(37, 12, 51, 5, .5)), .3, 1)
    lay(box(0, 86, 12, 15), np.where(gh > 14, .88 - .26 * (x % 6 < 1), np.where(gh > 13, .52, .22)), 1)   # the deck
    lay(poly(x, gh, ((78, 13), (78, 16), (88, 27), (88, 23))), .32, 1)                       # steps up to the terrace
    for i in range(3):
        lay(box(78 + 3.5 * i, 83 + 3.5 * i, 17 + 3 * i, 18 + 3 * i), .82, 1)
    # the boathouse: a plank shed with a gable roof, its door open on the dark
    lay(box(26, 52, 15, 34), .44 - .18 * ((x - 26) % 4 < 1) + .2 * (x < 28), 1)
    lay(box(32, 44, 15, 29), .08, 1)
    roof = (gh > 33) & (gh <= 44 - np.abs(x - 39) * .55) & (x >= 23) & (x < 56)
    lay(roof, np.clip(.36 + .08 * np.floor((gh - 33) / 3) - .16 * ((gh - 33) % 3 < 1) + .4 * (x < 39) * (44 - np.abs(x - 39) * .55 - gh < 1.4), .05, .95), 5)
    # nets hung on a pole to dry
    lay(box(55, 74, 28, 29), .6, 1)
    net = (x >= 56) & (x < 73) & (gh > 15 + 4 * np.sin(np.pi * (x - 56) / 17)) & (gh <= 28) & (((x + gh) % 3 < 1) | ((x - gh) % 3 < 1))
    lay(net, .5, 1)
    # crates, and a barrel on the deck
    for cx0, cg0, cs in ((6, 15, 7), (13, 15, 6), (8, 22, 6)):
        m = box(cx0, cx0 + cs, cg0, cg0 + cs)
        lay(m, .52 + .3 * (gh > cg0 + cs - 1) + .12 * (x < cx0 + 1) - .2 * ((x - cx0 == cs // 2) | (gh - cg0 == cs // 2 + .5)), 1)
    tb = (gh - 15) / 11.
    ub = (x - 70) / 4.5
    hoop = (np.abs(tb - .22) < .06) | (np.abs(tb - .78) < .06)
    lay((tb > 0) & (tb <= 1) & (np.abs(ub) <= .8 + .2 * np.sin(np.pi * np.clip(tb, 0, 1))) & ~net,
        np.clip(.66 - .3 * ub - .26 * ub * ub - .12 * (np.floor(x - 70) % 3 == 0) - .3 * hoop, .06, .9), 1)
    # the gun on the terrace, pointing out to sea, on its carriage
    gx, gg = PORT["gun"]
    lay(box(gx - 3, gx + 9, 26, 30), .5 - .2 * (gh < 28), 1)
    # the palm, leaning out over the water from the corner of the terrace
    pcx, pcg = 62, 74
    trunk = (seg_dist(x, gh, 83, 14, 77, 46)[0] <= 1.2) | (seg_dist(x, gh, 77, 46, pcx + 2, pcg)[0] <= 1.)
    lay(trunk, np.where((np.floor(gh / 3) % 2 == 0), .66, .4), 1)
    for ang, ln in ((205, 15), (170, 16), (138, 13), (105, 12), (70, 13), (35, 15), (2, 13), (-25, 11)):
        a = math.radians(ang)
        ex_, eg_ = pcx + ln * math.cos(a), pcg + ln * math.sin(a) * .8
        mx_, mg_ = pcx + ln * .55 * math.cos(a), pcg + ln * .55 * math.sin(a) * .8 + 4
        frond = (seg_dist(x, gh, pcx, pcg, mx_, mg_)[0] <= 1.) | (seg_dist(x, gh, mx_, mg_, ex_, eg_ - 3)[0] <= .8)
        lay(frond, .45 + .3 * (ang > 90) * (ang < 200), 4)

    # ---- fire light: the beacon's fire, the door's lantern, the windows, the jetty's lanterns, the hoard
    level = np.zeros((h, w), np.int8)
    for (lx, lg), r2, r1, sq in (((fx, fg - 2), 14., 30., 1.1), (PORT["door"], 3., 7., 1.1), (PORT["lamps"][0], 4., 9., 1.1),
                                 (PORT["lamps"][1], 4., 9., 1.1), ((PORT["chest"][0], 27), 0., 16., 3.)):
        d = np.hypot(x - lx, (gh - lg) * sq)
        level = np.maximum(level, np.where(d <= r2, 2, np.where(d <= r1, 1, 0)).astype(np.int8))
    for wx0, wx1 in ((180, 192), (200, 212)):                                               # round the windows: square
        d = np.maximum(np.maximum(wx0 - x, x - wx1), np.maximum(38 - gh, gh - 50))
        level = np.maximum(level, np.where(d <= 1.5, 2, np.where(d <= 4, 1, 0)).astype(np.int8))
    # the beacon's light falls on the roof below it and on the top of the hill
    db = np.hypot(x - fx, gh - fg)
    level = np.maximum(level, ((mat == 5) & (db < 82)).astype(np.int8) + ((mat == 5) & (db < 74)))
    level = np.maximum(level, ((mat == 3) & (hill - gh < 5) & (db < 50)).astype(np.int8))
    shingle, shinglew = ramp("#0a0c16 #171a2a #2a2a3e #433b4e #66535a"), ramp("#3a1a14 #66301a #924c22 #c07030 #e8a050")
    for m_, cold, warm in ((1, R["wood"], R["woodw"]), (2, R["stone"], R["stonew"]), (3, R["rock"], R["stonew"]),
                           (4, LEAF, LEAF), (5, shingle, shinglew)):
        sel = mat == m_
        img[sel, :3] = lit(cold, warm, Lv, level)[sel]
        img[sel, 3] = 255
    img = edges(img, dark=.66, lift=1.12)
    # the moon's rim along the upper left of everything that is not in fire light
    solid = img[..., 3] > 0
    top_ = solid & ~shift(solid, 0, 1) & (level == 0) & (mat != 4)
    img[top_, :3] = np.clip(img[top_, :3] * .55 + rim * .55, 0, 255)
    left_ = solid & ~shift(solid, 1, 0) & ~top_ & (level == 0) & (mat != 4) & (gh > 20)
    img[left_, :3] = np.clip(img[left_, :3] * .7 + rim * .3, 0, 255)
    fr_top = (mat == 4) & ~shift(mat == 4, 0, 1)
    put(img, fr_top, (58, 96, 98))
    put(img, (mat > 0) & (gh <= -1), R["wood"][0], 120)                                     # under water
    put(img, (mat > 0) & (gh > -1) & (gh <= 0) & (hash2(np.floor(x / 2), 4, 6) > .4), FOAM, 120)

    # ---- lit glass, lanterns, the fire basket, the gun's barrel, the skiff, the hoard, the watchman
    put(img, winm, R["fire"][3])
    put(img, winm & ((np.abs(x - 186) < .5) | (np.abs(x - 206) < .5) | (np.abs(gh - 44.5) < .5)), R["woodw"][0])
    put(img, winm & (gh <= 41) & ((x < 183) | ((x >= 200) & (x < 203))), R["fire"][4])
    dx, dg = PORT["door"]
    put(img, box(dx - 1, dx + 2, dg - 1.5, dg + 2), R["fire"][3])
    put(img, box(dx - 1, dx, dg - .5, dg + 1), R["fire"][4])
    put(img, box(dx - 2, dx + 3, dg + 2, dg + 3), INK)
    for lx, lg in PORT["lamps"]:
        put(img, box(lx - 1.5, lx + 1.5, lg - 3, lg + 1), R["fire"][3])
        put(img, box(lx - .5, lx + .5, lg - 2, lg), R["fire"][4])
        put(img, box(lx - 2, lx + 2, lg + 1, lg + 2) | box(lx - 2, lx + 2, lg - 4, lg - 3), INK)
    # the fire basket: an iron bowl of bars on a short post, wider at its mouth, embers glowing through the bars
    put(img, box(fx - .5, fx + .5, 155, 158), R["iron"][1])
    bk = (gh > 157) & (gh <= 164) & (np.abs(x - fx) <= 2.5 + (gh - 157) * .55)
    put(img, bk, R["fire"][2])
    put(img, bk & (gh > 160) & (np.abs(x - fx) <= 2.5 + (gh - 160) * .5), R["fire"][3])
    put(img, bk & (gh > 162) & (np.abs(x - fx) <= 3) & (hash2(np.floor(x), 1, 3) > .4), R["fire"][4])
    put(img, bk & ((np.floor(x - fx + .5) % 2 == 0) & (gh <= 162) | (gh <= 158)), R["iron"][1])
    put(img, bk & (gh > 163), R["iron"][2])                                                 # its rim
    barrel = (seg_dist(x, gh, gx + 6, 31.2, gx - 7, 33.2)[0] <= 1.4) | ell(x, gh, gx + 6.5, 31.2, 1.8, 2.2)
    put(img, barrel, (34, 42, 64))
    put(img, seg_dist(x, gh, gx + 6, 32.4, gx - 7, 34.4)[0] <= .55, (124, 144, 182))
    put(img, box(gx - 2, gx, 26, 28) | box(gx + 5, gx + 7, 26, 28), R["iron"][2])
    # the skiff moored at the jetty's head, a dark hull with a lit gunwale and a mast stepped down
    sk_ = poly(x, gh, ((-1, 5), (2, -1), (20, -1), (25, 6), (22, 4), (1, 4)))
    put(img, sk_, R["wood"][2])
    put(img, sk_ & (gh > 2), R["wood"][3])
    put(img, sk_ & (gh > 3), R["wood"][4])
    put(img, sk_ & (gh > 4), rim)
    put(img, line(4, 6, 17, 9, .5), R["wood"][3])
    put(img, line(2, 5, 3, 13, .4), INK)                                                        # its painter
    sx_, sg_ = PORT["sign"]
    put(img, box(sx_ - 2, sx_ + 1, sg_ - 2, sg_ + 1), R["gold"][2])                         # a gilded tankard on it
    put(img, box(sx_ + 1, sx_ + 2, sg_ - 1, sg_ + .5), R["gold"][1])
    put(img, box(sx_ - 2, sx_ + 1, sg_, sg_ + 1), (226, 230, 240))
    for sprite, x0, base in ((chest(), int(PORT["chest"][0]) - 15, 26),):
        hh_, ww = sprite.shape[:2]
        y0 = wl - base - hh_
        sel = sprite[..., 3] > 0
        img[y0:y0 + hh_, x0:x0 + ww][sel] = sprite[sel]
    return img


def flotsam(w=40, h=13):
    """What is left of a ship, afloat: a broken spar with a rag of sail, a barrel riding low, a plank."""
    x, y = grid(w, h)
    g = h - 3.                                             # the waterline
    img = blank(w, h)
    paint(img, tri(x, y, (7, g - 2.5), (16, g - 3.2), (10, g - 9.5)), .5, R["canvas"])
    paint(img, seg_dist(x, y, 1.5, g - 1.2, 24, g - 3.2)[0] <= 1.1, np.where(y < g - 2.4, .9, .5), R["wood"])
    barrel = ell(x, y, 33, g - 1.5, 5.2, 3.8) & (y < g + .5)
    paint(img, barrel, np.clip(.8 - .12 * (g - y) * 0 - .3 * ((np.abs(x - 30.5) < .5) | (np.abs(x - 35.5) < .5)) - .2 * (y > g - 2), .1, .9), R["wood"])
    img = edges(img, dark=.7, lift=1.2)
    put(img, (y > g) & (y < g + 1) & (hash2(np.floor(x / 2), 1, 4) > .5) & ((x < 26) | (np.abs(x - 33) < 7)), FOAM, 120)
    return img


def cask(w=16, h=10):
    """A barrel adrift on its side, its head toward a fire on its left: the head and the staves next to it are warm,
    the far end is in the dark with a rim of moonlight along its top. Two iron hoops, which bow like the round
    ends; the lower third is under water. (Mirrored in the scene when the fire is on its right.)"""
    x, y = grid(w, h)
    img = blank(w, h)
    x0, ln, cy, r0, g = 3., 12., 4.9, 3.6, 7.2             # where the staves begin, their length, the axis, the radius at the ends, the waterline
    hx, hrx = 2.7, 2.6                                     # the head: its middle and how wide it looks from here
    bow = hrx * np.sqrt(np.clip(1 - ((y - cy) / r0) ** 2, 0, 1))
    rad = r0 + 1.2 * np.sin(np.pi * np.clip((x - x0) / ln, 0, 1))
    body = (x >= x0) & (x <= x0 + ln - hrx + bow) & (np.abs(y - cy) <= rad)
    top = body & (y - (cy - rad) < 1)
    L = np.where(top, .9, .6 - .3 * (y - cy) / rad - .1 * (np.floor(y + .5) % 2 == 0))
    level = np.where(x <= 5, 2, np.where(x <= 9.5, 1, 0))
    img[body, :3] = lit(R["wood"], R["woodw"], np.clip(L, .05, .95), level)[body]
    img[body, 3] = 255
    put(img, top & (level == 0), (70, 82, 122))
    for hp in (.3, .7):
        put(img, body & ~top & (np.abs(x - x0 - hp * ln - (bow - hrx) * .45) <= .5), R["iron"][2])
    head = ell(x, y, hx, cy, hrx, r0 + .2)
    rim = head & ~ell(x, y, hx + .3, cy, hrx - 1.05, r0 - .85)
    img[head, :3] = lit(R["wood"], R["woodw"], np.where(rim, .72, .46 - .14 * (np.abs(y - cy) < .5)), np.full(x.shape, 2))[head]
    img[head, 3] = 255
    solid = img[..., 3] > 0
    img[solid & (y > g + 1)] = 0
    wet = solid & (y > g) & (y <= g + 1)
    put(img, wet, R["wood"][0], 120)
    put(img, wet & (hash2(np.floor(x), 1, 5) > .35), FOAM, 120)
    return img


def plank():
    """A ship's plank adrift and still burning: its near end, broken off and riding a little higher, is cold; the
    rest is lit by its own fire, with embers along it, and charred black at the far end. (The flame, its light and
    its reflection are added in the scene.)"""
    rows = (
        ".dd.............",
        "dccdssttsttsr...",
        "cbbqrEsrrEEsqqp.",
        "aaappqpqqpqpppkk",
        ".f.fFf.ff.fFf.f.",
    )
    cold, warm = R["wood"], R["woodw"]
    key = {"a": cold[1], "b": cold[2], "c": cold[3], "d": cold[4],
           "p": warm[0], "q": warm[1], "r": warm[2], "s": warm[3], "t": warm[4],
           "E": R["fire"][2], "k": INK, "f": (*FOAM, 120), "F": (*FOAM, 175)}
    return pix(rows, key)


def meteor():
    """A shooting star falling to the left: a white head at the lower left and a tail that fades up to the right."""
    rows = ("..........c", "........cc.", ".....bbb...", "..aab......", "Wa.........")
    return pix(rows, {"W": (255, 255, 255), "a": (206, 222, 255), "b": (140, 164, 220, 175), "c": (96, 118, 180, 120)})


def dolphin():
    """A dolphin far off, at the top of its leap, nose to the right: a dark arched back with its fin, the moon's rim
    along it, the flukes low at the left. (The scene turns it nose up as it leaves the water and nose down as it
    dives.)"""
    rows = (
        "....r......",
        "...rkrr....",
        ".rrKKKKrr..",
        "kkKKKKKKKkr",
        "k..kkkkkk..",
    )
    return pix(rows, {"k": (8, 14, 26), "K": (20, 30, 50), "r": (88, 110, 152)})


def splash():
    """Where a dolphin goes in: a little crown of spray."""
    return pix((".f...f.", "..f.f..", "ffFFFff"), {"f": (*FOAM, 175), "F": (220, 234, 250)})


def fin():
    """A shark's fin cutting the water, toward the right."""
    rows = (
        ".....k....",
        "....kK....",
        "...kKKk...",
        "...kKKKk..",
        "..kKKKKk..",
        "..kKKKKKk.",
        ".kKKKKKKKk",
        "ff.ffff.ff",
    )
    return pix(rows, {"k": (12, 18, 32), "K": (40, 54, 80), "f": (*FOAM, 120)})


def rowboat(w, h, nfr):
    """A rowing boat, bow to the right: a lantern on a pole in the bow, a rower, a small chest in the stern."""
    x, y = grid(w, h)
    g = h - 3.                                             # the waterline
    frames = []
    for f in range(nfr):
        img = blank(w, h)
        hull = poly(x, y, ((1, g - 4.5), (3.5, g + 1.5), (22, g + 1.5), (27.5, g - 5.5), (25.5, g - 3), (4, g - 3)))
        col = lit(R["wood"], R["woodw"], np.where(y < g - 2, .86, .5 - .2 * (np.floor(y) % 2 == 0)), np.where(x > 19, 1, 0))
        img[hull, :3] = col[hull]
        img[hull, 3] = 255
        put(img, (x >= 5) & (x < 10) & (y >= g - 6) & (y < g - 3), R["woodw"][1])            # the chest
        put(img, (x >= 5) & (x < 10) & (y >= g - 7) & (y < g - 6), R["woodw"][3])
        put(img, (x >= 7) & (x < 8) & (y >= g - 6) & (y < g - 5), R["gold"][3])
        put(img, (x >= 12) & (x < 16) & (y >= g - 8) & (y < g - 3), R["crimw"][2])           # the rower
        put(img, (x >= 13) & (x < 15) & (y >= g - 10) & (y < g - 8), (168, 132, 118))
        put(img, (x >= 13) & (x < 16) & (y >= g - 11) & (y < g - 10), (150, 44, 52))
        ox_ = (9., 12., 16.)[f]
        put(img, seg_dist(x, y, 15, g - 5.5, ox_, g + 1.5)[0] <= .55, (124, 104, 88))        # the oar
        if f == 0:
            put(img, (np.abs(x - ox_ + 1.5) <= 1) & (np.abs(y - g - .5) <= .5), FOAM, 175)
        put(img, (np.abs(x - 25) <= .5) & (y >= g - 11) & (y < g - 5), INK)                  # the lantern on its pole
        put(img, (np.abs(x - 25) <= 1) & (y >= g - 13) & (y < g - 10), R["fire"][3])
        put(img, (np.abs(x - 25) <= .5) & (y >= g - 12) & (y < g - 11), R["fire"][4])
        put(img, hull & (y > g) & (hash2(np.floor(x / 2), f, 3) > .5), FOAM, 120)
        frames.append(img)
    return frames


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


def glow(d, col=(255, 176, 60), white=.5, strength=1.):
    x, y = grid(d, d)
    r = np.hypot(x - d / 2, y - d / 2) / (d / 2)
    img = blank(d, d)
    a = np.clip(1 - r, 0, 1) ** 1.8
    img[..., :3] = np.array(col) * (1 - a[..., None] * white) + 255 * a[..., None] * white
    img[..., 3] = 255 * a * strength
    img[img[..., 3] == 0] = 0
    return img


def fog(w, h):
    """Low mist on the water, and wisps of cloud in the sky: pale streaks, thickest in the middle of its height.
    Repeats every w pixels, and its two waves repeat every half and every quarter of that, so that a row of it
    drawn 4 or 8 times enlarged can slide by 192 pixels and start again without a jump."""
    x, y = grid(w, h)
    a = (.55 + .45 * np.sin(2 * np.pi * (x / w * 2 + .2))) * (.6 + .4 * np.sin(2 * np.pi * (x / w * 4 + .7)))
    a *= np.sin(np.pi * y / h) ** 2 * .34
    img = blank(w, h)
    img[..., :3] = (96, 128, 184)
    img[..., 3] = 255 * a
    return img


def cloud(w=44, h=12, seed=4):
    """A thin night cloud: a long wisp, fullest behind its head (the left: it drifts that way) and drawn out to a
    tail, with a smaller wisp riding over its head and thin places in it; grey blue, a little paler above, where the
    moon is on it. Drawn enlarged and faint, it veils the moon when it passes before it."""
    x, y = grid(w, h)
    env = smooth(x / 9.) * smooth((w - x) / 24.)
    mid = h * .6 + 1.1 * np.sin(x * .19 + 1.)
    half = 1.1 + 3.6 * env
    xi = np.floor(x / 5.)
    fx = smooth(x / 5. - xi)
    rag = hash2(xi, np.floor(y / 2.), seed) * (1 - fx) + hash2(xi + 1, np.floor(y / 2.), seed) * fx
    body = np.clip(1 - ((y - mid) / half) ** 2, 0, 1) ** 1.1 * smooth(env * 2.5)
    over = np.clip(1 - ((x - w * .3) / 9.) ** 2 - ((y - mid + 3.4) / 2.6) ** 2, 0, 1)
    a = np.maximum(body, .8 * over) * (.62 + .38 * rag)
    up = np.clip(.5 - (y - mid) / half * .5, 0, 1)
    img = blank(w, h)
    img[..., :3] = np.array((58, 72, 108), np.float32) * (1 - up[..., None]) + np.array((132, 150, 190), np.float32) * up[..., None]
    img[..., 3] = 255 * np.clip(a * 1.3, 0, 1)
    return soften(img, levels=10, step=8)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def haze(w=6, h=20, at=10):
    """The haze along the horizon: one column, repeated across, thickest on the horizon (row `at`), thinning slowly
    upward into the sky and quickly downward onto the water. Drawn very much wider than it is, so its ends are kept
    outside the column."""
    y = np.arange(h) + .5
    a = np.where(y < at, np.exp(-(np.abs(at - y) / 4.2) ** 1.5), np.exp(-(np.abs(y - at) / 2.2) ** 1.5))
    img = blank(w, h)
    img[..., :3] = (44, 66, 108)
    img[..., 3] = (255 * .5 * a)[:, None]
    return img


def coast(w, h):
    """A far shore along the horizon: low hills that rise toward the right, dark against the sky; out of focus."""
    x, y = grid(w, h)
    xn = x / w
    hgt = (.1 + .6 * xn ** 1.2 + .09 * np.sin(xn * 9.) + .05 * np.sin(xn * 23. + 1.)) * np.clip(xn * 6, 0, 1)
    cover = np.clip(y + .5 - h * (1 - hgt), 0, 1)
    img = blank(w, h)
    img[..., :3] = (8, 14, 32)
    img[..., 3] = cover * 255
    img[img[..., 3] == 0] = 0
    return img


def ghost(scale=.27):
    """The ghost ship: the trader's shape, small, pale green and see-through, thinning away toward the water; drawn
    enlarged, so it is out of focus."""
    src = to_img(ship(TRADER))
    im = src.resize((round(src.width * scale), round(src.height * scale)), Image.BILINEAR)
    a = np.asarray(im).astype(np.float32)
    lum = np.clip(a[..., :3].mean(-1) / 110, 0, 1)
    out = blank(im.width, im.height)
    out[..., :3] = np.array((36, 148, 156)) + (np.array((200, 255, 248)) - (36, 148, 156)) * lum[..., None]
    fade = np.clip((im.height - np.arange(im.height)) / (im.height * .45), 0, 1)[:, None]
    out[..., 3] = a[..., 3] * .85 * fade
    return soften(out, levels=4, step=48)


# ------------------------------------------------------------------ sheets
def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def reduce_palette(a, k=48, iters=24):
    """Snap the sheet to k colours. Alpha is kept as a fourth channel."""
    flat = np.clip(a, 0, 255).astype(np.uint8).reshape(-1, 4)
    levels = np.array([0, 70, 120, 175, 255])
    flat[:, 3] = levels[np.abs(flat[:, 3:4].astype(int) - levels[None, :]).argmin(1)]
    flat[flat[:, 3] == 0] = 0
    vis = flat[flat[:, 3] > 0]
    cols, inv, cnt = np.unique(vis, axis=0, return_inverse=True, return_counts=True)
    if len(cols) <= k:
        return a
    pts = cols.astype(np.float32)
    rng = np.random.default_rng(1)
    cen = pts[np.argsort(-cnt)[:k]].copy()
    for _ in range(iters):
        d = ((pts[:, None, :] - cen[None, :, :]) ** 2).sum(-1)
        lab = d.argmin(1)
        for j in range(k):
            sel = lab == j
            if sel.any():
                cen[j] = np.average(pts[sel], axis=0, weights=cnt[sel])
            else:
                cen[j] = pts[rng.integers(len(pts))]
    d = ((pts[:, None, :] - cen[None, :, :]) ** 2).sum(-1)
    new = np.round(cen[d.argmin(1)]).astype(np.uint8)
    out = flat.copy()
    out[flat[:, 3] > 0] = new[inv.reshape(-1)]
    return out.reshape(a.shape).astype(np.float32)


PITCH = 64        # animated sprites: frames sit this far apart, starting at x = 0 (a wider one: pitch())
COLW = 640        # width of the part of the sheet that holds the still sprites
GP = (112, 200)   # the moon's path of crisp dashes that glitters, tied to the horizon
GN = (150, 44)    # its longer glints in the near water, tied to the floor (they glitter too)
GW = (44, 16)     # warm glints round a burning plank
GH = (448, 180)   # the sparse field of glints over the far half of the sea, tied to the horizon (a row is four tiles)
GF = (448, 220)   # ... and over the near half, tied to the floor
SR = (640, 200)   # more stars, for the right half of the sky (from x = 640)


def pitch(w):
    """How far apart the frames of an animated sprite w pixels wide sit on the sheet."""
    return PITCH if w < PITCH else w + 1


def sprites():
    """The sprites in the order they are laid out on the sheet (tools/pack.py searches it: the order decides how well
    the sheet compresses)."""
    anim = [
        ("Fi", flames(16, 18, 3, ((4.6, (9, 7, 10), 2.6), (11.4, (8, 11, 7), 2.6), (8, (17, 15, 16), 3.8)))),
        ("Rb", rowboat(30, 17, 3)),
        ("Fl", flag(11, 8, 3)),
        ("Rf", reflect(9, 24, 3)),
        ("Sp", [carrack(f) for f in range(3)]),
        ("Wm", watchman()),
        ("Sx", sparks()),
        ("Gu", [gull(f) for f in range(3)]),
        ("Fs", flames(7, 9, 3, ((3.5, (8, 6.5, 8.5), 2.4),))),
    ]
    # the moon's path: a steady layer of dim dashes and sets of bright glints that come and go over it, each set on a
    # period of its own: Ga (the steady layer is painted into each of its frames, which saves drawing one more
    # picture in every frame) and Gb; in the near water Gd, with its steady layer
    gp, gps = glitter(GP[0], GP[1], 11, 2, (2, 7), (1.2, 3.4), steady=.4, spread=.4, top=2.5)
    gn, gns = glitter(GN[0], GN[1], 23, 1, (4, 10), (1.6, 2.6), steady=.3, spread=.42, top=40., grow=1.)
    anim += [("Ga", [over(gp, f) for f in gps[0]]), ("Gb", gps[1]), ("Gd", [over(gn, f) for f in gns[0]])]
    stat = [
        ("St", ship(TRADER)),
        ("Mo", moon(36)),
        ("Sr", starfield(SR[0], SR[0], SR[1])),
        ("Wh", sea_glints(GH[0], GH[1], 21, 230, (1, 6), ((60, 98, 146), (88, 128, 178), (150, 184, 224)), (70, 100, 130, 175), 1.6)),
        ("Wn", sea_glints(GF[0], GF[1], 22, 120, (4, 13), ((52, 88, 134), (80, 120, 170), (140, 176, 218)), (60, 90, 120, 160), 1.)),
        ("Gw", glints(GW[0], GW[1], 29, 12, (2, 5), (R["fire"][2], R["fire"][3], R["fire"][4]), (70, 120, 175), spread=.5)),
        ("Bl", cask()),
        ("Fw", flotsam()),
        ("Pk", plank()),
        ("Fn", fin()),
        ("Pt", port()),
        ("Sw", swell(192, 18)),
        ("Sk", skull_isle()),
        ("Dl", dolphin()),
        ("Dh", deckhand()),
        ("Gg", gull(1)),
        ("Ss", meteor()),
        ("Sh", splash()),
        ("Do", door()),
    ]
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
        y += h + 1
    anim_h = y
    x0 = max(PITCH * 3, *(pitch(c[2]) * 2 + c[2] + 1 for c in cells.values()))
    x, y, shelf = x0, 0, 0
    for name, fr in stat:
        h, w = fr.shape[:2]
        if x + w > x0 + COLW:
            x, y, shelf = x0, y + shelf + 1, 0
        cells[name] = (x, y, w, h, 1)
        placed.append((x, y, fr))
        x += w + 1
        shelf = max(shelf, h)
    sheet = np.zeros((max(anim_h, y + shelf), x0 + COLW, 4), np.float32)
    for px_, py_, fr in placed:
        h, w = fr.shape[:2]
        sheet[py_:py_ + h, px_:px_ + w] = fr

    # the soft sheet: each piece two rows or columns away from its neighbours, so that a window never touches them
    pieces = [
        ("fg", fog(48, 6)),
        ("cl", cloud()),
        ("hz", haze()),
        ("co", coast(48, 10)),
        ("gh", ghost()),
        ("wg", glow(12)),                                               # fire light
        ("wd", glow(12, strength=.4)),                                  # ... dim, on the water
        ("ml", glow(16, col=(120, 168, 232), white=.45, strength=.55)), # moonlight
        ("tl", glow(12, col=TEAL, white=.5)),                           # the pale green of what is uncanny
        ("sm", glow(12, col=(72, 80, 108), white=0., strength=.85)),    # smoke
        ("lt", glow(12, col=(150, 160, 230), white=.4, strength=.45)),  # lightning inside a cloud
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
    return (sheet, cells), (soft, sc)


def show(name, img, zoom=6, bg=(9, 22, 42)):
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
        show("sheet", reduce_palette(cs, 48), zoom=4)
        show("soft", ss, zoom=8)
        for k, v in {**cc, **sc}.items():
            print(" ", k, v)
    for name in want:
        if name in cc:
            x, y, w, h, nf = cc[name]
            show(name, cs[y:y + h, x:x + pitch(w) * (nf - 1) + w], zoom=8 if w * nf < 100 else 6)
        elif name in sc:
            x, y, w, h, nf = sc[name]
            show(name, ss[y:y + h, x:x + w], zoom=12)
