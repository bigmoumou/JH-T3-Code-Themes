# -*- coding: utf-8 -*-
"""The night sky and the sea of Corsair Cove, as two small smooth pictures.

Everything that stands in the picture is pixel art (art.py), stored losslessly. What lies behind it is painted here
instead, smooth and small; the build stores it with loss (AVIF) and draws it enlarged K times, so that it is out of
focus and the same sharpness in every window. (Fine sprites before a soft painted distance: the look the user chose
for Pillars of Kings, 2026-11-16.)

  sky()   tied to the column's top left corner, SKY art pixels: a deep sky that is darkest at the top; the moon's
          corona and its broad glow round MOON (the moon itself is a sprite, drawn over it); broken cloud lit by the
          moon, with bright thin edges toward it, dark bodies and gaps of clear sky, thinner and darker away from it;
          low thin streaks of stratus toward the horizon; high at the right, far from the moon, a faint cloud of stars
          (star_cloud(); the scene's crisp stars crowd into it). Only the top 220 art pixels show in the smaller
          reference window: they are composed first; below them the sky goes on calmly for taller windows, nearly one colour, so
          that the horizon, wherever it falls, meets the same sky. The middle of the column carries text over a dark
          scrim: nothing strong there.
  sea()   tied to the horizon and the left edge, SEA art pixels: dark water, paler at its far end, where it gives back
          the sky's light (more of it under the moon), and paler over its far third; long swells that show at a
          glance (round 6: the eye must see water wherever it looks): two trains running a little across each other,
          so that a crest is long where they meet and breaks off where they part, gathered in sets with calm water
          between, closer together toward the horizon; each with a long slope that grows lighter up to its crest and
          a darker trough on the side toward us; dimmer in the nearest quarter. A broad soft column of moonlight under
          the moon widens toward us and is broken by the swells.

Both are painted SS times larger than stored and averaged down, so nothing is jagged. Nothing in them is finer than
the codec keeps at about a quarter of a bit a pixel.

  python paint.py            writes work-round6/painted-sky.png, painted-sea.png and painted-view.png (both as the
                             smaller reference window shows them, 736 x 500 art pixels)
"""
import pathlib

import numpy as np
from PIL import Image

OUT = pathlib.Path(__file__).parent
K = 2.5                  # one pixel of either picture is drawn K art pixels wide and high
SS = 2                   # painted this many times larger, then averaged down
MOON = (112., 82.)       # the middle of the moon, in art pixels from the column's top left (build_theme.MOON)
MOON_R = 18.             # its radius
SKY = (1280, 565)        # art pixels: the widest column, and down past the horizon of the tallest window (563)
SEA = (1280, 718)        # art pixels below the horizon: .56 of the tallest window (1280)
STARS_CLEAR = .18        # a star is drawn only where the cloud cover (sky_cover) is below this


def _h(ix, iy, seed):
    v = np.sin(ix * 127.1 + iy * 311.7 + seed * 19.19) * 43758.5453
    return v - np.floor(v)


def noise2(x, y, seed=0):
    x, y = np.asarray(x, np.float64), np.asarray(y, np.float64)
    xi, yi = np.floor(x), np.floor(y)
    fx, fy = x - xi, y - yi
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = (1 - ux) * _h(xi, yi, seed) + ux * _h(xi + 1, yi, seed)
    b = (1 - ux) * _h(xi, yi + 1, seed) + ux * _h(xi + 1, yi + 1, seed)
    return ((1 - uy) * a + uy * b).astype(np.float32)


def fbm2(x, y, octaves=4, seed=0, gain=.5):
    s, tot, a, f = 0., 0., 1., 1.
    for o in range(octaves):
        s = s + a * noise2(x * f, y * f, seed + 7 * o)
        tot += a
        a *= gain
        f *= 2.
    return s / tot


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    """From a to b by t (t a number, or a field without the channels' axis)."""
    t = np.asarray(t, np.float32)
    return a * (1 - t[..., None]) + b * t[..., None] if t.ndim else a * (1 - t) + b * t


def c(*v):
    return np.array(v, np.float32) / 255


def ramp(stops, t):
    """A colour for each value of t, from (t, colour) stops."""
    t = np.asarray(t, np.float32)
    out = np.zeros(t.shape + (3,), np.float32) + stops[0][1]
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        out = np.where((t >= t0)[..., None], mix(c0, c1, (t - t0) / (t1 - t0)) if t1 > t0 else c1, out)
    return out


