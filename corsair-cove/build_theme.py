# -*- coding: utf-8 -*-
"""Corsair Cove theme for T3 Code: a pixel-art night sea of pirates, sky above and sea below.

Writes next to this file
  theme.json   - the theme (id: corsair-cove); copy it to ~/.t3/userdata/themes/corsair-cove.json
  scene.svg    - the scene on its own
  mock.html    - a rough stand-in for the T3 layout, for offline screenshots
  sheet.png    - the lossless sprite sheet as embedded

How it is put together
  In front, pixel art: art.py paints every sprite procedurally. They are packed into one lossless WebP sheet that is
  embedded in the SVG; each sprite is a small nested <svg> window onto that sheet, and frame animation slides the
  sheet behind the window. A second tiny sheet holds what is stretched smoothly: a thin cloud, fog, the haze on the
  horizon, a far shore, the ghost ship and the discs of light.
  Behind, a painted distance (round 6, 2026-11-19; the look the user chose for Pillars of Kings): paint.py paints the
  night sky and the sea as two small smooth pictures, stored with loss as AVIF (fit(): both together in PICS_ROOM
  bytes) and drawn paint.K times enlarged with plain bilinear filtering, so that they are out of focus and equally
  sharp in every window. The sky hangs from the column's top left corner, the sea from the horizon and the left edge.

The picture (round 2: the open sea on the left, the shore with the old port on the right)
  The horizon is at 44 % of the height, whatever the size of the chat column. It is night and the night is dark:
  what gives no light is dark and cool, so that fire shows.
    sky       painted: a deep sky, the moon's corona and broad glow, broken cloud lit by the moon (bright thin edges
              toward it, dark bodies, gaps of clear sky; thinner and darker away from it), low stratus, and high at
              the right a faint cloud of stars. Over it stars where the sky is clear (more in the right half, crowded
              into the cloud of stars: a sprite of pixels), the cold full moon (a sprite) at the upper left, and two
              thin clouds that drift across slowly, the lower one before the moon now and then. At the upper right,
              about every two minutes, silent lightning flickers twice inside the cloud bank (a faint answer on the
              far water under it), and twice in that time a shooting star falls in the clear sky above it
    horizon   left: open sea; the trader the pirates are fighting, its masts against the sky, a fire in its stern;
              the moon's path on the water runs down from under the moon past it
              middle, farthest off: the skull island, a crag of weathered rock like a great skull, moonlit on its
              left, cracked, between jagged lower crags, a fire burning in each eye, mist round its foot; a pale
              green ghost ship drifts toward it now and then and fades
              right: a far shore, out of focus, with the lights of a town
              a soft band of haze lies on the horizon, over the join of the two painted pictures
    sea       painted: dark water, paler over its far third where it gives back the sky's light, long swells that
              show at a glance (two trains crossing a little, in sets, a lighter slope up to each crest and a darker
              trough), a broad soft column of moonlight under the moon, darker toward us. Over it a sparse field of
              crisp glints over the whole sea, in patches: short ones tied to the horizon, longer ones tied to the
              floor, each a row of four wide tiles drifting at its own pace; the moon's path of dashes in the painted
              column, which glitters (round 7: the user wants it there all the time, sparkling): a steady layer of dim
              dashes, and over it two sets of bright glints that come up, lengthen and go out, each set on a period
              of its own; longer glints in front of the pirate ship glitter in the same way (they ride the swell with
              it); warm glints under the burning planks. Once a minute two dolphins leap across the path one after
              the other, dark against the glitter, and a splash shows where they go in.
              Along the bottom edge two rows of swell with a body (a sheen on the higher crests, a lighter face, a
              dark body, foam only on the highest), no two crests alike, the rowing boat between them
              right, between the far shore and the port: what is left of a ship, adrift in a trail from the upper
              right to the lower left. Four planks still burn (two of them together), each with its flame, its
              light, drifting embers and a reflection on the water; beside them two barrels on their
              sides, lit on the side that faces the fire. Each piece rides the swell at its own pace
    floor     left: the pirates' carrack, near (art.carrack, 170 x 158): a hull of strakes with two wales and a
              sheer, a sterncastle in two steps with mullioned lit windows and a great stern lantern, painted shields
              along the waist, a forecastle over the stem; three masts with tops and yards, shrouds and ratlines;
              dark red sails that belly, with folds, a cold rim where the moon strikes and fire light on their feet
              (they breathe: the ship is three frames in which they fill a little more);
              iron fire baskets (two of their flames move), braziers in the waist, a gun on the forecastle, a few
              men (one walks the waist with a lantern), an anchor, the black flag; its dark shape and its lights
              broken on the water. Its waterline is
              102 above the bottom, so its hull clears the message box in a low window. A shark's fin cruises
              under it; wreckage floats in the corner
              right: the shore with the old port (art.port, 222 x 190), wood on a little stone: a jetty on piles with
              a moored skiff, two lanterns on posts, a boathouse, nets, crates and a barrel; steps up to a terrace of
              cut stone whose quay wall has a flight of steps down to the water, where the rowing boat lands; on the
              terrace the cloaked watchman, a gun, the hoard (an open chest of gold, its glow and glints) and a plank
              tavern (lit windows, a door lantern, a sign, a smoking chimney; now and then its door opens and warm
              light falls on the terrace); a palm leaning over the water; behind
              them a dark hill of rock and scrub, rimmed by the moon, and on it the beacon, an early lighthouse: a
              timber tower of four braced legs on a stone footing, with a ladder, a railed platform, an open fire in
              an iron basket whose light warms the tavern's roof (sparks fly up from it), and the black flag; two
              gulls wheel round it and over the port. The hoard and the watchman's post are within 138 art pixels of
              the right edge. After each signal the watchman walks down to the head of the jetty with his lantern,
              looks out to sea and comes back to his post
              a rowing boat with a lantern carries loot from the ship to the landing steps and goes back (behind the
              message box). Before it sets out the watchman shows his green light twice and the ship answers.
  Every 29 s the pirates fire a gun (a flash, smoke that drifts off), a shot falls by the trader, and later the
  trader fires back; then it is quiet again.

What carries over from the earlier themes
  Everything that must be seen sits near an edge, because the reading column and the frosted message box cover the
  middle (the skull island is the exception the user asked for: it shows through the reading column's scrim, which
  is lighter here than in the other themes). Two windows decide the layout (round 6): a maximised window on a 2560 x 1440
  display at 125 %, 2048 x 1104 CSS px (a column of 1120 x 690 art pixels, about 300 clear at each side), and a smaller
  reference window, 1434 x 801 (736 x 500, 112 clear at each side; the message box covers x 138 to 598 of the lowest 97).
  So what must be seen along the bottom is within 138 of an edge, the ship's hull stands higher than the box, and
  the rowing boat moors and the fin turns within 125 of an edge. Everything that glows is a soft image that fades
  out with no edge. One art pixel is --u CSS px (2, or 1.6 at 125 % display scaling, which the theme's CSS signals
  by making the picture FLAG px taller). The scene's <style> is text inside an XML document, so it must not
  contain "<".

Build budget: 100000 characters of CSS (T3 Code 0.1.11, nightly 20261117.4825; 50000 before it), with T3's restrictions on CSS escapes and URLs.
"""
import base64
import io
import json
import os
import pathlib
import random
import re
import string

import numpy as np
from PIL import Image

import art
import paint

OUT = pathlib.Path(__file__).parent
LIMIT = 100000
W, H = 1280, 720         # the frame the floor is laid out in, and the widest column the tiles cover
FLAG = 10000             # CSS px added to the picture's height at 125 % display scaling, to tell the scene about it
HORIZON = .44            # of the height
TILE = 192               # the water's tiles repeat every so many pixels
SWELL = 705              # y of the nearest water in the floor's frame
SHIP = 618               # y of the pirate ship's waterline: 102 above the bottom, so that its hull clears the
                         # message box in the smaller reference window (1434 x 801)
