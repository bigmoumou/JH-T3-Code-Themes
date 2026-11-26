# -*- coding: utf-8 -*-
"""The side walls of the lane (round 8, stage A): each near building's wall that runs back into the lane, as crisp
pixel art in perspective, and the signs that hang on it.

Until round 7 each near building faded to black over its last 44 pixels and the painted far lane began right behind
that band: the building read as a flat board standing in front of the lane. Now each building has a side, drawn as
part of it and tied to its inner edge (the left at x = art.LW, the right under class R), so that the corner is the
same at every window width.

The geometry (art pixels, frame coordinates; the maximised window is the nominal one). The corner is at dx = 0; dx
grows into the lane. The vanishing point lies D from the corner, at the height VPY (the haze at the lane's far end,
paint.VP). A point of the wall at depth d (world pixels behind the plane of the fronts) and height h (its frame y if it
stood at the corner) is drawn at
        s = Z0 / (Z0 + d),    dx = D (1 - s),    y = VPY + (h - VPY) s
and a point at lateral distance L from the wall (into the lane) at dx = (D d + L Z0) / (Z0 + d). So a line that leaves
the corner at height h0 reaches y = VPY + (h0 - VPY) s at dx = D (1 - s), as the brief has it; Z0 (the camera's
distance in world pixels) only says how fast the windows crowd together.

The wall has the front's storeys (80 high, ledges, the window rows, the left's conduit at 67 in every storey) going
round the corner at the same heights; windows foreshortened, with the far jamb of each recess catching light, a few
rooms lit dimly behind blinds or bars; a down pipe; an air conditioner seen from the side; on the ground floor a
shutter, a door with a small lamp over it, a meter box, plastic crates and a bin; at the foot a strip of pavement with
its kerb running in, a gutter, and the wet floor of the lane giving back the lamp. With depth the wall loses contrast,
takes the haze's violet and goes into the lane's dark before dx = 212; upward it darkens as the fronts do. Light from
what hangs near the corner on the front (the cyan light box, the jade sign above it; on the right the billboard, the
vending machines, the cross) falls on the first stretch of the wall and the floor, fading with depth.

Each wall is cut in two at dx = N (a near piece and a far piece): the scene draws both far pieces before both near
ones, so that in a narrow column, where the two walls overlap (the portrait window: the lane is 236 wide), each near
piece lies over the other wall's far one and meets the other near piece in the middle.

  python side.py      writes work-round8/stageA/side-*.png (each wall and the signs, enlarged)
"""
import functools
import pathlib

import numpy as np

import art
import paint

D = 398.                 # from the corner to the vanishing point (the lane's half-width in the maximised window)
VPY = paint.VP[1]        # the vanishing point's height
Z0 = 640.                # the camera's distance from the plane of the fronts, in world pixels
FLOOR = 556.             # the ground at the corner (art.CURB + art.KERB: where the street's pavement begins)
XW = 214                 # the wall's width on the sheet: from the corner to where it has gone into the dark
N = 118                  # where the near piece ends and the far piece begins
YT = -560                # the top of the tallest window in the frame (a portrait window): the wall's top
TOP = art.STOREY * 0 + 466                                   # the top of the ground floors (build_theme.TOP)
UP = [TOP - art.STOREY * k for k in range(14)]               # the top of storey k (0: the ground floor)
L = art.LANE


def S(dx):
    return 1 - dx / D


def depth(dx):
    """World depth of the wall at screen distance dx from the corner."""
    return Z0 * dx / (D - dx)


def at(d, lat=0.):
    """Screen dx of a point at depth d, lat pixels out from the wall."""
    return (D * d + lat * Z0) / (Z0 + d)


def Y(h, s):
    return VPY + (h - VPY) * s


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


DEPTHS = np.array([0., 14, 30, 48, 66, 86, 106, 126, 146, 164, 180, 196])   # where each step of depth begins (dx)
KMAX = 5                 # storeys drawn with their windows (the ledges go one storey higher)
HCUT = 40                # above this height (at the corner) the wall is plain: a flat tone in each step of depth,
                         # darker in two steps upward (only the portrait window and the top of the maximised one see it)
PW = ((70, 30), (66, 22))   # the windows' spacing in depth and where the first begins (right, left)
TILES = 24                # how far from the corner the right wall's tile joints are drawn
UPPER = ((-94, .45), (-254, .62))     # (from this height up, how far into the dark)
FINE, PLAIN = 70, 112      # beyond FINE a window has no mullion; beyond PLAIN no top light and no sill
HAZE = .35               # how much of the haze's violet the wall takes on with depth
SHADOW = .62             # how much darker than its front the side wall is, from its first pixel
RIM, FILL = 2.2, .45      # how strongly the edges that stand proud catch the lights near the corner, and the plain wall
DOOR = ((100, 136), (98, 132))   # the doors in depth (left, right)
LAMP = (art.CY[4], art.VI[4])    # their lamps (colours the palette keeps exactly)
LSTEP = .06              # the steps light is laid on in
OFF = {"nochk", "nolchk"}  # (also for measuring: tiles, streaks, ledges, pipe, nearflat)     # (parts left out: the checker between steps of depth and of light cost about 1.8 KB)
BAYER = np.array(((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5)), np.float32) / 16 + 1 / 32