def down(img, k=SS):
    h, w = img.shape[0] // k * k, img.shape[1] // k * k
    return img[:h, :w].reshape(h // k, k, w // k, k, img.shape[2]).mean((1, 3))


def field(size):
    """Art-pixel coordinates of the centres of the painted (supersampled) pixels."""
    w, h = round(size[0] / K) * SS, round(size[1] / K) * SS
    gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
    return (gx + .5) * K / SS, (gy + .5) * K / SS


def sky_cover(X, Y):
    """The broken cloud: how much of the sky it covers (0..1) and how thick it is (0..1) at art pixel (X, Y)."""
    mx, my = MOON
    r = np.hypot(X - mx, (Y - my) * 1.3)
    wx = X + 60 * (fbm2(X / 260., Y / 90., 3, 5) - .5)                       # the field is warped, so no row is straight
    wy = Y + 22 * (fbm2(X / 200. + 3, Y / 70., 3, 6) - .5)
    n = fbm2(wx / 150., wy / 42., 5, 11)
    # where cloud lies: most of it round the moon's height and to its right, a clearing about the moon itself, less
    # toward the right and toward the zenith; low down it gives way to the stratus
    thr = (.47 + .12 * smooth((X - 300) / 600.) + .12 * smooth((36 - Y) / 36.) + .2 * smooth((Y - 200) / 70.)
           + .3 * np.exp(-(r / 44.) ** 2))
    cover = smooth((n - thr) / .09)
    thick = smooth((n - thr - .06) / .14)
    return cover, thick, n, thr


def sky():
    X, Y = field(SKY)
    mx, my = MOON
    r = np.hypot(X - mx, Y - my)
    img = ramp(((0, c(4, 7, 19)), (70, c(7, 12, 31)), (160, c(11, 21, 47)), (230, c(14, 27, 57)), (563, c(17, 32, 65))), Y)
    # a deep sky that is not one gradient: broad, faint unevenness
    img = img * (.9 + .2 * fbm2(X / 300., Y / 160., 3, 2))[..., None]
    # the moon's light in the air: a broad glow, the corona close round it, and a faint warm ring
    broad = .2 * np.exp(-r / 95.) + .06 * np.exp(-r / 300.)
    corona = .5 * np.exp(-np.clip(r - MOON_R, 0, None) / 13.)
    ring = .035 * np.exp(-((r - 58.) / 9.) ** 2)
    img = img + c(70, 100, 160) * broad[..., None] + c(160, 186, 228) * corona[..., None] + c(150, 130, 120) * ring[..., None]

    # broken cloud
    cover, thick, n, thr = sky_cover(X, Y)
    dx, dy = mx - X, my - Y
    d = np.maximum(np.hypot(dx, dy), 1e-3)
    step = 7.
    n2 = sky_cover(X + dx / d * step, Y + dy / d * step)[2]
    toward = smooth((n - n2) / .05)                                         # the side of a cloud that faces the moon
    near = np.exp(-r / 85.) + .2 * np.exp(-r / 260.)                        # how much moonlight reaches it
    body = mix(c(6, 10, 23), c(16, 22, 42), smooth((r - 60) / 220.) * .6)
    edge = cover * (1 - .85 * thick) * toward                               # thin, and facing the moon
    lit = mix(body, c(206, 218, 240), np.clip(edge * near * 2.6, 0, 1) ** 1.2)
    # thin cloud lets the sky through; away from the moon it thins out further and goes darker
    a = cover * (.6 + .38 * thick) * (.5 + .5 * np.exp(-r / 260.))
    img = mix(img, lit, a)

    # low stratus: long thin streaks toward the horizon, faintly lit from above
    s = fbm2(X / 380. + .3 * fbm2(X / 200., Y / 40., 2, 33), Y / 14., 4, 31)
    band = smooth((Y - 160) / 50.) * smooth((360 - Y) / 90.)
    st = smooth((s - .6) / .12) * band * .32
    img = mix(img, c(26, 38, 68) + c(30, 40, 60) * np.exp(-r / 160.)[..., None], st)

    # high at the right, far from the moon, a faint cloud of stars: a band across the sky with darker lanes of dust
    # in it, where the cloud cover leaves the sky clear (the crisp stars of the scene crowd into it)
    cover0 = sky_cover(X, Y)[0]
    img = img + c(52, 62, 100) * (star_cloud(X, Y) * (1 - cover0))[..., None]

    img = 1 - np.exp(-img * 1.02)                                            # a roll-off instead of clipping
    return down(np.clip(img, 0, 1))


def star_cloud(X, Y):
    """How thick the faint cloud of stars high at the right is (0..about .5) at art pixel (X, Y)."""
    d = (Y - 22 - (1230 - X) * .14) / 30.                                   # across the band, which falls to the left
    along = smooth((X - 640) / 260.) * smooth((1300 - X) / 120.)
    lanes = smooth((fbm2(X / 70., Y / 30., 3, 61) - .38) / .25)            # the dust lanes
    return .48 * np.exp(-d * d) * along * (.35 + .65 * lanes) * (.7 + .3 * fbm2(X / 25., Y / 12., 2, 62))


def stars_ok(x, y):
    """Is the art pixel (x, y) clear enough of cloud and of the moon's glow for a star?"""
    X, Y = np.array([float(x)]), np.array([float(y)])
    cover = sky_cover(X, Y)[0][0]
    return cover < STARS_CLEAR and np.hypot(x - MOON[0], y - MOON[1]) > 70


def sea():
    X, Y = field(SEA)
    mx = MOON[0]
    # dark water, darker toward the foreground
    img = ramp(((0, c(20, 37, 70)), (12, c(15, 29, 56)), (50, c(10, 21, 42)), (120, c(8, 17, 35)), (170, c(8, 17, 35)), (260, c(6, 14, 30)),
                (400, c(4, 10, 21)), (718, c(3, 7, 15))), Y)
    # the far third gives back the sky's light: paler, the more so toward the moon
    far = np.exp(-Y / 80.) * (.75 + .25 * np.exp(-((X - mx) / 200.) ** 2))
    img = img + c(12, 19, 33) * far[..., None]
    # the swells: long, closer together toward the horizon, never quite straight. Two trains that run a little across
    # each other, so that a crest is long where they meet and breaks off where they part; and gathered in sets (where
    # the set is weak the water is calm). Each has a long slope that faces the sky and the moon and grows lighter up
    # to its crest, then falls into a darker trough on the side toward us
    def train(k, tilt, seed):
        ph = k * np.sqrt(Y + 24.) + 1.1 * fbm2(X / 260., Y / 90., 3, seed) + X * tilt
        f = ph - np.floor(ph)                                               # 0 just under a crest, 1 at the next one
        return smooth((f - .1) / .8) * (1 - smooth((f - .92) / .08))        # 0 in the trough, 1 just below the crest
    slope = np.sqrt(train(1.35, 1 / 1500., 41) * train(1.35 * 1.07, -1 / 1100., 42))
    sets = smooth((fbm2(X / 240., Y / 60., 3, 51) - .36) / .3)
    near = smooth((Y - 4) / 26.) * (1 - .6 * smooth((Y - 250) / 170.))      # none at the very edge; the nearest dim
    amp = (.15 + .85 * sets) * near
    toward = .75 + .25 * np.exp(-((X - mx) / 260.) ** 2)                      # the slopes toward the moon are lit more
    img = img * (1 + .5 * amp * (slope - .4))[..., None] + c(8, 13, 23) * (amp * toward * slope ** 3)[..., None]
    swell = slope
    # the very far end, a thin bright line of the sky, more under the moon
    echo = np.exp(-Y / 14.) * (.05 + .12 * np.exp(-((X - mx) / 150.) ** 2))
    img = img + c(90, 120, 180) * echo[..., None]
    # the column of moonlight: widens toward us, broken by the swells and by patches of calmer water
    hw = 9. + .33 * Y
    across = np.exp(-((X - mx + 6 * (fbm2(Y / 30., 0 * Y, 2, 43) - .5)) / hw) ** 2)
    strength = (.4 * smooth(Y / 6.) * np.exp(-Y / 200.) + .07 * np.exp(-Y / 700.))
    gx, gy = 22. + .12 * Y, 7. + .05 * Y                                   # the patches grow toward us
    broken = (.45 + .55 * swell) * (.15 + 1.1 * smooth((fbm2(X / gx, Y / gy, 3, 47) - .42) / .3))
    img = img + c(96, 126, 178) * (across * strength * np.clip(broken, 0, 1.2))[..., None]
    img = 1 - np.exp(-img * 1.02)
    return down(np.clip(img, 0, 1))


def to_img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), "RGB")


def view(sk, se, w=736, h=500, k=K):
    """Both pictures as a column of w x h art pixels shows them (one art pixel = one pixel here)."""
    z = round(h * .44)
    a = to_img(sk).resize((round(sk.shape[1] * k), round(sk.shape[0] * k)), Image.BILINEAR)
    b = to_img(se).resize((round(se.shape[1] * k), round(se.shape[0] * k)), Image.BILINEAR)
    out = Image.new("RGB", (w, h))
    out.paste(a.crop((0, 0, w, z)), (0, 0))
    out.paste(b.crop((0, 0, w, h - z)), (0, z))
    return out


if __name__ == "__main__":
    work = OUT / "work-round6"
    work.mkdir(parents=True, exist_ok=True)
    sk, se = sky(), sea()
    to_img(sk).save(work / "painted-sky.png")
    to_img(se).save(work / "painted-sea.png")
    view(sk, se).resize((1472, 1000), Image.NEAREST).save(work / "painted-view.png")
    print("sky", sk.shape, "sea", se.shape)
