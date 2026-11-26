# -*- coding: utf-8 -*-
"""The far lane of Neon Alley, painted as one small smooth picture (round 7, stage B).

Everything that stands near is pixel art (art.py), stored losslessly. The lane running away behind the reading
column is painted here instead, smooth and small; the build stores it with loss (AVIF) and draws it K times
enlarged with plain bilinear filtering, so that it is out of focus. (The look of corsair-cove's sky and sea, and of
pillars-of-kings: crisp sprites before a soft painted distance.)

The picture is tied to the middle of the column and to the frame (x from -X0 to X0 about the middle, y from FAR_Y0 to
FAR_H). What is in it, from the back:
  the haze   at the lane's far end, in the middle, violet and magenta, strongest low down, the wet floor giving it
             back: the same as the 46 x 30 picture of rounds 1 to 7A, so that the middle, where the text is, stays as
             dark and calm as it was. (Its old soft lights along the walls are gone: the walls below replace them.)
  the walls  on each side, running back from the lane's mouth (FAR_MOUTH from the middle, just behind the near
             buildings' edges) toward the vanishing point at the haze: dark shapes, a storey a little over half a
             near one at the mouth and smaller with distance, rows of small lit windows (teal, violet, a few pink,
             fewer the farther), a ledge line at each floor catching the neon, a drain pipe; signs as soft shaped lights,
             upright bars and boxes of pink, cyan, violet and jade (amber only far and small), smaller with distance.
             All of it thickening into haze with depth, and most of all low down.
  the bridge a footbridge across the lane far off: a dark deck and railing in silhouette against the haze, a few small
             lights under it near the walls.
  cables     strands sagging across the lane at different depths, darker than the haze.
  halos      the soft light round each of the mid-distance signs (art.mid_signs()), which are crisp sprites drawn over
             this picture: painted here, so that they cost no soft image of their own.
The form is all in the bands 230 to 416 pixels from the middle; within 200 of it there is only the haze, the bridge
in silhouette and the cables, dark.

  Round 8, stage A: the walls, their windows, their signs and the signs' halos went to the side walls (side.py); this
  picture is now only what is far, and narrower (X0).

  python paint.py         writes work-round8/stageA/far.png (the picture enlarged K times, as the scene draws it)
"""
import pathlib

import numpy as np
from PIL import Image

import art

OUT = pathlib.Path(__file__).parent
K = 4                    # one pixel of the picture is drawn K art pixels wide and high
SS = 4                   # painted this many times finer than stored, then averaged down
X0 = 240                 # the picture runs from -X0 to X0 about the middle of the column (round 8: beyond, the side
                         # walls have it; the plain dark under the picture goes on from there)
FAR_H = 560              # ... and from y = FAR_Y0 to FAR_H in the frame (the near buildings' feet are at 550)
FAR_Y0 = 48              # (above it the plain dark: the picture's top rows were the lane's dark anyway, and every
                         # pixel of a smooth image costs drawing time in every frame)
VP = (0., 405.)          # the vanishing point, at the haze
MOUTH = 400              # where each wall of the lane begins, from the middle (just behind the near buildings)
STOREY_M = 44            # a storey's height at the mouth
FLOOR_M = 548            # the lane's floor at the mouth
LANE = art.LANE / 255.


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def c(*v):
    return np.array(v, np.float32) / 255.


def old_haze(w, h):
    """The haze of rounds 1 to 7A: art.far() without its lights, sampled at this picture's pixels."""
    fw, fh, fk = art.FAR
    pic = art.far_haze()                                   # (fh, fw, 3), 0..255, centred on the middle, top at y 16
    X = (np.arange(w) + .5) / w * 2 * X0 - X0
    Y = FAR_Y0 + (np.arange(h) + .5) / h * (FAR_H - FAR_Y0)
    u = (X / fk + fw / 2 - .5)[None, :].repeat(h, 0)
    v = ((Y - 16) / fk - .5)[:, None].repeat(w, 1)
    u0, v0 = np.clip(np.floor(u), 0, fw - 1).astype(int), np.clip(np.floor(v), 0, fh - 1).astype(int)
    u1, v1 = np.clip(u0 + 1, 0, fw - 1), np.clip(v0 + 1, 0, fh - 1)
    a, b = np.clip(u - u0, 0, 1)[..., None], np.clip(v - v0, 0, 1)[..., None]
    p = pic / 255.
    out = (p[v0, u0] * (1 - a) + p[v0, u1] * a) * (1 - b) + (p[v1, u0] * (1 - a) + p[v1, u1] * a) * b
    out[(Y < 16)[:, None].repeat(w, 1)] = LANE
    return out