class Wall:
    """One side wall, drawn as the left one (the right is the same drawing mirrored, in its own materials)."""
    LITC = {"litT": (38, 118, 118), "litV": (88, 66, 150), "litP": (128, 40, 84), "litJ": (24, 96, 66)}
    LIT = {(-1, 2, 1): "litTb", (-1, 4, 2): "litVr", (-1, 1, 3): "litPb", (-1, 5, 4): "litJr", (-1, 3, 6): "litTb",
           (1, 2, 0): "litVr", (1, 3, 2): "litTb", (1, 1, 3): "litJr", (1, 4, 1): "litPb", (1, 5, 5): "litTr"}
    GAIN = 1.                    # how strongly the lights near the corner fall on the wall (LitWall: more)
    RIMG = 1.                    # ... and on the edges that stand proud only
    TILES = TILES                # how far from the corner the right wall's tile joints are drawn

    def __init__(self, side):
        self.side = side
        self.h = int(FLOOR) - YT
        self.c = np.zeros((self.h, XW, 3), np.float32)       # colour
        self.a = np.zeros((self.h, XW), np.float32)          # coverage (1 where something is drawn)
        self.lit = np.zeros((self.h, XW), bool)               # pixels that give light (the fade spares them a little)
        self.catch = np.zeros((self.h, XW), bool)
        self.keep = np.zeros((self.h, XW, 4), np.float32)    # (LitWall) neon tubes: colours kept as they are
        self.lamp = np.zeros((self.h, XW), bool)              # the lamps' own pixels: their colour is kept exactly             # edges that stand proud and catch the light: ledges, sills, jambs
        self.rng = np.random.default_rng(11 if side < 0 else 23)
        if side < 0:
            self.base, self.dark, self.mid, self.hi = art.PL[1], art.PL[0], art.PL[2], art.PL[3]
        else:
            self.base, self.dark, self.mid, self.hi = art.TI[1], art.TI[0], art.TI[2], art.TI[3]

    # ---- helpers in screen rows
    def row(self, h, s):
        return int(np.floor(Y(h, s))) - YT

    def band(self, i, h0, h1, col, s=None):
        """Fill column i between heights h0 and h1 (at least one row)."""
        s = S(i + .5) if s is None else s
        r0, r1 = self.row(h0, s), self.row(h1, s)
        r1 = max(r1, r0 + 1)
        r0, r1 = max(r0, 0), min(r1, self.h)
        if r1 > r0:
            self.c[r0:r1, i] = col
            self.a[r0:r1, i] = 1
        return r0, r1

    def put(self, r, i, col, lit=False, catch=False):
        if 0 <= r < self.h and 0 <= i < XW:
            self.c[r, i] = col
            self.a[r, i] = 1
            self.lit[r, i] |= lit
            self.catch[r, i] |= catch

    # ---- the wall
    def paint(self):
        side = self.side
        rng = self.rng
        P, W0 = PW[side < 0]           # the windows' spacing in depth, and where the first begins
        streaks = [(rng.uniform(0, 300), rng.uniform(HCUT, 460), rng.uniform(8, 22)) for _ in range(26)]
        for i in range(XW):
            dx = i + .5
            s = S(dx)
            d0, d1, dc = depth(i), depth(i + 1), depth(dx)
            foot = self.row(FLOOR, s)
            # the wall itself
            self.c[:foot, i] = self.base
            self.a[:foot, i] = 1
            if side > 0 and 'tiles' not in OFF:
                # glazed tiles: a joint every 6 in height (and, near the corner, every 6 in depth)
                for hh in (range(HCUT, 466, 6) if dx < self.TILES else ()):
                    r = self.row(hh, s)
                    if 0 <= r < foot:
                        self.c[r, i] = self.dark
                if int(d0 // 6) != int(d1 // 6) and dx < self.TILES / 2:
                    self.c[max(self.row(HCUT, s), 0):self.row(TOP, s), i] = self.dark
            elif 'streaks' not in OFF:
                # damp running down the render here and there
                for sd, sh, ln in streaks:
                    if d0 <= sd < d1 and sh > HCUT and dx < 110:
                        self.band(i, sh, sh + ln, self.dark, s)
            # the storeys, from the first up: the dark band under each slab, the ledge, the conduit
            for k in (range(1, KMAX + 2) if 'ledges' not in OFF else ()):
                t = UP[k]
                if t >= HCUT:
                    self.band(i, t, t + 2, self.dark, s)
                r0, r1 = self.band(i, t + 76, t + 80, art.ST[1], s)
                self.put(r0, i, art.ST[2], catch=True)
                if r1 - r0 > 2:
                    self.put(r1 - 1, i, art.ST[0])
                if side < 0:
                    r0, r1 = self.band(i, t + 67, t + 69, art.PL[0], s)
                    self.put(r0, i, art.MT[3] * .85)
            # the ground floor's top: the slab's edge, as on the fronts
            r0, r1 = self.band(i, TOP - 4, TOP, art.ST[1], s)
            self.put(r0, i, art.ST[2], catch=True)
            # the plinth along the foot (the fronts' kerb, art.kerb), and on the right the teal dado over it
            if side > 0:
                self.band(i, TOP + 66, FLOOR - 6, art.TD[1], s)
                for hh in range(TOP + 72, int(FLOOR) - 6, 6):
                    self.put(self.row(hh, s), i, art.TD[0])
                rr, _ = self.band(i, TOP + 66, TOP + 67, art.ST[2], s)
            r0, r1 = self.band(i, FLOOR - 6, FLOOR, art.ST[1], s)
            self.put(r0, i, art.ST[3] * .8, catch=True)
            self.put(r1 - 1, i, art.INK)
            # windows, storeys 1 to 12
            wi = int((dc - W0) // P)
            u = dc - W0 - P * wi
            if 0 <= u < 30 and wi >= 0:
                first = depth(i - .5) - W0 - P * wi < 0 if i else True
                far_edge = at(W0 + P * wi + 30)
                jamb = dx > far_edge - 4 * s                      # the recess's far side, facing us
                for k in range(1, KMAX + 1):
                    self.window(i, s, k, wi, u, first, jamb)
            # the sill runs 2 past the window on each side
            for k in (range(1, KMAX + 1) if i < PLAIN else ()):
                for w in range(max(0, wi - 1), wi + 2):
                    if W0 + P * w - 2 <= dc < W0 + P * w + 32:
                        t = UP[k]
                        r0, r1 = self.band(i, t + 58, t + 60, art.ST[0], s)
                        self.put(r0, i, art.ST[2], catch=True)
            # the down pipe, and its straps
            for pd in (() if 'pipe' in OFF else (196,) if side < 0 else (226,)):
                if d0 <= pd + 1.5 < d1 or (d0 >= pd and d1 <= pd + 3):
                    r = self.row(FLOOR - 8, s)
                    self.c[:r, i] = art.MT[2] if d0 <= pd + 1.5 < d1 else art.MT[0]
                    self.a[:r, i] = 1
                    for hh in range(TOP + 22, -600, -40):
                        self.band(i, hh, hh + 2, art.MT[3], s)
            self.ground(i, s, dc, d0, d1)
        self.things()
        self.floor()

    def window(self, i, s, k, wi, u, first, jamb):
        """Column i of window wi in storey k: frame, glass, top light, casements; lit or not."""
        side = self.side
        t = UP[k]
        h0, h1 = t + 18, t + 58
        if jamb:
            r0, r1 = self.band(i, h0, h1, self.mid * .92 + self.hi * .08, s)
            self.catch[r0 + 1:r1, i] = True
            self.put(r0, i, self.dark)
            return
        kind = self.kind(k, wi)
        if kind == "board" and side < 0:
            kind = "dark"
        r0, r1 = self.band(i, h0, h1, art.MT[2], s)
        if first or kind == "plate":
            return
        g0, g1 = r0 + 1, r1 - 1
        top = self.row(t + 30, s) if i < PLAIN else g0 - 1
        glass = art.GL[1]
        lit = None
        if kind.startswith("lit"):
            lit = self.LITC[kind[:4]]
        mull = 14 <= u < 16 and i < FINE
        for r in range(g0, g1):
            if r == top:
                col = art.MT[2]
            elif mull and r > top:
                col = art.MT[2]
            elif r < top:
                col = art.GL[0] if lit is None else np.array(lit) * .45
            else:
                col = glass if lit is None else np.array(lit, np.float32)
                if kind == "drape" and r < top + (g1 - top) * .8:
                    col = np.array((48, 28, 42), np.float32)
                if kind in ("blind", "litTb", "litPb", "litVb") and (r - top) % 2 == 0 and r < g1 - (g1 - top) // 4:
                    col = art.GL[3] if lit is None else np.array(lit) * .35
                if kind in ("bars", "litTr", "litVr", "litJr") and i % 2 == 0:
                    col = art.MT[1]
            self.put(r, i, col, lit is not None and r > top)

    def kind(self, k, wi):
        """What each window has: mostly dark glass, blinds, bars, a drape; a few rooms lit, dimly, with a blind or
        bars in front of the light."""
        side = self.side
        lit = self.LIT
        if (side, k, wi) in lit:
            return lit[(side, k, wi)]
        hsh = art.hash2(np.float32(wi), np.float32(k), 3. if side < 0 else 7.)
        kinds = ("dark", "blind", "bars", "drape", "dark", "blind") if side < 0 else ("bars", "dark", "blind", "bars", "drape", "dark")
        return kinds[int(hsh * len(kinds))]

    def ground(self, i, s, dc, d0, d1):
        """The ground floor's wall, column i: a shutter, a door with a lamp over it, a meter box; on the right a
        shutter, a door and a lit window."""
        side = self.side
        shut = (14, 92) if side < 0 else (18, 84)
        door = DOOR[side > 0]
        if shut[0] <= dc < shut[1]:
            first = depth(i - .5) < shut[0]
            r0, r1 = self.band(i, TOP + 8, FLOOR - 6, art.MT[1], s)
            hb0, hb1 = self.band(i, TOP + 8, TOP + 16, art.MT[2], s)
            self.put(hb0, i, art.MT[3])
            for r in range(hb1, r1):
                if (r - hb1) % 2 == 0:
                    self.put(r, i, art.MT[2])
            if first or depth(i + 1.5) >= shut[1]:
                self.band(i, TOP + 8, FLOOR - 6, art.MT[3], s)
        if door[0] <= dc < door[1]:
            # a steel door in a frame, a fanlight over it, the far jamb of its recess (a lit fanlight under the lamp
            # made a face of the two)
            far = at(door[1])
            if i + .5 > far - 4 * s:
                self.band(i, TOP + 20, FLOOR - 6, self.mid, s)
            else:
                r0, r1 = self.band(i, TOP + 20, FLOOR - 6, art.MT[3], s)
                if depth(i - .5) >= door[0]:
                    self.band(i, TOP + 28, FLOOR - 6, art.MT[1], s)
                    for hh in (TOP + 44, TOP + 62):
                        self.band(i, hh, hh + 1, art.MT[0], s)
                    self.band(i, TOP + 21, TOP + 27, art.GL[2], s)
        # the lamp over the door: a small cased light on a bracket
        lamp = (door[0] + door[1]) / 2 - 3
        if lamp <= dc < lamp + 6:
            r0, r1 = self.band(i, TOP + 11, TOP + 15, LAMP[side > 0], s)
            self.lamp[r0:r1, i] = True
            self.put(r0 - 1, i, art.MT[3])
        meter = (142, 152) if side < 0 else (140, 150)
        if meter[0] <= dc < meter[1]:
            r0, r1 = self.band(i, TOP + 30, TOP + 46, art.MT[2], s)
            self.put(r0, i, art.MT[4])
            if dc < meter[0] + 4:
                self.put(r0 + 4, i, (90, 210, 150), True)
        if side > 0 and 170 <= dc < 214:
            # a small shop window, lit violet behind a grille
            r0, r1 = self.band(i, TOP + 20, TOP + 58, art.MT[2], s)
            for r in range(r0 + 1, r1 - 1):
                self.put(r, i, (70, 50, 120) if i % 2 else (30, 22, 50), True)

    def things(self):
        """What stands out from the wall: an air conditioner seen from the side (with its bracket), plastic crates
        and a bin on the pavement strip."""
        side = self.side
        cols = np.arange(XW) + .5
        # boxes: (near depth, far depth, out from the wall, top, bottom, face colour, side colour, kind)
        boxes = [(150, 180, 13, UP[2] + 34, UP[2] + 53, art.MT[2], art.MT[1], "ac"),
                 (330, 360, 13, UP[4] + 34, UP[4] + 53, art.MT[2], art.MT[1], "ac")]
        if side < 0:
            boxes += [(162, 178, 16, FLOOR - 26, FLOOR, (34, 66, 120), (26, 48, 92), "crate"),
                      (162, 178, 16, FLOOR - 39, FLOOR - 26, (40, 76, 136), (30, 56, 104), "crate"),
                      (232, 254, 17, FLOOR - 38, FLOOR, (26, 88, 92), (20, 64, 70), "bin")]
        else:
            boxes += [(160, 182, 17, FLOOR - 38, FLOOR, (40, 58, 74), (30, 44, 58), "bin"),
                      (250, 266, 16, FLOOR - 26, FLOOR, (34, 66, 120), (26, 48, 92), "crate")]
        for dn, df, lat, ht, hb, face, sidec, kind in boxes:
            face, sidec = np.array(face, np.float32), np.array(sidec, np.float32)
            sn = Z0 / (Z0 + dn)
            x0, x1 = at(dn), at(dn, lat)
            x2 = at(df, lat)
            for i in range(XW):
                c = cols[i]
                if x0 <= c < x1:                                   # the face toward us
                    r0, r1 = self.band(i, ht, hb, face, sn)
                    self.put(r0, i, face * 1.35)
                    for r in range(r0 + 1, r1):
                        if kind == "crate" and (r - r0) % 3 == 1 and x0 + 1 <= c < x1 - 1:
                            self.put(r, i, face * .55)
                        if kind == "ac" and (r - r0) % 2 == 0 and x0 + 1 <= c < x1 - 1:
                            self.put(r, i, art.MT[1])
                elif x1 <= c < x2:                                 # the side toward the lane's middle
                    dd = Z0 * (c - lat) / (D - c)
                    ss = Z0 / (Z0 + dd)
                    r0, r1 = self.band(i, ht, hb, sidec, ss)
                    self.put(r0, i, sidec * 1.4)
                    if kind == "ac":
                        for r in range(r0 + 1, r1 - 1):
                            if (r - r0) % 2 == 0:
                                self.put(r, i, art.MT[0])
                    if kind == "bin":
                        self.put(r0 + 1, i, sidec * 1.2)
            if kind == "ac":                                       # its bracket under it, and the drain
                for i in range(XW):
                    if x0 <= cols[i] < x1:
                        r = self.row(hb + 3, sn)
                        self.put(r, i, art.MT[0])

    def floor(self):
        """The lane's floor next to the wall, below its foot: a strip of pavement (0 to 14 out from the wall) with
        slabs, its kerb (a pale edge and a face), a gutter, then the wet floor, which gives back the lamp over the
        door and fades into the far picture's floor."""
        side = self.side
        hh = self.h
        y = YT + np.arange(hh) + .5
        sf = (y - VPY) / (FLOOR - VPY)                             # the floor's scale at each row
        for i in range(XW):
            dx = i + .5
            foot = self.row(FLOOR, S(dx))
            for r in range(max(foot, 0), hh):
                s = sf[r]
                if s <= 0:
                    continue
                lat = (dx - D * (1 - s)) / s                       # how far out from the wall
                d = Z0 * (1 / s - 1)
                if lat < 0:
                    continue
                if lat < 14:
                    col = np.array((32, 28, 44), np.float32)
                    if int((d - .5 * (1 / s)) // 44) != int((d + 2) // 44) and d > 4:
                        col = col * .7
                elif lat < 15.5:
                    col = art.ST[2] * .9
                elif lat < 17:
                    col = art.ST[1] * .8
                elif lat < 22:
                    col = np.array((12, 9, 20), np.float32)
                else:
                    col = np.array((19, 15, 29), np.float32)
                self.c[r, i] = col
                self.a[r, i] = 1

    # ---- light, depth and the dark
    def light(self):
        """Light from what hangs near the corner on the front falls on the first stretch of the wall and the floor:
        a wedge from the corner at the height of the light, narrowing and dimming with depth until it is gone. The
        lamp over the door throws a cone down the wall to the floor and a pool on the floor in front of it. Each light
        is laid on in flat steps (LSTEP) with a checker where one step meets the next, as pixel art does it (a
        smooth fall-off costs a colour for every pixel, and a step with no checker reads as a disc)."""
        side = self.side
        hh = self.h
        dx = np.arange(XW)[None, :] + .5
        s = S(dx)
        y = YT + np.arange(hh)[:, None] + .5
        h = VPY + (y - VPY) / s
        d = depth(dx)
        add = np.zeros_like(self.c)
        thr = np.where(((np.arange(hh)[:, None] + np.arange(XW)[None, :]) % 2) == 0, .3, .7) if 'nolchk' not in OFF else .5

        def step(f):
            return np.floor(f / LSTEP + thr) * LSTEP

        def lin(v):
            return np.clip(v, 0, 1)

        if side < 0:      # the cyan light box, the jade sign over it, the arcade's tube low down
            src = (((40, 170, 176), 266, 64, 120, .42), ((22, 150, 96), 92, 26, 60, .22), ((40, 160, 170), 520, 36, 50, .14))
        else:             # the billboard, the vending machines (cyan and pink), the cross
            src = (((230, 60, 140), 345, 34, 90, .22), ((40, 170, 176), 530, 30, 80, .26), ((230, 60, 140), 530, 26, 56, .16),
                   ((22, 160, 100), 429, 18, 50, .12))
        # (round 8: as rim light on the edges that stand proud, and only a faint fill on the plain wall: the front's
        # own soft glows already light the wall round the corner, smoothly, and stutter with their signs; a fill of
        # flat steps here read as a disc)
        for col, hc, hr, dr, k in src:
            f = self.GAIN * k * lin(1 - d / dr) * lin(1 - np.abs(h - hc) / (hr * (1 + .6 * d / dr)))
            add += np.array(col, np.float32) * np.where(self.catch, step(f * RIM * self.RIMG), step(f * FILL))[..., None]
        # the door's lamp: a little glow round it, and a cone down the wall to the floor
        # (round 8: a narrow cone down the wall with the dark door in it read as a standing figure: now the lamp
        # lights the floor in front of the door)
        door = DOOR[side > 0]
        lc = np.array((150, 200, 220) if side < 0 else (170, 150, 230), np.float32)
        ld = (door[0] + door[1]) / 2
        # (any wash of its light on the wall, stepped, round the dark door made a hooded shape: the lamp lights the
        # floor only)
        # on the floor: rows below the foot
        sf = np.clip((y - VPY) / (FLOOR - VPY), 1e-3, 1)
        lat = (dx - D * (1 - sf)) / sf
        fd = Z0 * (1 / sf - 1)
        on_floor = y >= Y(FLOOR, s)
        pool = .3 * lin(1 - np.hypot((fd - ld) / 30, (lat - 6) / 20))
        # its streak on the wet floor: the lamp given back, broken by the wet
        sx = at(ld, 2)
        streak = (np.abs(dx - sx) < 1.3) & (y > Y(FLOOR, Z0 / (Z0 + ld)) + 1) & ((np.floor(y) % 3) != 0)
        cor = np.array((40, 170, 176) if side < 0 else (60, 120, 170), np.float32)
        corner = .16 * lin(1 - fd / 70) * lin(1 - lat / 44)
        fl = lc * step(pool)[..., None] + cor * step(corner)[..., None] + lc * .35 * streak[..., None]
        add = np.where(on_floor[..., None], fl, add)
        self.c = self.c + add * (self.a > 0)[..., None]

    def finish(self):
        """Depth: the wall goes back in flat steps (DEPTHS: at each, its contrast less, the haze's violet more, then
        the lane's dark), the step from one to the next a column of checker; in the last steps it thins out to
        nothing by XW. Upward it darkens storey by storey (the step falls on the dark band under each slab), as the
        fronts do under their fade, and more. The floor's far side thins out into the far picture's floor."""
        hh = self.h
        dx = np.arange(XW)[None, :] + .5
        y = YT + np.arange(hh)[:, None] + .5
        s = S(dx)
        h = VPY + (y - VPY) / s
        on_floor = y >= Y(FLOOR, s)
        chk = ((np.arange(hh)[:, None] + np.arange(XW)[None, :]) % 2).astype(bool)
        lev = np.searchsorted(DEPTHS, dx, side="right") - 1 + 0 * y
        # (the column just before each step takes the next level on every other pixel)
        nxt = np.searchsorted(DEPTHS, dx + 1, side="right") - 1
        lev = np.where(chk & (nxt > lev) & (h >= HCUT) & ('nochk' not in OFF), nxt, lev)
        t = lev / (len(DEPTHS) - 1)
        if 'nearflat' in OFF:
            t = np.where(dx < N, 0, t)
        haze = np.array((34, 22, 52), np.float32)
        # the whole wall in the lane's shadow (what gives light is spared): it is darker than its front from the
        # corner on
        c = self.c + (L - self.c) * np.where(self.lit, 0, SHADOW)[..., None]
        mean = self.base + (L - self.base) * SHADOW
        c = mean + (c - mean) * (1 - .72 * t)[..., None] * np.where(self.lit, 1.3, 1.)[..., None]   # contrast goes
        c = c + (haze - c) * (np.clip(t * 1.8, 0, 1) * HAZE)[..., None]
        c = c + (L - c) * np.clip((t - .35) / .65, 0, 1)[..., None]
        k = np.floor((TOP - h) / art.STOREY) + 1
        up = np.clip((k - 3) * .09, 0, .8)
        for hb, u in UPPER:
            up = np.where(h < hb, u, up)
        up = up * ~on_floor
        c = c + (L - c) * up[..., None]
        # thinning out: the last three steps
        A = np.select([lev >= len(DEPTHS) - 1, lev == len(DEPTHS) - 2, lev == len(DEPTHS) - 3], [70, 120, 175], 255)
        latb = np.searchsorted(np.array([24., 40, 58]), (dx - D * (1 - np.clip((y - VPY) / (FLOOR - VPY), 1e-3, 1)))
                               / np.clip((y - VPY) / (FLOOR - VPY), 1e-3, 1))
        A = np.where(on_floor, np.minimum(A, np.array([255, 175, 120, 0])[latb]), A)
        c = np.where(self.lamp[..., None], LAMP[self.side > 0], c)
        c = np.where(self.keep[..., 3:] > 0, self.keep[..., :3], c)
        self.alpha = np.where(self.a > 0, A, 0)
        self.col = c

    def rgba(self):
        img = np.zeros((self.h, XW, 4), np.float32)
        img[..., :3] = np.clip(np.round(self.col), 0, 255)
        img[..., 3] = self.alpha
        img[img[..., 3] == 0] = 0
        if self.side > 0:
            img = img[:, ::-1]
        return img


@functools.lru_cache(None)
def wall(side):
    w = Wall(side)
    w.paint()
    w.light()
    w.finish()
    return w.rgba()


def pieces(side):
    """The wall cut into its near and far pieces, each cropped to what it holds: [(image, x, y)] with x from the
    corner into the lane (on the right, the piece's right edge from the corner) and y in the frame."""
    img = wall(side)
    out = []
    for a, b in ((0, N), (N, XW)):
        sl = img[:, a:b] if side < 0 else img[:, XW - b:XW - a]
        rows = np.where(sl[..., 3].max(1) > 0)[0]
        r0, r1 = rows[0], rows[-1] + 1
        out.append((sl[r0:r1], a, YT + r0))
    return out



# ------------------------------------------------------------------ the signs that hang on the side walls
# Blade signs stand out from the wall at right angles, so they face us square: each is drawn flat, at the size its
# depth gives it (the strike of the font chooses that: 16 px near, 14, 13, then 10 far), placed where its depth and
# its distance out from the wall put it, on two brackets. Japanese words carry kana (a word of kanji alone reads as
# Chinese); English is in capitals. MS Gothic's own one-bit strikes (tools: work-round8/stageA/gl.py), pasted here so
# that the build needs no font.
GLYPHS = {
    (16, 'ア'): ('#############', '............#', '...........#.', '......#...#..', '......#..#...', '......#.#....', '......#......', '......#......', '.....#.......', '.....#.......', '....#........', '...#.........'),
    (16, 'イ'): ('...........#', '..........#.', '.........#..', '........#...', '.......#....', '.....###....', '....#..#....', '..##...#....', '##.....#....', '.......#....', '.......#....', '.......#....', '.......#....'),
    (16, 'ス'): ('.#########...', '.........#...', '.........#...', '........#....', '........#....', '.......#.....', '.......#.....', '......#.#....', '.....#...#...', '....#.....#..', '..##.......#.', '##..........#'),
    (16, 'で'): ('.....########', '#####...##...', '.......#....#', '......#...#.#', '.....#....#..', '.....#.......', '....#........', '....#........', '....#........', '....#........', '.....#.......', '.....##......', '.......####..'),
    (16, 'ん'): ('.....#.......', '.....#.......', '....#........', '....#........', '...#.........', '...#.........', '..#..........', '..####.......', '.##...#......', '.#....#.....#', '.#.....#....#', '#......#....#', '#......#...#.', '#.......###..'),
    (16, 'き'): ('......#......', '......#..###.', '.########....', '.......#.....', '.......#..###', '##########...', '........#....', '.........#...', '...########..', '..#.......#..', '.#...........', '.#...........', '..#..........', '...#######...'),
    (14, 'メ'): ('........#', '........#', '........#', '.......#.', '..##...#.', '....#.#..', '.....#...', '....#.#..', '...#...#.', '..#......', '##.......'),
    (14, 'ガ'): ('...#....#.#', '...#....#.#', '...#.......', '##########.', '...#.....#.', '...#.....#.', '...#.....#.', '...#.....#.', '..#......#.', '..#......#.', '.#.......#.', '#.....###..'),
    (14, 'ネ'): ('.....#.....', '.....#.....', '.....#.....', '.########..', '........#..', '.......#...', '......#....', '.....#.....', '...###.##..', '###..#...##', '.....#.....', '.....#.....', '.....#.....'),
    (14, 'く'): ('.....#.', '....#..', '...#...', '..#....', '.#.....', '#......', '#......', '.##....', '...#...', '....#..', '.....#.', '......#'),
    (14, 'す'): ('.......#....', '.......#....', '############', '.......#....', '.......#....', '....####....', '...#...#....', '...#...#....', '...#..##....', '....##.#....', '.......#....', '......#.....', '....##......'),
    (14, 'り'): ('.......#', '#......#', '#......#', '#......#', '#......#', '#.#....#', '#.#....#', '.#.....#', '......#.', '......#.', '....##..', '..##....'),
    (13, 'B'): ('####.', '#...#', '#...#', '#...#', '####.', '#...#', '#...#', '#...#', '#...#', '####.'),
    (13, 'O'): ('..##..', '.#..#.', '#....#', '#....#', '#....#', '#....#', '#....#', '#....#', '.#..#.', '..##..'),
    (13, 'K'): ('#...#.', '#...#.', '#..#..', '#..#..', '#.#...', '#.#...', '##.#..', '#...#.', '#...#.', '#....#'),
    (13, 'S'): ('.###.', '#...#', '#...#', '#....', '.##..', '...#.', '#...#', '#...#', '#...#', '.###.'),
    (12, 'F'): ('#####', '#....', '#....', '#....', '####.', '#....', '#....', '#....', '#....'),
    (12, 'L'): ('#....', '#....', '#....', '#....', '#....', '#....', '#....', '#....', '#####'),
    (12, 'O'): ('.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'),
    (12, 'W'): ('#.#.#', '#.#.#', '#.#.#', '#.#.#', '#.#.#', '.#.#.', '.#.#.', '.#.#.', '.#.#.'),
    (12, 'E'): ('#####', '#....', '#....', '#....', '####.', '#....', '#....', '#....', '#####'),
    (12, 'R'): ('####.', '#...#', '#...#', '#...#', '####.', '#..#.', '#...#', '#...#', '#...#'),
    (10, 'と'): ('.#....', '.#....', '.#....', '.#..##', '..##..', '.#....', '#.....', '#.....', '.#####'),
    (10, 'け'): ('#.....#.', '#.....#.', '#..#####', '#.....#.', '#.....#.', '#.....#.', '#.....#.', '#....#..', '...##...'),
    (10, 'い'): ('#.......', '#.....#.', '#.....#.', '#......#', '#......#', '#......#', '#..#....', '.##.....'),
}

# (side, depth, out from the wall, top in the frame, text, up or across, colours, strike, group: 1 near, 2 far)
SIGNS = (
    (-1, 26, 4, 150, "アイス", "up", art.PK, 16, 1),        # ice cream
    (-1, 104, 4, 206, "メガネ", "up", art.CY, 14, 1),       # spectacles
    (-1, 200, 4, 282, "BOOKS", "across", art.VI, 13, 2),
    (-1, 320, 4, 318, "とけい", "up", art.LN, 10, 2),      # clocks and watches: amber, small, far
    (1, 34, 4, 122, "でんき", "up", art.CY, 16, 1),        # electrical goods
    (1, 132, 4, 200, "くすり", "up", art.JD, 14, 1),       # a chemist's
    (1, 236, 4, 292, "FLOWER", "across", art.PK, 12, 2),
)


def plate(text, way, rp, size):
    """A sign: a dark plate, a tube round its edge in the darker tone, the characters in the bright middle tone,
    each centred in a cell of the word's largest glyph."""
    gl = [GLYPHS[(size, ch)] for ch in text]
    cw, ch_ = max(len(g[0]) for g in gl), max(len(g) for g in gl)
    n = len(gl)
    gap = 2 if way == "up" else 1
    w, h = (cw + 4, ch_ * n + gap * (n - 1) + 4) if way == "up" else (cw * n + gap * (n - 1) + 4, ch_ + 4)
    img = art.blank(w, h)
    art.box(img, 0, 0, w, h, rp[1] * .7 + art.PLATE * .3)
    art.box(img, 1, 1, w - 1, h - 1, art.PLATE)
    for i, g in enumerate(gl):
        gx = (cw - len(g[0])) // 2
        gy = (ch_ - len(g)) // 2
        x, y = (2 + gx, 2 + i * (ch_ + gap) + gy) if way == "up" else (2 + i * (cw + gap) + gx, 2 + gy)
        art.stamp(img, art.pix(g, {"#": rp[3]}), x, y)
    return img


@functools.lru_cache(None)
def signs(side, group, part=0):
    """The signs of one side and group as one sprite (part 0), with their brackets, the glow round each plate and
    the light each sheds on the wall behind it; their broken streaks on the wet floor as another (part 1: one sprite
    for both would be tall and mostly empty, and every pixel of a sprite costs drawing time, seen or not); and the
    sprite's place (x from the corner into the lane, on the right the sprite's left edge from the corner; y in the
    frame)."""
    items = [sg for sg in SIGNS if sg[0] == side and sg[8] == group]
    split = 0
    W, H = 200, 460
    oy = 110
    img = art.blank(W, H)
    glow = np.zeros((H, W, 4), np.float32)
    for _, d, out, top, text, way, rp, size, _ in items:
        s = Z0 / (Z0 + d)
        im = plate(text, way, rp, size)
        if side > 0:
            im = im[:, ::-1]
        ph, pw = im.shape[:2]
        x0, y0 = int(round(at(d, out))), top - oy
        wx = int(np.floor(at(d)))
        # the light it sheds: round the plate (two steps of the dark tone), on the wall behind the brackets, and its
        # streak on the floor under it
        yy, xx = np.mgrid[0:H, 0:W]
        ex = np.maximum(np.maximum(x0 - xx, xx - (x0 + pw - 1)), 0)
        ey = np.maximum(np.maximum(y0 - yy, yy - (y0 + ph - 1)), 0)
        r = np.hypot(ex, ey)
        by = BAYER[yy % 4, xx % 4]
        a = np.where(r <= 1, 120, np.where((r <= 3) & (by < .55 - (r - 1) * .18), 70, 0))
        wall = (np.abs(xx - wx - 2) <= 2 + (yy - y0) * 0) & (yy >= y0 - 3) & (yy < y0 + ph + 3) & (by < .4)
        a = np.where(wall & (a == 0), 70, a)
        fy = int(np.floor(Y(FLOOR, s))) - oy
        cx = x0 + pw // 2
        streak = (np.abs(xx - cx) <= (1 if pw > 14 else 0)) & (yy >= fy + 1) & (yy < min(fy + 1 + int(26 * s), int(FLOOR) - oy)) & ((yy - fy) % 3 != 0)
        a = np.where(streak & (a == 0), np.where(yy - fy < 8, 120, 70), a)
        sel = a > glow[..., 3]
        glow[sel, :3] = rp[1]
        glow[sel, 3] = a[sel]
        # the brackets: two arms from the wall to the plate, and their plates on the wall
        for by_ in (y0 + 2, y0 + ph - 3):
            art.box(img, wx, by_, x0, by_ + 1, art.MT[2])
            art.box(img, wx - 1, by_ - 1, wx + 1, by_ + 2, art.MT[3])
        art.stamp(img, im, x0, y0)
        split = max(split, y0 + ph + 4)
    out = glow.copy()
    sel = img[..., 3] > 0
    out[sel] = img[sel]
    out[split:] = 0 if part == 0 else out[split:]
    out[:split] = out[:split] if part == 0 else 0
    cols = np.where(out[..., 3].max(0) > 0)[0]
    rows = np.where(out[..., 3].max(1) > 0)[0]
    c0, c1, r0, r1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
    out = out[r0:r1, c0:c1]
    if side > 0:
        out = out[:, ::-1]
        return out, -int(c1), oy + int(r0)
    return out, int(c0), oy + int(r0)


# ------------------------------------------------------------------ round 8, stage B: the lane's light, in wide columns
# Stage A kept the side walls dark so that the text has a calm ground; but where a wall lies beside the text column and
# not behind it (a wide column) the lane may have its neon back. LitWall is the same wall with more of it lit: more
# rooms lit, and brighter (teal, violet, pink behind blinds or bars), a pink tube along a ledge and an upright tube on
# the left, an arrow and an upright tube on the right, the light of the front's signs falling more strongly on its first
# stretch, and on the right the tile joints further in. The pixels in which it differs from the plain wall make an
# overlay, cut at LIGHT_W into a near piece (class w1) and a far one (w2), so that each shows only where it lies beside
# the text. Crisp and still, they cost almost nothing to draw.
LIGHT_W = (86, 150)      # the overlay's near piece is dx 0 .. 86 from the corner, its far piece 86 .. 150
HALO = (14, 12, .5)      # the near signs' light on the wall: how far it reaches beyond the plate across and up and down,
                         # and how strong it is at the plate


class LitWall(Wall):
    LITC = {"litT": (64, 214, 214), "litV": (156, 116, 255), "litP": (236, 76, 158), "litJ": (48, 188, 118)}
    LIT = dict(Wall.LIT)
    LIT.update({(-1, 3, 0): "litVr", (-1, 1, 1): "litTr", (-1, 2, 5): "litPb",
                (1, 3, 0): "litTb", (1, 1, 1): "litPb", (1, 2, 4): "litVr"})
    RIMG = 1.6                   # (the whole light stronger, GAIN, cost 2.7 KB; joints further in, TILES, 1 KB)
    # neon without words: (ramp, points as (depth, height at the corner)), in the wall's own drawing (the left's way)
    TUBES = {-1: ((art.PK, ((8, UP[2] + 73), (150, UP[2] + 73))),                       # along the ledge
                  (art.CY, ((70, UP[3] + 14), (70, UP[3] + 66)))),                       # upright, between windows
             1: ((art.PK, ((66, UP[1] + 38), (96, UP[1] + 38), (86, UP[1] + 28), (96, UP[1] + 38), (86, UP[1] + 48))),
                 (art.VI, ((150, UP[2] + 12), (150, UP[2] + 66))),
                 (art.CY, ((10, UP[3] + 73), (120, UP[3] + 73))))}

    def paint(self):
        super().paint()
        for rp, pts in self.TUBES[self.side]:
            self.tube(rp, pts)

    def light(self):
        """... and round each near hanging sign its light on the wall, wider than the glow painted with the sign: an
        oval of its colour falling off in flat steps with a checker between them, spared the lane's shadow like the
        lit rooms (painted here, crisp: four soft images cost drawing time in every frame)."""
        super().light()
        yy, xx = np.mgrid[0:self.h, 0:XW] + .5
        by = BAYER[np.arange(self.h)[:, None] % 4, np.arange(XW)[None, :] % 4]
        for sd, d, out, top, text, way, rp, size, g in SIGNS:
            if sd != self.side or g != 1:
                continue
            ph, pw = plate(text, way, rp, size).shape[:2]
            cx, cy = round(at(d, out)) + pw / 2, top + ph / 2 - YT
            r = np.hypot((xx - cx) / (pw / 2 + HALO[0]), (yy - cy) / (ph / 2 + HALO[1]))
            f = np.floor(HALO[2] * np.clip(1 - r, 0, 1) / .08 + by) * .08
            on = (f > 0) & (self.a > 0)
            self.c = np.where(on[..., None], self.c * (1 - f[..., None]) + np.array(rp[1], np.float32) * f[..., None] * 1.6, self.c)
            self.lit |= on

    def tube(self, rp, pts):
        """A tube of neon along a polyline on the wall, one pixel wide, with a pixel of its light round it."""
        on = set()
        for (d0, h0), (d1, h1) in zip(pts, pts[1:]):
            for t in np.linspace(0, 1, 400):
                d, h = d0 + (d1 - d0) * t, h0 + (h1 - h0) * t
                i = int(np.floor(at(d)))
                on.add((self.row(h, Z0 / (Z0 + d)), i))
        for r, i in on:
            for rr_, ii in ((r - 1, i), (r + 1, i), (r, i - 1), (r, i + 1)):
                if (rr_, ii) not in on and 0 <= rr_ < self.h and 0 <= ii < XW:
                    self.put(rr_, ii, self.c[rr_, ii] * .45 + rp[2] * .55, True)
        for r, i in on:
            self.put(r, i, rp[3], True)


@functools.lru_cache(None)
def lit_wall(side):
    w = LitWall(side)
    w.paint()
    w.light()
    w.finish()
    return w.rgba()


@functools.lru_cache(None)
def light_overlay(side, part):
    """The near (part 0) or far (part 1) piece of the overlay: what LitWall changes on the plain wall, cropped; and
    its place (x from the corner into the lane, on the right the piece's left edge from the corner; y in the frame)."""
    base, lit = wall(side), lit_wall(side)
    diff = np.abs(lit - base).max(-1) > 0
    a, b = (0, LIGHT_W[0]) if part == 0 else LIGHT_W
    ov = np.where(diff[..., None], lit, 0)
    ov = ov[:, a:b] if side < 0 else ov[:, XW - b:XW - a]
    cols = np.where(ov[..., 3].max(0) > 0)[0]
    rows_ = np.where(ov[..., 3].max(1) > 0)[0]
    c0, c1, r0, r1 = cols[0], cols[-1] + 1, rows_[0], rows_[-1] + 1
    out = ov[r0:r1, c0:c1]
    x = a + c0 if side < 0 else -(b - c0)
    return out, int(x), int(YT + r0)


if __name__ == "__main__":
    from PIL import Image
    d = pathlib.Path(__file__).parent / "work-round8" / "stageA"
    d.mkdir(parents=True, exist_ok=True)
    for side in (-1, 1):
        im = art.to_img(wall(side))
        bg = Image.new("RGBA", im.size, tuple(int(v) for v in L) + (255,))
        bg.alpha_composite(im)
        bg = bg.convert("RGB")
        bg.save(d / f"side{'L' if side < 0 else 'R'}.png")
        bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST).crop((0, 1500, bg.width * 3, bg.height * 3)).save(d / f"side{'L' if side < 0 else 'R'}3.png")
    for side in (-1, 1):
        for g in (1, 2):
            im, x, y = signs(side, g)
            print("signs", side, g, im.shape, x, y)
            pic = art.to_img(im)
            bg = Image.new("RGBA", pic.size, tuple(int(v) for v in L) + (255,))
            bg.alpha_composite(pic)
            bg.convert("RGB").resize((pic.width * 4, pic.height * 4), Image.NEAREST).save(d / f"signs{side}{g}.png")
    print("ok")