SHIP_X = 4               # x of its left edge
SHORE = 708              # y of the waterline at the port
BOAT = 108               # seconds for the rowing boat's round
BOAT_SHIP, BOAT_PORT = 106, 106   # where it moors: this far from the left edge, by the ship, and from the right edge, at
                                  # the port's landing steps (within 125 of each edge: clear of the message box)
SIG = BOAT / 2           # ... and for the signal lights: they are shown once before each crossing
DECK, DECK_X = 64, (58, 100)   # seconds for the carrack's deckhand's round, and the ends of his walk (from its stern)
# the watchman's round (SIG seconds, from the moment the boat sets out): when he is where (x in the port, art.PORT,
# and how high he stands: 26 on the terrace, 14 on the jetty); on the way back (from WALK_BACK s) he faces right
WALK = ((0, 100.5, 26), (17, 100.5, 26), (19.5, 88, 26), (22, 79, 14), (34, 8, 14), (40, 8, 14), (50.5, 79, 14),
        (52.5, 88, 26), (SIG, 100.5, 26))
WALK_BACK = 40
DOOR, DOOR_OPEN = 41, 6.5   # seconds between the openings of the tavern's door, and how long it stands open
# gulls: the middle of the ellipse each wheels on (x from the port's right edge, height over the water), its half
# width and half height, half a round in seconds, and its sprite: the one round the beacon flaps, the one wheeling
# wide over the port glides
GULLS = ((-44, 166, 46, 10, 9.5, "Gu"), (-104, 120, 50, 15, 14, "Gg"))
GUN = 29                 # seconds between the pirates' shots
# two dolphins leap across the moon's path once every two guns, LEAP s after a shot, when the guns are quiet (the
# trader's answer is at 11.5 s and its smoke gone by 17 s): where each leaps from, relative to the moon (x, y under
# the horizon), and how long after the first
DOLPHIN, LEAP = 2 * GUN, 21.
PODS = ((-11, 41, 0), (-13, 43, .5))
# the sky's events, on a round of four guns (116 s) and in its quiet moments (no gun, no dolphins): silent
# lightning inside the cloud bank at the upper right (two flickers, each as [on, off] in s), and
# two shooting stars in the clear sky over it, each (when, from where, to where) relative to the right edge
STORM = 4 * GUN
FLASH = 50.
FLICKERS = ((0, .09), (.24, .46))
METEORS = ((65, (-34, 8), (-80, 27)), (108, (-62, 4), (-104, 20)))
MOON = (112, 82)         # the middle of the moon
PICS_ROOM = 8000         # bytes for the two painted pictures together (the sky and the sea, AVIF)
SKY_SHARE = .62          # ... of which the sky's first share (the leftover goes to whichever can take a step)
CLOUD = 170              # a drifting cloud starts and ends this far outside the column (half its width, and a little)
assert MOON == paint.MOON
# for measuring what each thing costs to draw (tools/trace.py): CORSAIR_WITHOUT=sky,sea,clouds,haze,far,warm (and
# sails,deck,door,sparks,watch,gulls,dolphins,sky7,narrow: the things of round 7 but the glitter; without watch the watchman
# stands at his post, without narrow the trader and the port keep their places in every window) leaves those out,
# and CORSAIR_OUT=name.json writes only that theme file (round 7 kept a build per part this way)
WITHOUT = set(filter(None, os.environ.get("CORSAIR_WITHOUT", "").split(",")))


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    if s.startswith("0."):
        s = s[1:]
    elif s.startswith("-0."):
        s = "-" + s[2:]
    return s or "0"


def webp(img):
    b = io.BytesIO()
    img.save(b, "WEBP", lossless=True, quality=100, method=6)
    return b.getvalue()


def avif(a, quality, speed=1):
    """A painted picture (colour, 0..1) stored with loss, as AVIF."""
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), "RGB")
    b = io.BytesIO()
    im.save(b, "AVIF", quality=quality, speed=speed)
    return b.getvalue()


def fit(pics, room, share):
    """The two pictures at the highest qualities whose bytes fit in `room` together: each first in its share, then
    whatever is left goes to the one with the lower quality, a step at a time. Returns [(quality, bytes), ...]."""
    def best(a, r, lo=2, hi=90):
        out = (1, avif(a, 1))
        while lo <= hi:
            q = (lo + hi) // 2
            d = avif(a, q)
            if len(d) <= r:
                out, lo = (q, d), q + 1
            else:
                hi = q - 1
        return out
    res = [best(pics[0], room * share), best(pics[1], room * (1 - share))]
    while True:
        i = 0 if res[0][0] <= res[1][0] else 1
        d = avif(pics[i], res[i][0] + 1)
        if len(d) - len(res[i][1]) + sum(len(r[1]) for r in res) > room:
            return res
        res[i] = (res[i][0] + 1, d)


def pc(seconds, of, digits=1):
    """A moment in a cycle, as a keyframe percentage (to a tenth of a per cent, or finer for quick flickers)."""
    return n(round(seconds / of * 100, digits)) + "%"