def paint():
    """(Round 8, stage A: the walls, their windows, their signs and the signs' halos went to the side walls, which
    are crisp pixel art tied to the near buildings, side.py. What is left is what is far: the haze, the footbridge
    and the cables, with the same vanishing point.)"""
    w, h = 2 * X0 // K * SS, (FAR_H - FAR_Y0) // K * SS
    X = ((np.arange(w) + .5) / w * 2 * X0 - X0)[None, :].repeat(h, 0)
    Y = (FAR_Y0 + (np.arange(h) + .5) / h * (FAR_H - FAR_Y0))[:, None].repeat(w, 1)
    img = old_haze(w, h)
    ax = np.abs(X)
    # the footbridge, far off: a deck and a railing across the lane, in silhouette, two small lights under it at
    # each end (where the side walls have gone into the dark)
    zb = 2.2
    by = VP[1] + (FLOOR_M - VP[1]) / zb - 4.2 * STOREY_M / zb
    span = ax < MOUTH / zb + 4
    deck = span & (np.abs(Y - by) < 3.2)
    rail = span & (Y < by - 3) & (Y > by - 9) & ((np.abs(Y - (by - 8.5)) < 1) | (np.mod(X, 9) < 1.2))
    img = np.where((deck | rail)[..., None], img * .45 + LANE * .55 * .9, img)
    for bx in (-MOUTH / zb + 14, -MOUTH / zb + 40, MOUTH / zb - 14, MOUTH / zb - 40):
        g = np.exp(-(((X - bx) / 4.) ** 2 + ((Y - by - 5) / 3.) ** 2))
        img = img + c(255, 190, 120) * .35 * g[..., None] * smooth((np.abs(bx) - 60) / 30)
    # cables sagging across the lane, at depths where they meet the side walls in their dark (round 8: farther than
    # before, at the same heights)
    for zc, y0, sag in ((2.0, 315, 12), (2.4, 369, 7), (2.9, 405, 5)):
        half = 398 / zc
        yy = y0 + sag * (1 - (X / half) ** 2)
        line = (ax < half) & (np.abs(Y - yy) < .9)
        img = np.where(line[..., None], img * .55, img)
    # nothing beyond the side walls' dark
    img = LANE + (img - LANE) * (1 - smooth((ax - 200) / 30))[..., None]
    # at the top it is the lane's dark exactly (the plain dark over the picture goes on from there)
    top = smooth((Y - FAR_Y0 - 2) / 70)[..., None]
    img = LANE + (img - LANE) * top
    img = np.clip(img, 0, 1)
    return img.reshape(h // SS, SS, w // SS, SS, 3).mean((1, 3))


_PIC = []


def sample(X, Y):
    """(Round 8: not used by the build; side.py used it once to match the side walls' far end to what lies behind
    them, and the plain lane's dark did as well.) The far picture as the scene draws it (enlarged K times, bilinear), at frame points (X from the middle, Y),
    as colours 0..255; the lane's dark outside it."""
    if not _PIC:
        _PIC.append(paint())
    pic = _PIC[0]
    ph, pw = pic.shape[:2]
    X, Y = np.broadcast_arrays(np.asarray(X, np.float64), np.asarray(Y, np.float64))
    u = (X + X0) / K - .5
    v = (Y - FAR_Y0) / K - .5
    u0 = np.clip(np.floor(u), 0, pw - 1).astype(int)
    v0 = np.clip(np.floor(v), 0, ph - 1).astype(int)
    u1, v1 = np.clip(u0 + 1, 0, pw - 1), np.clip(v0 + 1, 0, ph - 1)
    a = np.clip(u - u0, 0, 1)[..., None]
    b = np.clip(v - v0, 0, 1)[..., None]
    out = (pic[v0, u0] * (1 - a) + pic[v0, u1] * a) * (1 - b) + (pic[v1, u0] * (1 - a) + pic[v1, u1] * a) * b
    inside = ((np.abs(X) < X0) & (Y >= FAR_Y0) & (Y < FAR_H))[..., None]
    return np.where(inside, out, LANE) * 255


def to_img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), "RGB")


if __name__ == "__main__":
    pic = paint()
    im = to_img(pic)
    d = OUT / "work-round8" / "stageA"
    d.mkdir(parents=True, exist_ok=True)
    im.resize((im.width * K, im.height * K), Image.BILINEAR).save(d / "far.png")
    im.save(d / "far-small.png")
    print(im.size, "->", d / "far.png")