STYLE = (
    # the window, which the scene follows: one art pixel is --u CSS px, the column is --w art pixels wide and --h
    # high
    "svg{--e:ease-in-out infinite alternate;--u:2;--H:100vh;"
    "--w:calc(100vw/var(--u));--h:calc(var(--H)/var(--u))}"
    f"@media (height>{FLAG - 1000}px){{svg{{--u:1.6;--H:calc(100vh - {FLAG}px)}}}}"
    # everything is drawn in art pixels, inside the group of this class. (--q, where in its cycle an animation
    # starts, is 0 unless an element says otherwise)
    ".S{scale:var(--u);--q:0s}"
    # tied to the floor (its 720-pixel frame moves down until its bottom meets the column's), to the horizon, to the
    # right edge, and to the middle
    f".F{{translate:0 calc(var(--h) - {H}px)}}.Z{{translate:0 calc(var(--h)*{n(HORIZON)})}}.R{{translate:var(--w)}}.C{{translate:calc(var(--w)/2)}}"
    # frame animation: slide the sheet behind the sprite's window, back and forth over three frames. Animated sprites
    # are in the sheet's first column, so the <use> that shows the sheet through their window is the one without an x.
    # Their frames sit art.PITCH apart; a wider sprite's further (art.pitch()), with keyframes of its own, r<pitch>,
    # that Scene.build() adds. (Not one rule with the distance as a custom property: a var() in keyframes costs style
    # work for every frame animation in every frame, a tenth of all the style work here)
    "[href='#s']:not([x]){animation:r var(--p,.29s) var(--q) steps(3,jump-none) infinite alternate}"
    f"@keyframes r{{to{{translate:-{art.PITCH * 2}px}}}}"
    ".m{scale:-1 1}"
    # the water drifts: every layer of it slides by one tile and starts again, which does not show; the layers go at
    # different speeds, so that the streaks of one pass those of another and the pattern never stands still
    f".w{{animation:w var(--t) linear infinite,v var(--b,7s) var(--e)}}@keyframes w{{to{{translate:calc(-1 * var(--step,{TILE}px))}}}}"
    # a thin cloud drifts across from the right, before the moon now and then, and stays away a while
    # (every @keyframes needs a name of its own: of two with one name the later one wins, for every rule that uses
    # the name. Round 6 had the clouds on the rowing boat's keyframes and the moon's path on the ghost ship's, which
    # made the path come and go; check() refuses that now)
    f".c{{animation:d var(--t) var(--q) linear infinite}}@keyframes d{{0%{{translate:calc(var(--w) + {CLOUD}px)}}60%,to{{translate:-{CLOUD}px}}}}"
    # ... and every layer also rises and falls a little, each at its own pace (--b): the sea heaves
    "@keyframes v{to{transform:translateY(3px)}}"
    # breathing light, over --b seconds
    ".g{animation:g var(--b,4.6s) var(--q) var(--e)}@keyframes g{from{opacity:.5}}"
    # what floats rides the swell (the same rise and fall)
    ".b{animation:v var(--b,5.7s) var(--e)}"
    # fire light flickers: unevenly, and never far down. (Its pace is --f, not --b: a fire that floats has both)
    ".x{animation:x var(--f,1.9s) var(--q) infinite}@keyframes x{17%{opacity:.75}36%{opacity:.95}55%{opacity:.7}78%{opacity:.9}}"
    ".embers{animation:embers 3.8s var(--q) ease-out infinite}"
    "@keyframes embers{0%,to{opacity:0}14%{opacity:.75}58%,to{transform:translate(5px,-16px);opacity:0}}"
    # a whitecap far off: it comes up, stays a moment and is gone
    ".o{animation:o 9s var(--q) infinite}@keyframes o{0%,30%,to{opacity:0}12%{opacity:.9}}"
    # a gun goes off: a flash, then a puff of smoke that drifts off down the wind, spreads and thins. (Also the
    # splash of a shot, with a later start.)
    f".k{{animation:k {GUN}s var(--q) infinite}}@keyframes k{{0%,2%,to{{opacity:0}}.4%{{opacity:1}}}}"
    f".j{{animation:j {GUN}s var(--q) infinite}}"
    "@keyframes j{0%{opacity:0}1%{opacity:.9}17%,to{opacity:0;transform:translate(12px,-22px) scale(2.8)}}"
    # smoke leans to and fro
    ".a{animation:a 9s var(--e)}@keyframes a{from{transform:skewX(-10deg)}to{transform:skewX(-24deg)}}"
    # the hoard glints
    ".t{animation:t 5s var(--q) infinite}@keyframes t{0%,14%,to{opacity:0}7%{opacity:1}}"
    # the ghost ship comes out of the fog, drifts left to the skull island and fades
    "#gs{animation:h 148s linear infinite}@keyframes h{0%{opacity:0}9%,44%{opacity:.85}56%,to{translate:-280px;opacity:0}}"
    # the rowing boat: moored by the ship, across to the jetty, moored there, and back; it turns round at the jetty
    # and rides the swell. (Three animations on one element: they move it, mirror it and lift it, which are separate
    # properties.) The shark's fin cruises to and fro under the ship in the same way
    f"#rb{{animation:c {BOAT}s linear infinite,m {BOAT}s steps(1) infinite,v 2.9s var(--e)}}"
    f"@keyframes c{{0%,{pc(20, BOAT)},to{{translate:{BOAT_SHIP}px}}50%,{pc(74, BOAT)}{{translate:calc(var(--w) - {BOAT_PORT}px)}}}}"
    "@keyframes m{60%{scale:-1 1}}"
    "#fn{animation:f 47s ease-in-out infinite,m 47s steps(1) infinite}@keyframes f{0%,to{translate:20px}60%{translate:110px}}"
    # signals before the boat sets out from either side: the watchman shows his green light twice, and the ship
    # answers in the same way 2.4 s later (the same rule, started later). The boat sets out every half round, so
    # the signals' cycle is half the boat's
    f".y{{animation:y {n(SIG)}s var(--q) infinite}}"
    f"@keyframes y{{0%,{pc(14.2, SIG)},{pc(15.4, SIG)},{pc(16.6, SIG)},to{{opacity:0}}{pc(14.8, SIG)},{pc(16, SIG)}{{opacity:1}}}}"
    # a man with a lantern walks the carrack's waist to the bow and back, and stands a while at either end (he faces
    # the way he walks: n mirrors him on the way back)
    f"#dk{{animation:e {DECK}s linear infinite,n {DECK}s steps(1) infinite}}"
    f"@keyframes e{{0%,9%,88%,to{{translate:{DECK_X[0]}px}}44%,53%{{translate:{DECK_X[1]}px}}}}@keyframes n{{53%{{scale:-1 1}}88%{{scale:1 1}}}}"
    # the watchman leaves his post on the terrace after the signal, goes down the steps and along the jetty to its
    # head, looks out to sea and comes back; his light and its reflection go with him (on the way back he is
    # mirrored). His round is the signals' (SIG), so he is at his post for them
    f"#wk{{animation:p {n(SIG)}s linear infinite,n2 {n(SIG)}s steps(1) infinite}}"
    + "@keyframes p{" + "".join(f"{pc(t, SIG)}{{translate:{n(x - art.PORT['w'])}px {-g}px}}" for t, x, g in WALK) + "}"
    + f"@keyframes n2{{{pc(WALK_BACK, SIG)}{{scale:-1 1}}}}"
    # now and then the tavern's door opens for a while and warm light falls on the terrace. (Shown and hidden by
    # visibility: an opacity would cost the graphics card a layer in every frame. Every element that is animated,
    # even one that only waits, costs style work in every frame, so each event is one element)
    f".do{{visibility:hidden;animation:O {DOOR}s steps(1) infinite}}@keyframes O{{0%{{visibility:visible}}{pc(DOOR_OPEN, DOOR)}{{visibility:hidden}}}}"
    # a dolphin leaps (a parabola in four straight pieces, turning from nose up to nose down), each --q later than
    # the first, and a splash shows where they go in; between leaps all are hidden
    + ".dl,.sh{visibility:hidden}.dl{animation:L " + n(DOLPHIN) + "s var(--q) linear infinite}"
    + ".sh{animation:P " + n(DOLPHIN) + "s steps(1) infinite}"
    + "@keyframes L{" + f"{pc(LEAP - .05, DOLPHIN)}{{visibility:hidden;translate:0;rotate:-40deg}}{pc(LEAP, DOLPHIN)}{{visibility:visible;translate:0;rotate:-40deg}}"
    + "".join(f"{pc(LEAP + t, DOLPHIN)}{{translate:{n(20 * t)}px {n(-26 * t * (1 - t))}px}}" for t in (.25, .5, .75))
    + f"{pc(LEAP + 1, DOLPHIN)}{{visibility:visible;translate:20px;rotate:45deg}}{pc(LEAP + 1.05, DOLPHIN)}{{visibility:hidden}}}}"
    + f"@keyframes P{{{pc(LEAP + 1, DOLPHIN)}{{visibility:visible}}{pc(LEAP + PODS[-1][2] + 1.5, DOLPHIN)}{{visibility:hidden}}}}"
    # lightning: the cloud and the far water light up together, twice
    + ".l,.ss{visibility:hidden}" + f".l{{animation:B {STORM}s steps(1) infinite}}"
    + "@keyframes B{" + "".join(f"{pc(FLASH + a, STORM, 2)}{{visibility:visible}}{pc(FLASH + b, STORM, 2)}{{visibility:hidden}}" for a, b in FLICKERS) + "}"
    # a shooting star: it falls along its line in .55 s, seen only then
    + f".ss{{animation:S {STORM}s linear infinite}}@keyframes S{{"
    + "".join(f"{pc(t - .05, STORM, 2)},{pc(t, STORM, 2)}{{visibility:hidden;translate:{x}px {y}px}}{pc(t + .01, STORM, 2)}{{visibility:visible}}"
              f"{pc(t + .55, STORM, 2)}{{visibility:visible;translate:{x1}px {y1}px}}{pc(t + .56, STORM, 2)}{{visibility:hidden}}"
              for t, (x, y), (x1, y1) in METEORS) + "}"
    # gulls wheel round the beacon: they go to and fro (X) and up and down (Y) a quarter of a round apart, which is
    # an ellipse; --a and --c are its half width and half height, --t half a round
    ".gl{animation:X var(--t) var(--e),Y var(--t) calc(var(--t)/-2) var(--e)}"
    "@keyframes X{from{translate:calc(-1*var(--a))}to{translate:var(--a)}}"
    "@keyframes Y{from{transform:translateY(calc(-1*var(--c)))}to{transform:translateY(var(--c))}}"
)

# seconds per sweep of an animated sprite's three frames (the small flame uses the default in the rule, .29). The
# moon's glitter: each set on a period of its own, so that they seldom change together (and none a multiple of
# another). (Not by breathing: an opacity that changes on a sprite costs the graphics card an offscreen layer in
# every frame; sliding the sheet does not)
PERIOD = {"Fi": .33, "Fl": .48, "Rf": .85, "Rb": .65, "Sp": 3.9, "Wm": 1.3, "Sx": .75, "Gu": .42, "Ga": .6, "Gb": .83, "Gd": .71}
# sprites that appear once in the scene: they need no definition of their own (see Scene.once)
ONCE = {"Sr", "Sp", "St", "Sk", "Pt", "Mo", "Fw", "Fn", "Rb", "Fi", "Pk", "Do", "Dh", "Sx"}


class Scene:
    def __init__(self):
        (cs, self.cc), (ss, self.sc) = art.build()
        self.cs = cs
        self.crisp = webp(art.to_img(self.cs))
        self.blurred = webp(art.to_img(ss))
        self.sheet_size = (cs.shape[1], cs.shape[0])
        self.soft_size = (ss.shape[1], ss.shape[0])
        self.pics = (paint.sky(), paint.sea())     # stored by main() once it knows the room left for them
        self.uris = ("", "")

    def picture(self, i):
        """A painted picture, drawn K times enlarged from the top left corner of its group."""
        if ("sky", "sea")[i] in WITHOUT:
            return ""
        h, w = self.pics[i].shape[:2]
        # (enlarged by plain bilinear filtering: the default, finer filter costs the graphics card more in every
        # frame and left faint upright stripes in the sky)
        return f"<image style='image-rendering:optimizeSpeed' width='{n(w * paint.K)}' height='{n(h * paint.K)}' href='{self.uris[i]}'/>"

    def window(self, name, cells, sheet):
        x, y, w, h, nf = cells[name]
        pos = (f" x='{-x}'" if x else "") + (f" y='{-y}'" if y else "")
        assert sheet != "s" or (nf > 1) == (x == 0), name      # see the frame animation rule in STYLE
        per = self.frames(name) if sheet == "s" else ""
        return f"<svg id='{name}' width='{w}' height='{h}'><use href='#{sheet}'{pos}{per}/></svg>"

    def frames(self, name):
        """The style of an animated sprite's <use>: its period, and its keyframes if its frames are not art.PITCH apart."""
        w = self.cc[name][2]
        st = ";".join(([f"--p:{n(PERIOD[name])}s"] if name in PERIOD else [])
                      + ([f"animation-name:r{art.pitch(w)}"] if self.cc[name][4] > 1 and art.pitch(w) != art.PITCH else []))
        return f" style='{st}'" if st else ""

    def once(self, name, x=0, y=0):
        """A sprite that is used only once: its window written straight into the scene (no <use>, no id)."""
        sx, sy, w, h, nf = self.cc[name]
        assert name in ONCE and (nf > 1) == (sx == 0), name
        pos = (f" x='{-sx}'" if sx else "") + (f" y='{-sy}'" if sy else "")
        per = " style='animation:none'" if name == "Sp" and "sails" in WITHOUT else self.frames(name)
        at = (f" x='{n(x)}'" if x else "") + (f" y='{n(y)}'" if y else "")
        return f"<svg{at} width='{w}' height='{h}'><use href='#s'{pos}{per}/></svg>"

    @staticmethod
    def put(ref, x, y, extra=""):
        return (f"<use href='#{ref}'{extra} x='{n(x)}' y='{n(y)}'/>").replace(" x='0'", "").replace(" y='0'", "")

    def soft(self, ref, cx, cy, kx, ky=None, extra=""):
        """A soft image, enlarged kx by ky times and centred on (cx, cy)."""
        ky = kx if ky is None else ky
        w, h = self.sc[ref][2], self.sc[ref][3]
        k = f"scale({n(kx)})" if kx == ky else f"scale({n(kx)} {n(ky)})"
        return f"<use href='#{ref}'{extra} transform='translate({n(cx - w * kx / 2)} {n(cy - h * ky / 2)}){k}'/>"

    @staticmethod
    def specks(pts, attrs, unit=10, ch="."):
        """Specks as text: one full stop each, placed by the x and y lists, which are in units of several pixels to
        keep them short. (Text costs next to nothing to draw; a stroked path for the same specks was very expensive.)
        The font size is in the same unit, and the full stop is about an eighth of it."""
        pts = sorted(pts)
        return (f"<text{attrs} transform='scale({unit})' x='" + " ".join(n(x) for x, _ in pts)
                + "' y='" + " ".join(n(y) for _, y in pts) + "'>" + ch * len(pts) + "</text>")

    @staticmethod
    def row(ident, ref, width):
        """A row of one tile, doubled until it is wider than the widest column plus the tile it slides by."""
        p, cur, span = [], ref, width
        while span < W + width:
            nxt = ident if span * 2 >= W + width else ident + str(len(p))
            p.append(f"<g id='{nxt}'><use href='#{cur}'/><use href='#{cur}' x='{span}'/></g>")
            cur, span = nxt, span * 2
        return "".join(p)

    def flat(self, ref, t, bob, y):
        """A row of glint tiles, side by side as often as the widest column and the tile it slides by need, sliding
        by one tile every t seconds and rising and falling every bob seconds."""
        w = self.cc[ref][2]
        return (f"<g class='w' style='--t:{n(t)}s;--step:{w}px;--b:{n(bob)}s'>"
                + "".join(self.put(ref, i * w, y) for i in range(-(-(W + w) // w))) + "</g>")

    def defs(self):
        cw, ch = self.sheet_size
        sw, sh = self.soft_size
        p = ["<defs>",
             f"<image id='s' width='{cw}' height='{ch}' style='image-rendering:pixelated' href='data:image/webp;base64,{base64.b64encode(self.crisp).decode()}'/>",
             f"<image id='b' width='{sw}' height='{sh}' href='data:image/webp;base64,{base64.b64encode(self.blurred).decode()}'/>"]
        for name in self.cc:
            if name not in ONCE:
                p.append(self.window(name, self.cc, "s"))
        for name in self.sc:
            p.append(self.window(name, self.sc, "b"))
        # discs of light, centred: warm, and the pale green one
        for i, ref, k in (("w5", "wg", 5), ("t3", "tl", 3)):
            p.append(f"<use id='{i}' href='#{ref}' transform='translate({-6 * k} {-6 * k})scale({k})'/>")
        # a small fire: a flame and its flickering light (in the skull's eyes, in the trader's stern)
        p.append("<g id='fk'><use href='#Fs'/>" + self.soft("wg", 3.5, 9, 2.6, extra=" class='x'") + "</g>")
        # a plank adrift and still burning: the fire's reflection, its light (behind the plank, so that the plank
        # shows against it), the plank, the flame
        p.append("<g id='bp'>" + self.soft("wd", 7.5, 10, 4.5, 2.3)
                 + self.put("Rf", 3, 5) + self.soft("wg", 7.5, 0, 3.6, extra=" class='x'") + self.once("Pk")
                 + self.put("Fs", 4, -8)
                 + "<path class='embers' fill='#ffba61' d='M6 -6h1v1H6zM9 -9h1v1H9zM11 -5h1v1h-1z'/></g>")
        # four tiles of fog side by side
        p.append("<g id='mi'>" + "".join(self.put("fg", i * self.sc["fg"][2], 0) for i in range(4)) + "</g>")
        # rows of water: far glints, and the swell
        p.append(self.row("sw", "Sw", TILE))
        # stars, in the top 200 pixels, only where the painted sky is clear (each speck is drawn twice: as it is, and
        # in the mirrored copy, at 1250 - x, y + 9)
        rnd, stars = random.Random(7), []
        while len(stars) < 22:
            x, y = rnd.randrange(1, W // 10), rnd.randrange(1, 20)
            if paint.stars_ok(x * 10, y * 10) and paint.stars_ok(W - 30 - x * 10, y * 10 + 9):
                stars.append((x, y))
        p.append(self.specks(stars, " id='st'"))
        p.append("</defs>")
        return "".join(p)

    def build(self):
        # everything is in art pixels inside scaled groups; x runs from the left edge of the scene
        cc, sc = self.cc, self.sc
        self.parts = parts = {}

        put, soft = self.put, self.soft

        def gun(x, y, start, size=2.):
            """A gun at (x, y) that goes off `start` seconds into the cycle: its flash and its smoke."""
            q = f" style='--q:-{n(GUN - start)}s'" if start else ""
            return (f"<g transform='translate({n(x)} {n(y)})'{q}>" + put("w5", 0, 0, " class='k'")
                    + "<g class='j'>" + soft("sm", 0, 0, size) + "</g></g>")


        def mist(t, where):
            """A band of mist or thin cloud: the row of fog, enlarged, sliding like the water."""
            return f"<g class='w' style='--t:{t}s'><use href='#mi' transform='{where}'/></g>"
        # ---- behind everything the two painted pictures: the sky (its glow round the moon, its broken cloud) from
        # the top, and the sea from the horizon; over their join the haze that lies on the horizon. Then the stars,
        # twinkling in two sets where the sky is clear, the moon, and two thin clouds that drift across, one of them
        # before the moon
        MX, MY = MOON
        md = cc["Mo"][2]
        parts["sky"] = (
            self.picture(0) + "<g class='Z'>" + self.picture(1) + ("" if "haze" in WITHOUT else soft("hz", 640, 0, 300, 2)) + "</g>"
            + "<use href='#st' class='g' fill='#cfe0ff' font-size='1.3'/>"
            f"<use href='#st' class='g m' style='--b:7s' fill='#9fb8ff' font-size='1' x='-{W - 30}' y='9'/>"
            + ("" if "stars2" in WITHOUT else self.once("Sr", art.SR[0])) + self.once("Mo", MX - md // 2, MY - md // 2)
            + "".join(f"<g class='c' style='--t:{t}s;--q:-{q}s'>" + soft("cl", 0, y, kx, ky, f" opacity='{n(o)}'") + "</g>"
                      for t, q, y, kx, ky, o in ((330, 150, MY + 3, 6, 4.5, .32), (430, 40, 34, -5, 3.5, .24)) if "clouds" not in WITHOUT)
            # at the upper right, silent lightning inside the cloud bank, and now and then a shooting star above it
            # (the glow in the cloud, two overlapping so that it is not round, and the faint answer on the far water)
            + ("" if "sky7" in WITHOUT else "<g class='R'><g class='l'>" + soft("lt", -112, 50, 14, 3.6) + soft("lt", -76, 40, 8, 2.4)
               + "<g class='Z'>" + soft("lt", -108, 3, 9, .7) + "</g></g>" + put("Ss", 0, 0, " class='ss'") + "</g>"))

        # ---- the horizon, behind the water's glints. In the middle, farthest off, the skull island: a flame and a
        # breathing light in each eye, their reflections on the water; the ghost ship drifts toward it from the
        # right. On the right the headland with the lighthouse (its fire, the fire's light and its reflection).
        # Fog along the horizon, in front of both
        sk = art.SKULL
        ex, eg = sk["eye"]
        town = [(-28, -1.4), (-25, -.7), (-21.5, -1.2), (-18.5, -.4), (-15, -1.5), (-11, -.8)]
        parts["horizon"] = (
            "<g class='Z'><g class='C'>"
            + "<g id='gs'>" + soft("tl", 310, 9, 6, 2) + soft("gh", 310, -17, 3.2) + "</g>"
            + self.once("Sk", -sk["cx"], 4 + sk["wet"] - sk["h"])
            + "".join(put("fk", sg * ex - 3.5, -1 - eg - 4, f" style='--f:{f}s{q and ';' + q}'")
                      + put("Rf", sg * ex - 4.5, 6, q and f" style='{q}'")
                      for sg, q, f in ((-1, "", 1.7), (1, "--q:-.3s", 2.3)))
            + "</g>"
            # on the right the far shore, out of focus, and the lights of a town on it
            + "<g class='R'>" + soft("co", -102, -17, 4.4, 3.6)

            + self.specks(town, " class='g' style='--b:5.3s' fill='#ffbe44' font-size='3.2'", 4) + "</g>"
            + mist(178, "translate(-40 -15)scale(8 5)")
            + "</g>")

        # ---- the water, over the painted sea: a row of short far glints drifting along the horizon, and the moon's path
        # of crisp dashes in the painted column of moonlight: a steady layer, and two sets of glints over it that
        # glitter, each on its own period (the path is whole at every moment; only its glints change)
        gw = cc["Ga"][2]
        rnd = random.Random(11)

        def caps(x0, x1, q):
            """Whitecaps: a few short pale dashes somewhere between x0 and x1, all coming up together."""
            pts = [(round(rnd.uniform(x0, x1) / 4, 1), round(rnd.uniform(36, 150) / 4, 1)) for _ in range(4)]
            return self.specks(pts, " class='o'" + (f" style='--q:-{q}s'" if q else ""), 4, "-")

        # ---- adrift on the open water at the right, between the far shore and the port: what is left of a ship that
        # lost its fight. Planks that still burn, each with its flame, its light and its reflection, and barrels
        # beside them, lit on the side that faces the fire (the barrel is painted with the fire on its left, so it
        # is mirrored when the fire is on its right). Each piece rides the swell at its own pace. They are drawn
        # after every layer of water and before the ships and the port
        def adrift(ref, x, y, bob, mirror=False, more=""):
            return put(ref, -x - cc["Bl"][2] if mirror else x, y, f" class='b{' m' if mirror else ''}' style='--b:{n(bob)}s{more}'")

        def afire(x, y, bob, q=0., mirror=False):
            """A burning plank whose left end is at x; q: where in their cycles its flame and its flicker start."""
            return adrift("bp", x, y, bob, mirror, f";--q:{n(q)}s" if q else "")
        assert cc["Pk"][2] == cc["Bl"][2]
        # (a trail from the upper right to the lower left; what lies right of the port's hill stays high, so that
        # in a low window it does not run into the beacon)
        drift = (adrift("Bl", -142, 100, 3.6) + adrift("Bl", -118, 63, 4.7, True)
                 + afire(-74, 36, 5.1, -1.) + afire(-172, 102, 4.4) + afire(-162, 104, 3.9, -.6, True)
                 + afire(-96, 66, 4.9, -1.4))
        parts["water"] = (
            # (the sparse field of glints over the whole sea: short ones tied to the horizon, longer ones tied to the
            # floor, each a row of four wide tiles drifting at its own pace)
            ("" if "near" in WITHOUT else "<g class='F'>" + self.flat("Wn", 64, 4.1, SWELL - art.GF[1] + 4) + "</g>")
            + "<g class='Z'>" + ("" if "far" in WITHOUT else self.flat("Wh", 150, 6.3, 2))
            + put("Ga", MX - gw // 2, 1) + put("Gb", MX - gw // 2, 1)
            # dolphins leaping across the path, one after another: each turns about its middle; one splash shows
            # where they go in (they go in at nearly the same place), from the first dive to just after the last
            + ("" if "dolphins" in WITHOUT else put("Sh", MX + PODS[0][0] + 16.5, PODS[0][1] - 1, " class='sh'"))
            + "".join(put("Dl", MX + dx - 5.5, dy - 2.5, f" class='dl' style='--q:{n(q)}s;transform-origin:{n(MX + dx)}px {dy}px'")
                      for dx, dy, q in PODS if "dolphins" not in WITHOUT)
            + "<g fill='#cfe0f5' font-size='3'>" + caps(8, 168, 0) + "<g class='R'>" + caps(-168, -8, 4.5)
            # warm glints round the burning planks, under each fire (the two together share one); still: each animated
            # sprite costs the graphics card in every frame
            + ("" if "warm" in WITHOUT else "".join(put("Gw", x + 7.5 - art.GW[0] / 2, y + 5) for x, y in ((-40, 40), (-96, 66), (-167, 103))))
            + drift + "</g></g></g>")

        # ---- the trader the pirates are fighting: far off under the moon, bow to the left (mirrored about its own
        # right edge), its masts against the sky. A fire has caught in its stern, with smoke; the pirates' two shots
        # fall beside it, and 11.5 s after their first gun it fires back
        twl = art.TRADER["wl"]
        parts["trader"] = (
            # (one element is moved, mirrored and lifted by the swell: three separate properties)
            # (its right edge is at 176 in the maximised window; in a narrower column it comes left, into the clear
            # strip beside the reading column: at 736, the smaller reference window, to 130)
            f"<g class='Z'><g class='b m' style='--b:4.3s;translate:{'176px' if 'narrow' in WITHOUT else 'min(176px,calc(var(--w)*.12 + 41.6px))'} {22 - twl}px'>"
            + "<g class='a' style='transform-origin:8px 30px'>" + soft("sm", 8, 6, 1.8, 5) + "</g>"
            + self.once("St") + put("Fs", 10, 30, " style='--q:-.2s'") + put("fk", 5, 26)
            + put("Rf", 4, twl + 1)
            # two shots fall beside it, 1.8 and 2.4 s after the pirates' first gun
            + soft("ml", 38, twl - 7, 1.3, 2.6, " class='k' style='--q:-" + n(GUN - 1.8) + "s'")
            + soft("ml", 54, twl - 3, 1, 1.9, " class='k' style='--q:-" + n(GUN - 2.4) + "s'")
            + gun(40, 47, 11.5, 1.5)
            + "</g></g>")

        # ---- the floor
        # left, the open sea: the pirates' carrack, riding the swell: the black flag at the main top, one wide soft
        # light round the fires and windows of its sterncastle, their reflections, a gun on the forecastle, and at
        # the bow the green light that answers the watchman. Under it a shark's fin cruises to and fro; in the
        # corner wreckage floats
        cv = art.CARRACK
        wl = cv["wl"]

        def on(X, hh, dx=0., dy=0.):
            """A point of the carrack (X from its left edge, hh above its waterline) in the ship group's frame."""
            return X + dx, wl - hh + dy
        fwh = cc["Fw"][3]
        fsw, fsh = cc["Fs"][2], cc["Fs"][3]
        left = (
            f"<g class='b' style='translate:{SHIP_X}px {SHIP - wl}px'>"
            # the moon's longer glints in the near water in front of it, glittering like the path: they ride the
            # swell with it, which costs nothing more to draw than glints that stand still
            + put("Gd", MX - SHIP_X - cc["Gd"][2] // 2, wl + 8)
            # (the wide light lies behind the ship, so that it shows round the sterncastle and does not wash out
            # the windows; a small one lies over them)
            + soft("wg", *on(17, 60), 7, 5, " class='x' style='--f:2.7s'")
            + self.once("Sp") + put("Fl", *on(cv["flag"][0] + 1, cv["flag"][1], 0, -1))
            # flames that move in the two fire baskets of the sterncastle (the one on the forecastle stands still: each
            # moving sprite costs in every frame), a small light over the windows, at the stern lantern, at the main
            # top and round the basket on the forecastle
            + "".join(put("Fs", *on(fx + .5, fh + 3, -fsw / 2, 1 - fsh), f" style='--q:-{q}s'" if q else "")
                      for (fx, fh), q in zip(cv["cressets"][:2], (0, .1)))
            + soft("wg", *on(19, 55), 2.6, 1.8)
            + put("wg", *on(cv["lantern"][0] + 1.5, cv["lantern"][1] - 4.5, -6, -6))
            + put("wg", *on(cv["toplamp"][0] + 3, cv["toplamp"][1] + 1.5, -6, -6))
            + soft("wg", *on(cv["cressets"][2][0] + .5, cv["cressets"][2][1] + 3), 2.6)
            # their light and its broken reflections on the water (the dim disc has its faintness in the soft sheet: an
            # opacity on a picture costs the graphics card a layer of its own in every frame)
            + soft("wd", *on(14, -9), 4.2, 1.4)
            + put("Rf", *on(1, -1)) + put("Rf", *on(15, -1)) + put("Rf", *on(cv["cressets"][2][0] - 4, -1))
            # the deckhand with his lantern, walking the waist (his feet behind the shields along its rail)
            + ("" if "deck" in WITHOUT else "<g id='dk'>" + self.once("Dh", -2.5, wl - 42) + soft("wg", 1.5, wl - 37.5, 1.6) + "</g>")
            # the gun on the forecastle, a second piece beside it .6 s later, and the green light at the bow
            + gun(*on(*cv["gun"]), 0) + put("w5", *on(128, 47), f" class='k' style='--q:-{n(GUN - .6)}s'")
            + put("t3", *on(*cv["bow"]), f" class='y' style='--q:-{n(SIG - 2.4)}s'")
            + "</g>"
            + "<g id='fn'>" + self.once("Fn", -5, 668) + "</g>"
            + "<g class='b'>" + self.once("Fw", 30, SWELL + 3 - fwh) + "</g>")
        # right, the shore: the port, the black flag on its pole, smoke from the chimney, light at the tavern's
        # windows and door and at the jetty's two lanterns, the gold's light and three glints, the watchman's green
        # light
        pt = art.PORT
        pw = pt["w"]

        def at(name, dx=0., dy=0.):
            """A place in the port, by its name in art.PORT, in the scene's coordinates."""
            x, g = pt[name]
            return x - pw + dx, SHORE - g + dy
        cx_, cy_ = at("chest")
        right = ("<g class='R'>"
                 + "<g class='a' style='transform-origin:" + n(at("smoke")[0]) + "px " + n(at("smoke")[1]) + "px'>"
                 + soft("sm", *at("smoke", 0, -15), 1.5, 4) + "</g>"
                 + self.once("Pt", -pw, SHORE - pt["wl"]) + put("Fl", *at("flag"))
                 + self.once("Fi", *at("fire", -8, -22)) + soft("wg", *at("fire", 0, -7), 8, 6.4, " class='x'")
                 + soft("wg", *at("win"), 5.4, 2.2, " class='x' style='--f:2.9s'") + put("wg", *at("door", -6, -6))
                 + "".join(put("wg", lx - pw - 6, SHORE - lg - 6) for lx, lg in pt["lamps"])
                 + soft("wg", cx_, cy_ - 1, 4, 2.8, " class='g'")
                 + "<g font-size='7' fill='#fff7b8'>"
                 + "".join(f"<text class='t'{st} x='{n(cx_ + dx)}' y='{n(cy_ + dy)}'>+</text>"
                           for dx, dy, st in ((-9, -1, ""), (4, 4, " style='--q:-1.7s'"), (-2, -4, " style='--q:-3.4s'")))
                 + "</g>"
                 # the tavern's door, open, and the light that falls from it on the terrace
                 + ("" if "door" in WITHOUT else "<g class='do'>" + self.once("Do", *at("door", -4, 6))
                    + soft("wg", *at("door", .5, 24), 4.6, 1.3) + "</g>")
                 # sparks flying up from the beacon's fire (a sprite of three frames)
                 + ("" if "sparks" in WITHOUT else self.once("Sx", *at("fire", -3, -42)))
                 # the watchman on his round with his lantern: its light goes with him, and a dim pool of it under him
                 # (on the water while he is on the jetty, on the quay wall while he is on the terrace). His green
                 # signal stays at his post, where he stands when it is shown
                 + put("t3", *at("man", 0, -6), " class='y'")
                 + (put("Wm", *at("man", -4.5, -16)) if "watch" in WITHOUT else "<g id='wk'>"
                    + soft("wd", -4, SHORE + 19, 1.4, 1.8) + put("Wm", -4.5, SHORE - 16) + soft("wg", -4, SHORE - 5.5, 1.6) + "</g>")
                 # two gulls wheeling, round the beacon and over the port
                 + "".join(put(g, gx - 5.5, SHORE - gg - 3, f" class='gl' style='--t:{t}s;--a:{a}px;--c:{c}px'")
                           for gx, gg, a, c, t, g in GULLS if "gulls" not in WITHOUT)
                 + "</g>")
        # the nearest water: two rows of swell one behind the other, going at different speeds, and between them the
        # rowing boat with its lantern
        boat = (f"<g class='w' style='--t:41s;--b:4.7s'>" + put("sw", -57, SWELL - 6) + "</g>"
                "<g id='rb'>" + self.once("Rb", -15, SWELL - 13) + soft("wg", 10, SWELL - 12, 2) + "</g>"
                f"<g class='w' style='--t:23s;--b:3.7s'>" + put("sw", 0, SWELL) + "</g>"
                # the beacon's and the tavern's light on the swell in front of the port
                + soft("wd", -90, SWELL + 4, 12, 2, " class='R'"))
        # (in a portrait window the message box covers all but the outer 50 pixels of the floor: there the port
        # stands up to 90 higher, so that its waterline clears the box; in a landscape window the shift is 0)
        parts["floor"] = ("<g class='F'>" + left + ("<g>" if "narrow" in WITHOUT else "<g style='translate:0 max(-90px,min(0px,calc(var(--w) - var(--h))))'>")
                          + right + "</g>" + boat + "</g>")

        parts["defs"] = self.defs()
        wide = sorted({art.pitch(c[2]) for c in cc.values() if c[4] > 1} - {art.PITCH})
        style = STYLE + "".join(f"@keyframes r{p}{{to{{translate:-{p * 2}px}}}}" for p in wide)
        return shorten("<svg xmlns='http://www.w3.org/2000/svg'><style>" + style + "</style>" + parts["defs"] + "<g class='S'>"
                       + "".join(parts[k] for k in ("sky", "horizon", "water", "trader", "floor")) + "</g></svg>")


def shorten(svg):
    """Every id becomes one letter. (The names in this file stay readable; the two sheets have one letter already.)
    An id is written as id='..', referred to as href='#..', and addressed in the style as #..{ or #..,"""
    ids = re.findall(r" id='([^']+)'", svg)
    assert len(ids) == len(set(ids)), "an id is defined twice"
    free = [c for c in string.ascii_letters if c not in ids] + [a + b for a in string.ascii_letters for b in string.ascii_letters
                                                               if a + b not in ids]
    for name in ids:
        if len(name) > 1:
            c = free.pop(0)
            svg = svg.replace(f" id='{name}'", f" id='{c}'").replace(f"href='#{name}'", f"href='#{c}'")
            svg = re.sub(rf"#{name}(?=[{{,])", "#" + c, svg)
    assert not re.search(r"href='#[^']{2,}'", svg), "a reference to something that is not defined"
    return svg


def encode(svg):
    assert '"' not in svg and "\n" not in svg and "\\" not in svg
    # (the scene's style is text inside an XML document: one "<" in it and the whole picture fails to load)
    assert "<" not in svg[svg.index("<style>") + 7:svg.index("</style>")], "a < inside the scene's style breaks the picture"
    out = svg.replace("%", "%25").replace("#", "%23").replace("</style", "%3C/style")
    assert "url(" not in out
    return "data:image/svg+xml," + out


def hexc(v):
    return "#" + "".join(f"{round(float(x) * 255):02x}" for x in v)


def page_colours(sky, sea, h=500):
    """The page's own gradient (it shows only behind the frosted sidebar): the painted pictures' colours along their
    left edge, as a column h art pixels high shows them (the reference window), as stops in % of the height."""
    z = HORIZON * h
    stops = [(sky[min(int(y / paint.K), len(sky) - 1), 0], y / h) for y in (0, .18 * h, .34 * h, z - 1)]
    stops += [(sea[min(int((y - z) / paint.K), len(sea) - 1), 0], y / h) for y in (z, .64 * h, .85 * h, h - 1)]
    return ",".join(f"{hexc(col)} {n(round(t * 100))}%" for col, t in stops)


def build_css(svg, page="#050816,#182e52 44%,#0b1a2e 44%,#030912"):
    edge = "#8ab4dc22"
    wrap = "[data-slot=sidebar-wrapper]"
    col = "[data-chat-column]"
    rules = [
        # the night sky down to the horizon, the sea below it, darker: the painted pictures' colours along their left
        # edge (page_colours). The chat column has the pictures themselves; this shows behind the sidebar's frosted glass
        wrap + f"{{background:linear-gradient({page})!important}}",
        # the scene fills the chat column. --ky makes the picture taller than the column, which is how the scene
        # learns the display scaling: at 125 % it then draws an art pixel as 1.6 CSS px, two device pixels
        col + '{background:url("' + encode(svg) + '") 0 0/100% calc(100% + var(--ky,0px)) no-repeat!important}',
        "@media (1.2dppx<=resolution<=1.3dppx){" + col + f"{{--ky:{FLAG}px}}}}",
        # let both show through the layers that sit above them
        wrap + " :has([data-chat-column]),[data-chat-canvas],"
        "[data-chat-column] :has(.messages-timeline-scroll),.messages-timeline-scroll,[data-chat-composer-overlay]{background:#0000!important}",
        # reading column: a scrim keeps text legible over the lights. It is as wide as the text column (46rem) with a
        # short fade outside it, so the sides stay clear whatever the window's width. (Lighter than in the other
        # themes, 55 %: the night is dark already, and the skull island behind it should show.)
        "[data-chat-column] [data-workspace-area=conversation]{background:linear-gradient(90deg,#0000 calc(50% - 410px),"
        "#050a188c calc(50% - 340px) calc(50% + 340px),#0000 calc(50% + 410px))!important}",
        "[data-chat-header]{background:linear-gradient(#05081699,#0000)!important}",
        ".chat-markdown{text-shadow:0 1px 3px #02040ed9}",
        # frosted glass
        f'[data-slot=sidebar-inner]{{background:#070e2085!important;backdrop-filter:blur(14px) saturate(1.2);border-right:1px solid {edge}}}',
        "[data-chat-composer-overlay]{--glass-opacity:38%!important;--glass-blur:16px!important}",
        # the message box answers when it takes the focus: its outline turns to lantern light with a soft glow round it
        "[data-slot=composer-host]{transition:box-shadow .5s}"
        "[data-slot=composer-host]:focus-within{--chat-composer-outline:#f4be5899;box-shadow:0 0 22px #e89a2833!important}",
        f"[data-user-message-bubble]{{background:#13233f70!important;backdrop-filter:blur(12px) saturate(1.3);border:1px solid {edge}!important}}",
        f".chat-markdown-codeblock{{background:#040814c2!important;border-color:{edge}!important;text-shadow:none}}",
    ]
    return "".join(rules)


def check(css):
    problems = []
    if len(css) > LIMIT:
        problems.append(f"css is {len(css)} chars, limit {LIMIT}")
    if "\\" in css:
        problems.append("backslash")
    if re.search(r"image-set\(|\bsrc\(", css, re.I):
        problems.append("image-set( or src(")
    if re.search(r"url\((?![ \t\n\f\r]*[\"']?(?:data:|#))", css, re.I):
        problems.append("url( that is not data: or #")
    if "@import" in css:
        problems.append("@import")
    names = re.findall(r"@keyframes ([\w-]+)", css)
    twice = sorted({k for k in names if names.count(k) > 1})
    if twice:
        problems.append("@keyframes defined twice (the later one wins for every rule): " + " ".join(twice))
    return problems


# sidebar 256 px, messages and message box 46rem wide with 3rem beside them: T3's defaults
MOCK = """<!doctype html><html class="dark"><head><meta charset="utf-8"><title>mock</title><style>
*{box-sizing:border-box}html,body{margin:0;height:100%;background:#070d1c;color:#eef0f6;font:15px/1.6 'Segoe UI','Microsoft JhengHei',sans-serif}
.bg{background:#070d1c}[data-slot="sidebar-wrapper"]{display:flex;height:100dvh;width:100%}
[data-slot="sidebar"]{width:256px;flex:none}[data-slot="sidebar-container"]{position:fixed;inset:0 auto 0 0;width:256px}
[data-slot="sidebar-inner"]{height:100%;padding:56px 14px;background:#0a1228}
[data-thread-item]{padding:7px 10px;border-radius:8px;color:#b4bdd6}[data-thread-item].on{background:rgba(240,180,76,.14);color:#fff}
main{flex:1;display:flex;min-width:0;height:100vh}.shell{flex:1;display:flex;overflow:hidden}
[data-chat-column]{flex:1;display:flex;flex-direction:column;min-width:0}
[data-chat-header]{height:48px;display:flex;align-items:center;padding:0 20px;color:#cfd6e8}
[data-workspace-area]{flex:1;display:flex;flex-direction:column;min-height:0;position:relative}
[data-chat-canvas]{flex:1;display:flex;flex-direction:column;min-height:0}
.messages-timeline-scroll{flex:1;overflow:hidden;padding:18px 48px 170px}.col{max-width:736px;margin:0 auto}
[data-user-message-bubble]{margin:14px 0 22px auto;width:fit-content;max-width:80%;padding:10px 14px;border-radius:16px;background:#16264a}
.chat-markdown-codeblock{margin:12px 0;padding:12px 14px;border:1px solid #24345c;border-radius:10px;background:#050916;font:13px/1.5 Consolas,monospace;color:#f3d9a8}
[data-chat-composer-overlay]{position:absolute;inset:auto 0 20px 0;padding:0 48px}
[data-slot="composer-host"]{position:relative;isolation:isolate;max-width:736px;min-height:116px;margin:0 auto;border-radius:18px;padding:16px 18px 44px;color:#9aa6c4}
[data-slot="composer-host"]:before{content:"";position:absolute;inset:0;border-radius:inherit;z-index:-1;
background:color-mix(in oklab,#0d1730 var(--glass-opacity,80%),transparent);backdrop-filter:blur(var(--glass-blur,16px)) saturate(var(--glass-saturation,1.08))}
</style><style>__CSS__</style></head><body>
<div data-slot="sidebar-wrapper" style="--sidebar-width:256px"><div data-slot="sidebar"><div data-slot="sidebar-container"><div data-slot="sidebar-inner" class="bg">
<div data-thread-item class="on">Corsair Cove</div><div data-thread-item>Scene notes</div><div data-thread-item>Pixel workshop</div>
<div data-thread-item>Night watch</div><div data-thread-item>Theme library</div></div></div></div>
<main data-slot="sidebar-inset" class="bg"><div class="shell bg"><div data-chat-column class="bg">
<header data-chat-header class="bg">Demo workspace / Corsair Cove</header>
<div style="flex:1;display:flex;min-height:0"><div data-workspace-area="conversation" class="bg"><div data-chat-canvas>
<div class="messages-timeline-scroll bg"><div class="col">
<div data-user-message-bubble>A moonlit pirate sea, an old wooden harbor, and a mysterious island beyond the mist.</div>
<div class="chat-markdown"><p>Firelight on the water. Secrets on the horizon.</p>
<ul><li><b>Open sea:</b> red sails, cannon fire, burning driftwood and dolphins crossing the moonlit water.</li><li><b>Far horizon:</b> a skull island, a ghost ship and silent lightning in the clouds.</li><li><b>Old harbor:</b> a watchman with a lantern, a treasure chest, a flickering tavern and a fire-basket beacon.</li></ul>
<div class="chat-markdown-codeblock">t3 theme set corsair-cove</div></div>
</div></div>
<div data-chat-composer-overlay><div data-slot="composer-host">Ask anything. @ files, $ skills, / commands</div></div>
</div></div></div></div></div></main></div></body></html>"""


def main():
    sc = Scene()
    page = page_colours(*sc.pics)
    rest = len(build_css(sc.build(), page))                  # everything but the two pictures
    fitted = fit(sc.pics, PICS_ROOM, SKY_SHARE)
    sc.uris = tuple("data:image/avif;base64," + base64.b64encode(d).decode() for _, d in fitted)
    svg = sc.build()
    css = build_css(svg, page)
    problems = check(css)
    theme = {
        "version": 1,
        "name": "海盜夜灣 Corsair Cove",
        "appearance": "dark",
        "canvas": "#070d1c",
        "accent": "#f0b44c",
        "css": css,
    }
    if os.environ.get("CORSAIR_OUT"):                         # a build for measuring only: nothing else is written
        (OUT / os.environ["CORSAIR_OUT"]).write_text(json.dumps(theme, ensure_ascii=False), encoding="utf-8")
        print(os.environ["CORSAIR_OUT"], "without", sorted(WITHOUT), len(css))
        return
    (OUT / "scene.svg").write_text(svg, encoding="utf-8")
    (OUT / "theme.json").write_text(json.dumps(theme, ensure_ascii=False), encoding="utf-8")
    (OUT / "mock.html").write_text(MOCK.replace("__CSS__", css), encoding="utf-8")
    art.to_img(sc.cs).save(OUT / "sheet.png")
    rasters = len(base64.b64encode(sc.crisp)) + len(base64.b64encode(sc.blurred))
    pics = sum(len(u) for u in sc.uris)
    print(f"sheet {len(sc.crisp)} B, soft {len(sc.blurred)} B ({rasters} chars), "
          + ", ".join(f"{name} {sc.pics[i].shape[1]} x {sc.pics[i].shape[0]} at quality {q}: {len(d)} B"
                      for i, (name, (q, d)) in enumerate(zip(("sky", "sea"), fitted)))
          + f" ({pics} chars), svg markup {len(svg) - rasters - pics} (style {len(STYLE)}), "
          f"ui css {len(css) - len(encode(svg))}, css {len(css)} / {LIMIT} (without the pictures {rest})")
    print("  " + ", ".join(f"{k} {len(v) - (rasters if k == 'defs' else pics if k == 'sky' else 0)}" for k, v in sc.parts.items())
          + f", encoding adds {len(encode(svg)) - len(svg) - 19}")
    print("problems:", problems or "none")


if __name__ == "__main__":
    main()
