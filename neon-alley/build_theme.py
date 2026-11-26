# -*- coding: utf-8 -*-
"""Neon Alley theme for T3 Code: a pixel-art lane in a sealed, sunless city of neon.

Writes next to this file
  theme.json   - the theme (id: neon-alley); copy it to ~/.t3/userdata/themes/neon-alley.json
  scene.svg    - the scene on its own
  mock.html    - a rough stand-in for the T3 layout, for offline screenshots
  sheet.png    - the sprite sheet as embedded (after palette reduction)

How it is put together
  art.py paints every sprite procedurally. They are packed into one lossless WebP sheet that is embedded in the
  SVG; each sprite is a small nested <svg> window onto that sheet, and frame animation slides the sheet behind the
  window. A second tiny sheet holds what is stretched smoothly: the lane running away, the discs of light, steam.

(What follows first is the picture as rounds 3 to 6 laid it out; the paragraphs from "Round 7" on say what has
changed since, and the two on round 8 describe it as it is now.)
The picture (round 3: neon on both sides, rain, and a ground that is land with puddles; round 5: lit windows;
round 6: the cross twice as large, a koi of another colour, puddles and rings under the air conditioners)
  We stand in a cross street and look at two buildings with a lane between them. There is no sky anywhere: a slab
  with a strip of pink light closes the top, and the buildings go up behind it however tall the window is.
  Everything is tied to the bottom of the chat column (the kerb is CURB pixels down a 720-pixel frame whose bottom
  meets the column's) and to its left edge, its right edge or its middle. The dark is violet; the light is neon:
  pink, cyan, violet and jade.
    left          the plaster building. From the top: 酒 in a ring of pink neon; the tall cyan light box (a bowl, a
                  drop, a bolt; its middle face stutters, and its light on the wall and the ground with it); beside
                  it a room where a screen's light flickers in both windows (in stripes through the blind of
                  one); on the first storey two rooms lit, violet behind a blind and pink beside it; koi made of
                  light, holograms, that swim to and fro in the air (one beside the ring; two in front of the
                  first storey, passing each other, one cyan and one pink with green fins); 電玩 in violet
                  over an arcade of old screens in the alcove (cyan, pink and green static). The air conditioner
                  over the arcade turns its fan and lets a drop fall twice a minute, on to the shell of a snail
                  that carries two glowing mushrooms: the snail flinches, goes in (the mushrooms flare) and comes
                  out again when it feels safe.
    right         the tiled building, slate blue. From the top: 夜市 in pink neon (its lower character goes out now
                  and then) over arrow heads of cyan light running down; a billboard, a screen whose scan lines
                  crawl (a bowl of noodles, 麵, 24H); the jade cross of an all-night pharmacy, large, pulsing, a
                  moth circling its corner and a gecko that creeps up on the moth every minute, snaps, misses,
                  turns and walks home; over the shop front two air conditioners side by side, their fans turning,
                  each dripping into a small puddle on the pavement, where the drop strikes and a ring spreads
                  until the next one; at the foot two vending machines (cyan, and the right one pink) and the
                  pharmacy's window, barred, the light on inside: a tube under the ceiling and the room jade under
                  it.
    middle        the lane: dark, out of focus. A violet haze at its far end, and along its walls the lane's signs
                  as soft lights of every neon colour. Each building's edge toward the lane goes back into the dark
                  under a shade, so that there is no vertical line beside the reading column.
    underfoot     land, and water standing on it. A pavement of slabs along the buildings, a kerb, the road with a
                  double yellow line and a manhole cover that steams. The ground is one opaque shape with holes in
                  it, the puddles; under it the foot of each building is drawn a second time upside down, so each
                  puddle shows what really stands over it (the arcade's screens, the koi passing, the vending
                  machines, the pharmacy's window), and rings spread on them where the rain strikes.
    the weather   fine rain, slanting, in two layers; drips from the awning, the signs, the billboard and the
                  air conditioners.
  Round 7, stage B (2026-11-25): the road is asphalt (grain, mended patches, cracks, a seam, 慢 in worn road paint),
  three opaque sprites with the puddles as holes in them, their edges smooth as water finds its level; two small
  puddles more on each side, the gutter's water running to a grate at each edge; rain strikes the road everywhere
  (one wide sprite of frames, mirrored for the right); a flattened box on the left pavement, a crushed can by the
  vending machines. The far lane is painted (paint.py): walls running back with rows of small lit windows, signs as
  soft lights, a footbridge, cables; over it signs in the middle distance (冰室 眼鏡 書 錶 電器 藥 花) which only a wide
  window shows, and three hairline cables across the lane. A frog at the left's lowest puddle leaps in and out every
  47 s; sparks fall from the light box's cable when it stutters; a vent pipe by the pharmacy puffs steam every 12 s.
  Upstairs on the right a room is lit violet, and in another a screen flickers in both windows (behind the bars
  of one and the cage of the other): a room's windows share its light.
  Lit windows are lights drawn behind the wall, whose glass is half see-through: what stands in front of the light
  (bars, a blind's slats) is dark against it, and that is what makes a window read as lit from inside.
  Round 8, stage A (2026-11-25): each near building has a side wall running back into the lane (side.py), crisp pixel
  art in perspective tied to the building's inner edge, so that the corner is the same at every width: the front's
  storeys, ledges, window rows and conduit go round the corner and run toward the vanishing point; windows
  foreshortened, a few rooms lit dimly behind blinds or bars; a shutter, a door with a lamp over it and its light on
  the floor, a meter box, plastic crates and a bin, an air conditioner seen from the side, a down pipe; a strip of
  pavement with its kerb along the foot, a gutter, the wet floor giving back the lamp. With depth the wall loses
  contrast, takes the haze's violet and goes into the lane's dark; the lights near the corner catch its ledges, sills
  and jambs. The fronts grow only a little darker toward their corners (they went to black until then: a board). The
  signs in the middle distance hang on the side walls on brackets, larger the nearer, in Japanese and English: アイス
  メガネ BOOKS とけい at the left, でんき くすり FLOWER at the right, each with its glow and its streak on the wet floor;
  a wide column shows the near ones, a wider one all. The far picture keeps only what is far (the haze, the
  footbridge, the cables) and is narrower. The pavement's back edge across the lane's mouth is a dropped kerb. The
  school of neon tetras round the light box is gone.
  Round 8, stage B (2026-11-25): robots live here (robots.py; our own design: steel bodies, lamp eyes or a visor, no
  screen for a face, no clothes). In the arcade two sit on a bench of plastic crates, seen from behind, watching a
  television on the back wall (the weather, the news, an advertisement for the machines' can, noise between) and
  talking about it: one turns and speaks, the other answers, nods, points at the screen. At the cyan vending machine
  (mirrored now, so that its slot and buttons face him) one buys a can: a coin, a button, a wait, bent to the tray, the
  can raised. On the right's fourth storey one opens the window (the cage moved to the window over it) and leans out
  on its forearms, looks down the street, at the fish, holds a hand out to the rain, and goes in again. The arcade's
  inside is new (an upright cabinet with the pong game, the television, the monitors on a steel cabinet, crates). The
  writing is Japanese and English, 酒 alone Chinese: ゲーム すし HOTEL ネット DENTAL ゆ REPAIR, on the billboard ラーメン
  24H, TEA NEW, HOLO FISH, on the road 止まれ. The vending machines' buttons light one after another. In wide columns
  the lane has its neon back: more rooms lit on the side walls, brighter, tubes of neon without words (a ledge, an
  upright, an arrow), the near hanging signs' light on the walls (side.LitWall).

What carries over from the earlier themes
  Everything that must be seen sits within 180 art pixels of an edge, because the reading column and the frosted
  message box cover the middle. Everything that glows is a soft image that fades out with no edge. One art pixel is
  --u CSS px (2, or 1.6 at 125 % display scaling, which the theme's CSS signals by making the picture FLAG px
  taller). The scene's <style> is text inside an XML document, so it must not contain "<".

T3 limits: 100000 characters of css (since T3 Code 0.1.11, nightly 20261117.4825; it was 20000, then 50000), no backslash, no
image-set(/src(, and every url( must start with data: or #.
"""
import base64
import io
import json
import math
import os
import pathlib
import random
import re
import string

import art
import paint
import robots as R
import side

OUT = pathlib.Path(__file__).parent
LIMIT = 100000
W, H = 1280, 720         # the frame the street is laid out in, and the widest column the rows cover
COLOURS = 200             # (round 7 stage B: the road's tones; round 8 stage B: the robots' steel. Under 256 with SIDE_COLOURS, so it is stored with a palette)
SIDE_COLOURS = 36         # (round 8) ... and the side walls with their signs have this many more (see Scene)
LIGHT_COLOURS = 24        # (round 8, stage B) ... and the lane's light in wide columns (side.LitWall's overlay) these
FAR_Q = 80               # the quality the far lane's picture is stored at (AVIF)
FLAG = 10000             # CSS px added to the picture's height at 125 % display scaling, to tell the scene about it
CURB = 550               # y of the buildings' feet in the frame: the paving is the 170 pixels below it
TILE = 192               # the paving's tile repeats every so many pixels
LW, RW, ST, GF = art.LW, art.RW, art.STOREY, art.GROUND
TOP = CURB - GF          # the top of the ground floors
EDGE = 26                # how much of a building's front grows a little darker toward its corner (round 8: it went
                         # all the way into the dark over 44 pixels until then, which made each building a board)
EDGE_O = art.SHADE_O             # ... and how dark it grows there
DROP = 29                # seconds between the air conditioner's drops, which is the snail's round
HUNT = 64                # ... the gecko's
SWIM = 30                # ... and the koi's
# for measuring what each new thing costs (tools/costrun.py): NEON_WITHOUT=name,name leaves those parts out, and
# NEON_OUT=name.json writes only that theme file
WITHOUT = set(filter(None, os.environ.get("NEON_WITHOUT", "").split(",")))
EXP = set(filter(None, os.environ.get("NEON_EXP", "").split(",")))      # trials of other ways, for measuring only
# the names: betta, ray, jelly, proj (the projectors), glitch (the holograms' tearing), storeys (every storey the base one), upper
# (lit rooms, cages, air conditioners and the fade upstairs), signs (the five upstairs), board (the billboard's
# other pictures). Without all of them but glitch and board, what is left is part A1 of round 7, and so on
# Stage B adds: splash (rain striking the road), gutter (its water running to the grate), street (the box and the can),
# midsigns (the signs in the middle distance), cables (the three across the lane), frog, sparks, vent. And NEON_EXP
# for measuring only: flatroad (stage A's flat road with the same puddles), flatmid (the tile between the sides flat),
# nofar (no picture of the far lane)
# Round 8, stage A: the tetras are gone (and their name with them); midsigns became lanesigns (the signs hanging on
# the side walls, with their glow and their streaks on the floor), and sides is new (the two side walls, their
# pieces, and the dropped kerb across the lane's mouth)
# Round 8, stage B adds: pair (the two robots in the arcade), tv (the television's programme and its light), buyer (the
# robot at the vending machine), winbot (the one at the window), vendrun (the machines' running lights), lanelight
# (side.LitWall's overlay on the side walls in wide columns, with the near hanging signs' light on the walls)


def opt(name, s):
    """s, unless the part name is left out (NEON_WITHOUT)."""
    return "" if name in WITHOUT else s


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


def pc(seconds, of):
    """A moment in a cycle, as a keyframe percentage."""
    return n(round(seconds / of * 100, 1)) + "%"


# where things are (frame coordinates; on the right, x counts from the column's right edge)
UP = [TOP - i * ST for i in range(7)]              # UP[i]: the top of storey i (0: the ground floor)
MIRROR = CURB + art.KERB                           # where the ground meets the buildings: the puddles mirror about this line
WALK = 16                                          # the pavement's depth; then the kerb stone, then the road
ROAD = MIRROR + WALK + 5
SIGN = (116, UP[3] - 8)                            # the light box, on the pier of the third storey
RING = (34, UP[4] + 8)                             # the bar's ring, between the fourth storey's windows
ARCADE = (38, UP[3] + 44)                          # the arcade's sign, hung down the front between the windows
NIGHT = (-48, UP[4] + 50)                          # the night market's sign, on the blank of the fourth and third storeys
BOARD = (-104, UP[2] + 14)                         # the billboard, on the second storey
CROSS = (-76, UP[1] + 28)                          # the pharmacy's cross (30 x 30), a storey up from its window
VEND = (-114, -85)                                 # the two vending machines (their left edges)
HOSE = (art.AC_AT[0] + 31, UP[2] + art.AC_AT[1] + 23)          # the drain of the second storey's air conditioner
COOL = ((-118, TOP - 12), (-80, TOP - 12))         # the two air conditioners over the right shop front
KEG = (128, CURB - 23)
SNAIL = (KEG[0] - 1, KEG[1] - 12)
FALL = SNAIL[1] + 3 - HOSE[1]                      # how far the drop falls: to the snail's shell
GK = (-16, UP[1] + 46)                             # the gecko's place on the tiles (its middle)
FROG_T = 47                                        # the frog's round; its frames go round 40 times in it
FROG_A, FROG_B = (110, ROAD + 98), (92, ROAD + 111)  # where it sits (its feet's middle), and where it floats
RAIN = 312                                         # the rain's streaks repeat every so many pixels down their line

# puddles on the road: art.PONDS_L and art.PONDS_R (stage B: the road is three sprites, art.road(), with the
# puddles as holes in them)
# ... and the two small ones on the pavement under the air conditioners' drains (bands; they begin at y = MIRROR + 3)
PONDS_AC = (((1, -96, -79), (3, -100, -75), (2, -101, -74), (2, -97, -77)),
            ((1, -57, -41), (3, -61, -38), (2, -63, -36), (2, -58, -40)))
DRIPS = ((2.4, .6), (2.9, 2.))                     # the two drips' rounds in seconds, and how far into it each begins
STYLE = (
    # the window, which the scene follows: one art pixel is --u CSS px, the column is --w art pixels wide and --h
    # high
    "svg{--u:2;--H:100vh;"
    "--w:calc(100vw/var(--u));--h:calc(var(--H)/var(--u))}"
    f"@media (height>{FLAG - 1000}px){{svg{{--u:1.6;--H:calc(100vh - {FLAG}px)}}}}"
    # everything is drawn in art pixels, inside the group of this class. (--q, where in its cycle an animation
    # starts, is 0 unless an element says otherwise)
    ".S{scale:var(--u);--q:0s}"
    # tied to the floor (the 720-pixel frame moves down until its bottom meets the column's), to the right edge, and
    # to the middle
    f".F{{translate:0 calc(var(--h) - {H}px)}}.R{{translate:var(--w)}}.C{{translate:calc(var(--w)/2)}}"
    # frame animation: slide the sheet behind the sprite's window over three frames, back and forth (or round and
    # round: --d). Animated sprites are in the sheet's first column, so the <use> that shows the sheet through
    # their window is the one without an x
    "[href='#s']:not([x]){animation:r var(--p,.7s) var(--q) steps(3,jump-none) infinite var(--d,alternate)}"
    f"@keyframes r{{to{{translate:-{art.PITCH * 2}px}}}}"
    # cyan turned to pink (a second screen, the second vending machine)
    ".h{filter:hue-rotate(145deg)}"
    # paths are hairlines, dark, not smoothed (the picture is pixels): cables, joints. Everything else that is a path
    # says how it differs
    "path{stroke:#07050c;stroke-width:.5;fill:none;shape-rendering:crispEdges}"
    # a projector's beam: three nested wedges of faint light (stage B)
    ".W{fill:#ccffff09;stroke:none}"
    # the gutter's water: short dashes running along the kerb to the grate
    f".o{{stroke:#9be6;stroke-width:1;stroke-dasharray:2 4;animation:c 40s linear infinite}}"
    # the ground: one opaque shape with holes in it (the puddles); the holes get a rim of wet light
    ".g{fill:#1b1628;stroke:#3a3350;stroke-width:1;fill-rule:evenodd}"
    # rain: long lines of which only dashes show; the group they are in falls by one repeat of the dashes, over
    # and over, so it never jumps
    f"#rn{{stroke:#aab6f259;stroke-dasharray:7 61 5 97 8 {RAIN - 178}}}"
    f"#rf{{animation:a 1s linear infinite}}@keyframes a{{to{{translate:0 {RAIN}px}}}}"
    # a drip: a line of which one short dash shows, and the dash runs down it: it hangs at the top, lets go and falls
    # faster and faster, and is gone past the line's end until the next. (The billboard's scan lines crawl by the
    # same keyframes. Keyframes have short names: a the rain, c a dash running down its line, f the mushrooms,
    # g and h the gecko's turn and the moth, j a hologram's turn, b its rise and fall; i, I, B, T, Y, J and K the
    # holograms' ways; r<n> a sprite's frames, G<name> a hologram's glitch, S<name> pictures shown in turn)
    f"@keyframes c{{to{{stroke-dashoffset:-{RAIN}}}}}"
    ".d{stroke:#bff;stroke-width:1;stroke-dasharray:3 400;animation:c var(--t,2.6s) var(--q) cubic-bezier(.6,0,1,.5) infinite}"
    # neon flickers: unevenly, and never far down
    ".x{animation:x var(--f,2.3s) var(--q) infinite}@keyframes x{17%{opacity:.75}36%{opacity:.95}55%{opacity:.7}78%{opacity:.9}}"
    # a sign stutters: three short blinks every 19 s. What goes dark with it shows (--o, --i: 0 and .8); what it
    # lights dims (1 and .55)
    # (two rules written out, not one with custom properties in its keyframes: a var() in keyframes costs style work
    # in every frame)
    ".q{animation:q 19s var(--q) infinite}@keyframes q{0%,88%,89.2%,90.6%,92%,to{opacity:0}88.6%,89.9%,91.3%{opacity:.8}}"
    ".Q{animation:Q 19s var(--q) infinite}@keyframes Q{0%,88%,89.2%,90.6%,92%,to{opacity:1}88.6%,89.9%,91.3%{opacity:.55}}"
    # the air conditioner's drop: it gathers, lets go and falls faster and faster, on to the snail's shell
    f"#dr{{animation:d {DROP}s cubic-bezier(.5,0,1,.6) infinite}}"
    f"@keyframes d{{0%,{pc(DROP - 1.6, DROP)}{{translate:0;opacity:0}}{pc(DROP - 1.55, DROP)}{{opacity:1}}to{{translate:0 {FALL}px}}}}"
    # ... and the snail: half a second later it flinches, then it is gone into its shell for four seconds, peeps
    # out, and is itself again. (Half way round it dips its horns once, for no reason.) The sheet is stepped behind
    # its window by this rule instead of the general one
    f"#sn{{animation:n {DROP}s steps(1) infinite}}"
    f"@keyframes n{{0%,{pc(5.5, DROP)},{pc(17.5, DROP)},to{{translate:0}}{pc(.5, DROP)},{pc(4.6, DROP)},{pc(17.2, DROP)}{{translate:-{art.PITCH}px}}{pc(.85, DROP)}{{translate:-{art.PITCH * 2}px}}}}"
    # its mushrooms flare while it hides
    f"#mu{{animation:f {DROP}s infinite}}@keyframes f{{0%,{pc(.5, DROP)},{pc(6, DROP)},to{{opacity:.5}}{pc(1, DROP)},{pc(4, DROP)}{{opacity:1}}}}"
    # steam: a wisp swells where it comes out of the manhole (the group's origin), lets go, rises, spreads and thins
    ".u{animation:u 6.4s var(--q) infinite}"
    "@keyframes u{0%{opacity:0;transform:scale(.5,.8)}22%{opacity:.85;transform:translateY(-7px) scale(.9,1.9)}to{opacity:0;transform:translate(6px,-56px) scale(1.9,3.4)}}"
    # the gecko: every minute it darts at the moth, waits there, then turns (the second animation mirrors it) and
    # walks home
    f"#gk{{animation:e {HUNT}s infinite,g {HUNT}s steps(1) infinite}}"
    f"@keyframes e{{0%,40%,76%,to{{translate:{GK[0]}px {GK[1]}px}}41%,58%{{translate:{GK[0] - 15}px {GK[1] - 24}px}}}}"
    "@keyframes g{58.5%{scale:-1 1}77%{scale:1}}"
    # the moth circles the cross
    "#mo{animation:h 7s ease-in-out infinite}@keyframes h{25%{translate:7px -5px}50%{translate:12px 3px}75%{translate:4px 7px}}"
    # a hologram swims to and fro: its way (keyframes of its own, written out by Scene.swim()), turned round half way
    # by j, rising and sinking a little by b, flickering by x: four animations on one element
    "@keyframes j{50%{scale:-1 1}}@keyframes b{to{transform:translateY(5px)}}"
    # what is high up is drawn only where the window is tall enough to show it: the frame's top lies 720 - h down, so
    # a thing whose lowest pixel is at y shows only if h > 720 - y. Class v1 needs h > 520, v2 h > 600, v3 h > 700
    # (above the top of the maximised window: a portrait window only). Hidden, its animations do not run, and
    # each that runs costs drawing time in every frame, seen or not
    + "".join(f".v{i}{{display:none}}@media (height>{round(1.6 * x) + FLAG}px),(height>{2 * x}px) and (not (height>{FLAG - 1000}px))"
              f"{{.v{i}{{display:inline}}}}" for i, x in ((1, 520), (2, 600), (3, 700)))
    # (round 8) ... and the signs that hang on the side walls only where the column is wide enough that none of them
    # lies behind the text (46rem, 230 art pixels either side of the middle): class w1 the near ones, which end 86
    # from a corner (a column of 964 art pixels, 1542 CSS px at 125 %, 1928 at 100 %), class w2 the far ones, which
    # end 149 from it (1090: 1744 and 2180)
    + "".join(f".w{i}{{display:none}}@media (width>{2 * x}px),(width>{round(1.6 * x)}px) and (height>{FLAG - 1000}px){{.w{i}{{display:inline}}}}"
              for i, x in ((1, 964), (2, 1090)))
)

# seconds per sweep of an animated sprite's three frames. (A raindrop's ring has the rule's default, .7, and no
# pace of its own, so that a ring under an air conditioner can be given its drip's.)
PERIOD = {"Fn": .42, "Mt": .16, "Ch": .75, "Cr": 1.5}
# sprites whose frames go round and round instead of back and forth
ROUND = {"Fn", "Ch", "Rp"}
# sprites that appear once in the scene: they need no definition of their own (see Scene.once)
ONCE = {"Gl", "Gr", "Sg", "Gk", "Fn", "Sn", "Mt", "Ny", "Nj", "Nd", "Ch", "Ko", "Aw", "Kg", "Cr", "Bb", "Mh",
        "Ma", "Mb", "Mc", "Bt", "Ry", "Pw", "Lv", "Wk", "Yk", "Xl", "Rl", "Cn", "Fg", "Sk", "Vt",
        "Wa", "Wb", "Wc", "Wd", "Ka", "Kb", "Kc", "Kd", "Ua", "Ub", "Uc", "Ud",
        "Pr", "Tv", "By", "Wn", "Vr", "Xa", "Xb", "Xc", "Xd"}
# sprites whose frames are not three PITCH apart, or that are holograms: seconds per sweep of the frames, round and
# round (True) or back and forth, and for a hologram about how long its whole round is: in it the frames go round
# many times, dim now and then for a moment (a flicker) and tear twice near its end (a glitch), all written out as one
# sequence of frames (Scene.holo()). Each kind has its own round, so that they never all tear at once
FRAMES = {"Ko": (.8, False, 19), "Bt": (1.4, True, 23), "Ry": (3.6, True, 29),
          "Jf": (2.4, True, 21), "Sx": (.72, True, None), "Ma": (3., True, None), "Mb": (1.5, False, None), "Mc": (1.4, True, None),
          "Vr": (2.4, True, None)}
# sprites that show their frames in a sequence of their own: (frame, seconds) in turn. The billboard: the noodles
# (longest), the bubble tea, the noodles, the hologram fish, with the picture torn by noise between; the pawnshop's
# sign: lit, dark for a moment, then its ring, then its character
SEQ = {"Bb": ((0, 10), (1, .15), (3, .15), (2, 6), (3, .15), (1, .15), (0, 8), (1, .15), (3, .15), (4, 6), (3, .15), (1, .15)),
       "Pw": ((2, 11), (0, .9), (1, .8)),
       # (stage B) sparks from the light box's cable, in step with its stutter (class q: blinks at 88.6, 89.9 and 91.3 %
       # of 19 s); a puff of steam from the vent pipe every 12 s
       "Sk": ((0, 16.834), (1, .076), (2, .095), (3, .076), (1, .076), (2, .095), (3, .095), (1, .076), (2, .095), (3, .114), (0, 1.368)),
       "Vt": ((0, 10.4), (1, .3), (2, .4), (3, .45), (4, .45)),
       # (round 8, stage B) the robots' rounds (robots.py), and the television's programme: the weather, the news,
       # the advertisement, noise between (each picture's two frames alternate by a second animation, Tq)
       "Pr": R.PAIR_ROUND, "By": R.BUY_ROUND, "Wn": R.WIN_ROUND,
       "Tv": ((0, 7.2), (3, .2), (1, 9), (3, .2), (2, 4.4), (3, .2))}
TV_FLIP = 1.1            # seconds for a picture's two frames on the television
# the storeys from the first up, left and right (art.LEFT, art.RIGHT): no two neighbours alike among the lowest
# nine; the first and third on the left and the first, third and fourth on the right keep the windows the lit rooms
# of earlier rounds were made for
LSEQ = ("Sa", "Sb", "Sc", "Sd", "Se", "Sf", "Si", "Sj", "Sd", "Se", "Sf", "Si", "Sj", "Se", "Sf", "Si")
RSEQ = ("Ta", "Tb", "Tc", "Td", "Te", "Tf", "Th", "Tj", "Tk", "Tf", "Th", "Tj", "Tk", "Tf", "Th", "Tj")
if "storeys" in WITHOUT:
    LSEQ, RSEQ = ("Sa",) * 16, ("Ta",) * 16
if "board" in WITHOUT:
    del SEQ["Bb"]



def lands(length, x1=.6, y1=0., x2=1., y2=.5):
    """The share of its round after which a drip's dash reaches the end of a line `length` pixels long. (The dash
    runs RAIN pixels in a round, eased by cubic-bezier(x1, y1, x2, y2): the timing of the rule .d.)"""
    lo, hi = 0., 1.
    for _ in range(40):
        t = (lo + hi) / 2
        if 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3 < length / RAIN:
            lo = t
        else:
            hi = t
    return 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3


def pond(x, y, bands):
    """The outline of a puddle as a closed subpath: stepped, as pixels are. It runs along pixel centres, so that
    the rim, one pixel wide, falls on whole pixels."""
    d = f"M{x + bands[0][1]}.5 {y}.5h{bands[0][2] - bands[0][1]}"
    for (h, _, r), nxt in zip(bands, bands[1:] + (None,)):
        d += f"v{h}" + (f"h{nxt[2] - r}" if nxt and nxt[2] != r else "")
    d += f"h{bands[-1][1] - bands[-1][2]}"
    back = bands[::-1]
    for (h, l, _), prv in zip(back, back[1:] + (None,)):
        d += f"v-{h}" + (f"h{prv[1] - l}" if prv and prv[1] != l else "")
    return d + "z"


class Scene:
    def __init__(self):
        self.kf = {}                                       # keyframes the scene's elements add: name -> rule
        self.tl = {}                                       # the holograms' rounds (see holo())
        (cs, self.cc), (ss, self.sc) = art.build()
        # (round 8: the side walls and their signs, laid out together on the sheet, are reduced to colours of their
        # own, so that the other sprites keep theirs: COLOURS for those, SIDE_COLOURS more for the walls)
        y0, y1, x0, x1 = art.TALL_REGION
        xs = art.LIGHT_REGION[2]
        tall = cs[y0:y1, x0:xs].copy()
        light = cs[y0:y1, xs:x1].copy()
        cs[y0:y1, x0:x1] = 0
        cs = art.reduce_palette(cs, COLOURS)
        cs[y0:y1, x0:xs] = art.reduce_palette(tall, SIDE_COLOURS)
        # (round 8, stage B: the lane's light, side.LitWall's overlay, has colours of its own, so that the walls keep
        # stage A's)
        cs[y0:y1, xs:x1] = art.reduce_palette(light, LIGHT_COLOURS)
        self.cs = cs
        self.crisp = webp(art.to_img(self.cs))
        self.blurred = webp(art.to_img(ss))
        # the far lane, painted (paint.py) and stored with loss
        b = io.BytesIO()
        paint.to_img(paint.paint()).save(b, "AVIF", quality=FAR_Q, speed=1)
        self.far = b.getvalue()
        self.far_uri = "data:image/avif;base64," + base64.b64encode(self.far).decode()
        self.sheet_size = (cs.shape[1], cs.shape[0])
        self.soft_size = (ss.shape[1], ss.shape[0])

    def inner(self, name):
        """What the <use> that shows the sheet carries for this sprite: its pace, its direction, its own rule."""
        if name == "Sn":
            return " id='sn'"
        x, y, w, h, nf = self.cc[name]
        pt = art.pitch(w)
        if name in SEQ:
            seq = SEQ[name]
            total = sum(t for _, t in seq)
            stops, at = "", 0.
            for f, t in seq:
                stops += f"{pc(at, total)}{{translate:-{f * pt}px}}".replace("translate:-0px", "translate:0")
                at += t
            self.kf["S" + name] = f"@keyframes S{name}{{{stops}}}"
            if name == "Tv":
                self.kf["Tq"] = f"@keyframes Tq{{50%{{transform:translateY(-{R.TV_H + 1}px)}}}}"
                return f" style='animation:S{name} {n(round(total, 2))}s steps(1) infinite,Tq {n(TV_FLIP)}s steps(1) infinite'"
            return f" style='animation:S{name} {n(round(total, 2))}s steps(1) infinite'"
        if name == "Pj":
            # (the projectors' lenses: each projector's <use> names its keyframes and round, those of the hologram it
            # projects, and begins them where that one begins)
            return " style='animation:var(--pn) var(--pt) var(--q) steps(1) infinite'"
        if name in FRAMES and FRAMES[name][2]:
            T, _ = self.holo(name)
            return f" style='animation:F{name} {n(T)}s var(--q) steps(1) infinite'"
        if name in FRAMES:
            t, rnd, g = FRAMES[name]
            d = pt * (nf - 1)
            key = "r" if d == art.PITCH * 2 else f"r{d}"
            self.kf[key] = f"@keyframes {key}{{to{{translate:-{d}px}}}}" if key != "r" else ""
            a = f"{key} {n(t)}s var(--q) steps({nf},jump-none) infinite" + ("" if rnd else " alternate")
            if g:
                tr = f"{{transform:translateY(-{h + 1}px)}}"
                self.kf["G" + name] = (f"@keyframes G{name}{{0%{{transform:none}}{pc(g - .62, g)}{tr}{pc(g - .5, g)}{{transform:none}}"
                                       f"{pc(g - .36, g)}{tr}{pc(g - .26, g)}{{transform:none}}}}")
                a += f",G{name} {g}s var(--q) steps(1) infinite"
            return f" style='animation:{a}'"
        st = [f"--p:{n(PERIOD[name])}s"] if name in PERIOD else []
        st += ["--d:normal"] if name in ROUND else []
        return f" style='{';'.join(st)}'" if st else ""

    def window(self, name, cells, sheet):
        x, y, w, h, nf = cells[name]
        pos = (f" x='{-x}'" if x else "") + (f" y='{-y}'" if y else "")
        assert sheet != "s" or (nf > 1) == (x == 0), name      # see the frame animation rule in STYLE
        # (a soft image is centred on its own origin, so that the scene places it by its middle. Its place and size
        # must be attributes: x, y, width and height given by a rule in the style are not applied to a nested svg)
        org = (f" y='{n(-h / 2)}'" if name == "cn" else f" x='{n(-w / 2)}' y='{n(-h / 2)}'") if sheet == "b" and name != "sh" else ""
        return f"<svg id='{name}'{org} width='{w}' height='{h}'><use href='#{sheet}'{pos}{self.inner(name) if sheet == 's' else ''}/></svg>"

    def holo(self, name):
        """A hologram's whole round: its frames go round (or back and forth) many times; a few times it dims for a
        moment, now and then twice in quick succession; near the end it tears twice. Adds its keyframes, F<name>,
        and those of the lens of its projector, L<name> (lit, or dim while the hologram is dim or torn). Returns the
        round's length and the moments the lens changes."""
        if name in self.tl:
            return self.tl[name]
        x, y, w, h, nf = self.cc[name]
        pt = art.pitch(w)
        t, rnd, g = FRAMES[name]
        dt = t / nf
        seq = list(range(nf)) if rnd else list(range(nf)) + list(range(nf - 1, -1, -1))
        k = max(1, round(g / (dt * len(seq))))
        T = round(k * dt * len(seq), 2)
        rng = random.Random(name)
        dims = []
        for i in range(4):
            a = rng.uniform(.04, .86) * T
            d = rng.uniform(.07, .18)
            dims.append((a, a + d))
            if i == 0:
                dims.append((a + d + .09, a + d + .19))
        torn = [] if "glitch" in WITHOUT else [(T - .62, T - .5), (T - .36, T - .26)]
        points = sorted({round(j * dt, 3) for j in range(k * len(seq))} | {round(v, 3) for iv in dims + torn for v in iv})
        stops, lamp, last, lastl = "", "", None, None
        for ts in points:
            if ts >= T:
                continue
            f = seq[int(ts / dt + 1e-6) % len(seq)]
            row = 1 if any(a <= ts < b for a, b in torn) else 2 if any(a <= ts < b for a, b in dims) else 0
            at = n(round(ts / T * 100, 2)) + "%"
            if (f, row) != last:
                stops += f"{at}{{translate:{-f * pt}px{f' {-row * (h + 1)}px' if row else ''}}}".replace("translate:0px}", "translate:0}")
                last = (f, row)
            if (row > 0) != lastl:
                lamp += f"{at}{{translate:{-art.PITCH if row else 0}px}}".replace("translate:0px", "translate:0")
                lastl = row > 0
        self.kf["F" + name] = f"@keyframes F{name}{{{stops}}}"
        self.kf["L" + name] = f"@keyframes L{name}{{{lamp}}}"
        self.tl[name] = (T, lamp)
        return self.tl[name]

    def frog(self):
        """The frog at the far rim of the left's lowest puddle. It sits, its throat swelling and sinking; about every
        47 s it leaps into the puddle (a ring spreads where it lands), only its head shows for a while, then it leaps
        out to its place, now facing the other way, and turns round again while it sits. Three animations: where it
        is and which way it faces (Fp), which of its four cells shows (Fr), and its frames stepped across (the general
        rule: the throat, the ring)."""
        _, y, w, _, _ = self.cc["Fg"]
        T, h = FROG_T, art.FROG_H + 1
        (ax, ay), (bx, by) = FROG_A, FROG_B
        mx, my = (ax + bx) / 2, min(ay, by) - 6
        jump, land, calm, out = T - 7.4, T - 7.05, T - 5.875, T - 1.
        P = lambda t: n(round(t / T * 100, 2)) + "%"          # (two decimals: .03 s is .06 %)
        self.kf["Fp"] = (f"@keyframes Fp{{0%{{translate:{ax}px {ay}px;scale:-1 1}}40%{{scale:-1 1}}40.1%{{scale:1}}"
                         f"{P(jump)}{{translate:{ax}px {ay}px}}{P(jump + .17)}{{translate:{n(mx)}px {my}px}}"
                         f"{P(land)},{P(out)}{{translate:{bx}px {by}px}}{P(out)}{{scale:1}}{P(out + .03)}{{scale:-1 1}}"
                         f"{P(out + .17)}{{translate:{n(mx)}px {my}px}}{P(out + .35)},to{{translate:{ax}px {ay}px;scale:-1 1}}}}")
        self.kf["Fr"] = (f"@keyframes Fr{{0%{{transform:none}}{P(jump)}{{transform:translateY(-{h}px)}}{P(land)}{{transform:translateY(-{2 * h}px)}}"
                         f"{P(calm)}{{transform:translateY(-{3 * h}px)}}{P(out + .03)}{{transform:translateY(-{h}px)}}{P(out + .35)}{{transform:none}}}}")
        return (f"<g style='animation:Fp {T}s linear infinite'><svg x='-{w // 2}' y='-{art.FROG_H}' width='{w}' height='{art.FROG_H}'>"
                f"<g style='animation:Fr {T}s steps(1) infinite'><use href='#s' y='-{y}' style='--p:{n(T / 40)}s;--d:normal'/></g></svg></g>")

    def once(self, name, x=0, y=0, extra=""):
        """A sprite that is used only once: its window written straight into the scene (no <use>, no id)."""
        sx, sy, w, h, nf = self.cc[name]
        h = R.TV_H if name == "Tv" else h                  # (its frames are two pictures one over the other)
        assert name in ONCE and (nf > 1) == (sx == 0), name
        pos = (f" x='{-sx}'" if sx else "") + (f" y='{-sy}'" if sy else "")
        at = (f" x='{n(x)}'" if x else "") + (f" y='{n(y)}'" if y else "")
        return f"<svg{extra}{at} width='{w}' height='{h}'><use href='#s'{pos}{self.inner(name)}/></svg>"

    def swim(self, key, stops, t, q=0., bob=3.1, turn=True):
        """The animations of a hologram that swims: its way (keyframes named key: stops are (percentages, x, y)), its
        turn half way (j), its rise and fall (b); q: how far into its round it begins, which its frames (with their
        flicker and glitch) also take (--q). Returns the style attribute."""
        self.kf[key] = f"@keyframes {key}{{" + "".join(f"{ps}{{translate:{n(x)}px {n(y)}px}}" for ps, x, y in stops) + "}"
        dq = f" -{n(q)}s" if q else ""
        a = [f"{key} {n(t)}s{dq} linear infinite"] + ([f"j {n(t)}s{dq} steps(1) infinite"] if turn else [])
        a += [f"b {n(bob)}s{dq} ease-in-out infinite alternate"] if bob and "nobob" not in EXP else []
        return f" style='{f'--q:-{n(q)}s;' if q else ''}animation:{','.join(a)}'"

    @staticmethod
    def put(ref, x, y, extra=""):
        return (f"<use href='#{ref}'{extra} x='{n(x)}' y='{n(y)}'/>").replace(" x='0'", "").replace(" y='0'", "")

    @staticmethod
    def soft(ref, cx, cy, kx, ky=None, o=None, extra=""):
        """A soft image, enlarged kx by ky times and centred on (cx, cy); o: its opacity."""
        ky = kx if ky is None else ky
        k = "" if kx == ky == 1 else f"scale({n(kx)})" if kx == ky else f"scale({n(kx)} {n(ky)})"
        at = f"translate({n(cx)} {n(cy)})" if cx or cy else ""
        return f"<use href='#{ref}'{extra}{'' if o is None else f' opacity={chr(39)}{n(o)}{chr(39)}'} transform='{at}{k}'/>"

    @staticmethod
    def stack(ident, storey):
        """Storeys stacked as high as any window: two (ident + 0), four (ident + 1), eight (ident: 640 pixels, from
        480 above its origin to 160 below). Placed by tower()."""
        return (f"<g id='{ident}0'><use href='#{storey}'/><use href='#{storey}' y='{ST}'/></g>"
                f"<g id='{ident}1'><use href='#{ident}0'/><use href='#{ident}0' y='-{2 * ST}'/></g>"
                f"<g id='{ident}'><use href='#{ident}1'/><use href='#{ident}1' y='-{4 * ST}'/></g>")

    def tower(self, ident, x, foot):
        """Sixteen storeys upward from y = foot (the bottom of the lowest storey): 1280 pixels, the tallest window."""
        return self.put(ident, x, foot - 2 * ST) + self.put(ident, x, foot - 10 * ST)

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
        # a koi's body with its light, about its own middle; a jellyfish's, about the middle of its bell; an air
        # conditioner with its fan turning
        # (the koi shimmer all the time again, as they did up to round 6: the user asked for it back after round 8,
        # knowing its cost. NEON_EXP=noshimmer leaves it out, for measuring)
        shim = "" if "noshimmer" in EXP else " class='x' style='--f:1.7s'"
        if "shimspr" in EXP:                               # (trial: only the fish shimmers, its light stays still)
            p.append("<g id='kf'>" + self.soft("cg", 0, 0, 4, 2.7, .47) + "<g" + shim + ">" + self.once("Ko", -19, -8) + "</g></g>")
        else:
            p.append("<g id='kf'" + shim + ">" + self.soft("cg", 0, 0, 4, 2.7, .47) + self.once("Ko", -19, -8) + "</g>")
        p.append("<g id='jl'>" + ("" if "noglow" in EXP else self.soft("pg", 0, 2, 2.6, 2.8, .38)) + self.put("Jf", -9, -8) + "</g>")
        p.append("<g id='af'><use href='#Ac'/>" + self.once("Fn", 4, 3) + "</g>")
        p.append("</defs>")
        return "".join(p)

    def build(self):
        # everything is in art pixels inside scaled groups; x runs from the left edge of the scene
        cc, sc = self.cc, self.sc
        self.parts = parts = {}
        put, soft, once = self.put, self.soft, self.once
        up, M = UP, MIRROR
        flip = f" transform='translate(0 {2 * M})scale(1 -1)'"        # upside down about the line where the ground begins

        def cage(x, y):
            """A cage balcony in front of the window whose top left corner is at (x, y)."""
            return put("Cg", x + art.CAGE[0], y + art.CAGE[1])

        def edge(x, k=1):
            """Shade over a building's last EDGE pixels toward the lane, deepening toward its corner, but only a little
            (EDGE_O): the corner is where the front meets its side wall, which is darker. x is where the shade
            begins; on the right it runs the other way (k = -1)."""
            # (EDGE_O is in the soft sheet's shade itself: an opacity on the element cost a layer of its own)
            return (f"<use href='#sh' transform='translate({x} {CURB + 6 - 1300})"
                    f"scale({n(k * EDGE / sc['sh'][2])} {n(1300 / sc['sh'][3])})'/>")

        def lit(x, y, colour, extra="", h=38, w=28):
            """A coloured light on in the room behind a window (whose glass is 28 x 38 with its corner at x, y). It is
            drawn before the storey: the glass is half see-through, the frame, the blind and the bars are not, so
            they stand dark against it. (Only glass shows it, so a wider light serves both windows of one room: a
            screen's light flickers in the two together. Light colours are written in three digits.)"""
            return f"<rect{extra} x='{x}' y='{y}' width='{w}' height='{h}' fill='{colour}'/>"

        def tower(seq, x):
            """The storeys from the first up, as seq names them (the first is drawn again in the mirrored group)."""
            return "".join(put(name, x, TOP - ST * k) for k, name in enumerate(seq, 1))

        def projector(x, y, face, aim, holo, q=0.):
            """A hologram projector: its plate on the wall at (x, y), its lens to the right (face 1) or the left (-1);
            its beam, a faint cone toward aim. Its lens dims when the hologram it projects (holo, begun q into its
            round) dims or tears."""
            if "proj" in WITHOUT:
                return ""
            lx, ly = x + 10.5 * face, y + 4
            a = math.degrees(math.atan2(aim[1] - ly, aim[0] - lx))
            T, _ = self.holo(holo)
            st = f" style='--pn:L{holo};--pt:{n(T)}s{f';--q:-{n(q)}s' if q else ''}'"
            st = "" if "staticlens" in EXP else st
            body = (put("Pj", x, y, st) if face > 0 else f"<use href='#Pj'{st} transform='translate({x} {y})scale(-1 1)'/>")
            # (the beam is two flat translucent wedges, a wide one to the hologram and a narrow one half as long over
            # it, so that it is brightest at the lens. A soft image of a cone, rotated, cost the graphics card more
            # than all the rest of a projector: about 1.5 ms a second each)
            ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
            L = math.hypot(aim[0] - lx, aim[1] - ly)

            def wedge(f, wd):
                ex, ey, hw = lx + ux * L * f, ly + uy * L * f, L * wd
                return (f"M{n(round(lx, 1))} {n(round(ly, 1))}L{n(round(ex - uy * hw, 1))} {n(round(ey + ux * hw, 1))}"
                        f"L{n(round(ex + uy * hw, 1))} {n(round(ey - ux * hw, 1))}Z")
            # (stage B: two nested wedges, the outer one wide and very faint, the inner one narrower, shorter and
            # fainter than the one wedge of stage A, so that the beam has no hard edge. A third cost an element each)
            beam = f"<path class='W' d='{wedge(1, .38)}'/><path class='W' style='fill:#ccffff12' d='{wedge(.7, .17)}'/>"
            # (no soft glow at the lens: six of them, small and still, cost the graphics card about 15 ms a second in
            # the trace of 2026-11-25, more than everything else the projectors are made of)
            return beam + body

        def ring(x, y, q):
            """A raindrop's ring on a puddle, its middle at (x, y); q: where in its round it begins."""
            return put("Rp", x - 6, y - 2, f" style='--q:-{n(q)}s'" if q else "")

        def U(i):
            """The top of storey i, for any i (UP goes up to the sixth)."""
            return TOP - i * ST

        koi_ends = "0%,to"
        # the betta hovers over the plain tiles between the cage and the down pipe, under the arrow heads: it drifts
        # right, turns, drifts back (stage B: it swam over the cage, where it could not be read)
        betta_way = (("0%,to", -38, 286), ("25%", -31, 282), ("45%,55%", -24, 285), ("75%", -32, 289))
        # the ray glides high on the right building, rising and sinking
        ray_way = (("0%,to", -150, 92), ("22%", -126, 78), ("45%,55%", -86, 86), ("78%", -118, 100))
        self.kf["J"] = "@keyframes J{from{translate:30px 128px}to{translate:36px 76px}}"
        self.kf["K"] = "@keyframes K{from{translate:80px 12px}to{translate:74px -46px}}"

        # ---- the lane, in the middle: dark all the way up (a plain dark field above the picture of the far lane,
        # which is dark along its top too), a haze at its end, the lane's signs as soft lights along its walls
        # (stage B: the far lane is a painted picture, paint.py, stored with loss and drawn paint.K times enlarged with
        # plain bilinear filtering; over it the mid-distance signs, crisp, and two more cables across the lane)
        X0, FH = paint.X0, paint.FAR_H
        Y0 = paint.FAR_Y0
        # (round 8: the plain dark goes all the way down behind the picture, which is narrower now)
        lane = (f"<g class='C'><rect x='-640' y='-700' width='1280' height='{700 + FH}' fill='#0f0a18'/>"
                + ("" if "nofar" in EXP else f"<image style='image-rendering:optimizeSpeed' x='-{X0}' y='{Y0}' width='{2 * X0}' height='{FH - Y0}' href='{self.far_uri}'/>")
                + "</g>")
        # ---- round 8: each near building's side wall, running back into the lane from its corner (side.py), in a near
        # and a far piece: both far pieces first, then both near ones, so that where the two walls overlap (the
        # portrait window) each near piece lies over the other wall's far one
        (_, _, ya), (_, _, yb) = side.pieces(-1)
        (_, _, yc), (_, _, yd) = side.pieces(1)
        N, XW = side.N, side.XW
        sides = opt("sides", once("Wb", LW + N, yb) + "<g class='R'>" + once("Wd", -RW - XW, yd) + "</g>"
                    + once("Wa", LW, ya) + "<g class='R'>" + once("Wc", -RW - N, yc) + "</g>")
        # ... the signs that hang on them, near (w1) and far (w2), each sign with its brackets, its glow, its light on
        # the wall and its streak on the wet floor
        sg = {k + c: side.signs(sd, g, part)[1:] for k, part in (("K", 0), ("U", 1))
              for c, (sd, g) in zip("abcd", ((-1, 1), (-1, 2), (1, 1), (1, 2)))}
        # (round 8, stage B) ... and in wide columns the lane's light: more rooms lit on each wall, brighter, neon tubes
        # without words, the front's light falling more strongly round the corner (side.LitWall), near (w1) and far
        # (w2), each only where it lies beside the text
        lo_ = {k + c: side.light_overlay(sd, part)[1:] for k, (sd, part) in zip("XXXX", ((-1, 0), (-1, 1), (1, 0), (1, 1))) for c in "abcd"[(2 * (sd > 0) + part):][:1]}
        sides += opt("lanelight", "".join(f"<g class='w{g}'>" + once(a, LW + lo_[a][0], lo_[a][1]) + "<g class='R'>" + once(b, -RW + lo_[b][0], lo_[b][1]) + "</g></g>"
                                          for g, a, b in ((1, "Xa", "Xc"), (2, "Xb", "Xd"))))
        sides += opt("lanesigns", "".join(f"<g class='w{g}'>" + "".join(once(k + a, LW + sg[k + a][0], sg[k + a][1]) for k in "KU")
                                          + "<g class='R'>" + "".join(once(k + b, -RW + sg[k + b][0], sg[k + b][1]) for k in "KU")
                                          + "</g></g>" for g, a, b in ((1, "a", "c"), (2, "b", "d"))))
        # ... and three hairline cables across the lane's mouth, over the walls
        sides += opt("cables", "<path class='C' d='M-640 70Q0 124 640 64M-640 188Q-40 222 640 176M-640 300Q60 318 640 296'/>")

        # ---- left, the plaster building
        sx, sy = SIGN
        cell = art.SIGN_CELLS[1]
        scr = R.SCREENS_NEW
        rx, ry = RING[0] + 16, RING[1] + 19                    # the middle of the bar's ring
        ax, ay = ARCADE
        left = (
            # behind the casements of the third storey's first window: a screen's light, in stripes through the blind
            # (as in the window across the lane, behind its bars; the two flicker at different paces)
            lit(13, up[3] + 31, "#4dd", " class='x' style='--f:1.1s' opacity='.7'", 26, 74)
            # upstairs, fewer rooms lit and dimmer, one with a screen in it
            + opt("upper", lit(59, U(7) + 31, "#3cc", " class='x v3' style='--f:1.3s' opacity='.6'", 26) + lit(59, U(8) + 19, "#c47")
                  + lit(13, U(9) + 19, "#175") + lit(13, U(12) + 19, "#86c"))
            + tower(LSEQ, 0)
            + cage(12, up[2] + 18) + cage(58, up[5] + 18) + opt("upper", cage(12, U(10) + 18) + put("af", art.AC_AT[0], U(6) + art.AC_AT[1], " class='v3'"))
            + put("af", art.AC_AT[0], up[2] + art.AC_AT[1])
            # the foot of the building, which the puddles give back (this group is drawn a second time, upside down,
            # under the ground): the first storey, where two rooms are lit (violet behind the blind of one window,
            # pink in the other), the arcade under its awning, the shade over the edge toward the lane
            + "<g id='lo'>" + lit(13, up[1] + 19, "#97e") + lit(59, up[1] + 19, "#d48")
            + put("Sa", 0, up[1]) + once("Gl", 0, TOP) + once("Aw", 4, TOP - 1) + edge(LW - EDGE)
            # the arcade's mouth, outlined with a tube of cyan light under the roof and down both sides
            + f"<path style='stroke:#4dd;stroke-width:1' d='M8 {CURB - 1}V{TOP + 12}H112V{CURB - 1}'/>"
            # (round 8) inside it, two robots on a bench of crates, seen from behind, watching the television on the
            # back wall and talking about it now and then (under the arcade's light, which falls on them)
            + opt("pair", once("Pr", *R.PAIR_AT))
            + soft("cg", 60, TOP + 40, 12, 9, .28)
            # the three screens (the same picture, turned pink and green) with their light (round 8: the pink one is
            # in the upright cabinet at the left now)
            + once("Ma", *scr[0]) + once("Mb", *scr[1], " class='h'") + once("Mc", *scr[2], " style='filter:hue-rotate(290deg)'")
            + soft("cg", scr[0][0] + 8, scr[0][1] + 6, 3.4, o=.47) + soft("pg", scr[1][0] + 8, scr[1][1] + 6, 3.2, o=.44)
            # ... and the television's programme, and its light
            # (its light on the back wall is painted into the ground floor: a soft image here cost drawing time)
            + opt("tv", once("Tv", *R.TV_SCREEN))
            # two koi in front of the first storey, the second lower down, thirteen seconds on and a little quicker,
            # so that they pass each other, and never twice at the same place. The second is of another colour: pink
            # with green fins (the class that turns the second vending machine pink)
            + put("kf", 0, 0, self.swim("i", ((koi_ends, 30, up[1] + 34), ("45%,55%", 112, up[1] + 18)), SWIM))
            + put("kf", 0, 24, " class='h'" + self.swim("i", ((koi_ends, 30, up[1] + 34), ("45%,55%", 112, up[1] + 18)), 26, 13))
            # the keg, the snail on it and the light of its mushrooms
            + once("Kg", *KEG) + soft("jg", SNAIL[0] + 8, SNAIL[1] + 3, 1.8, extra=" id='mu'") + once("Sn", *SNAIL) + "</g>"
            # the second storey's air conditioner drips
            + f"<rect id='dr' x='{HOSE[0]}' y='{HOSE[1]}' width='1' height='3' fill='#bff'/>"
            # the bar's ring and its light, which buzzes; and a third koi beside it, on a shorter way
            # the vertical fade that darkens the storeys above the fourth, more with every storey up
            + opt("upper", ("" if "novf" in EXP else soft("vf", LW / 2, (up[4] - 1000) / 2, LW / sc["vf"][2], (up[4] + 1000) / sc["vf"][3], extra=" class='v2'")))
            + soft("pg", rx, ry, 17, o=.8, extra=" class='x' style='--f:3.1s'") + once("Nj", *RING)
            + "<g class='v1'>" + put("kf", 0, -234, self.swim("I", ((koi_ends, 86, up[1] + 34), ("45%,55%", 136, up[1] + 18)), 22, 7))
            # ... and its projector, on the pier under the fifth storey's ledge
            + projector(84, up[4] + 4, 1, (112, up[4] + 32), "Ko", 7) + "</g>"
            # holograms, version 2. Two jellyfish drift up and down over the bar, the lower one pink, the higher
            # violet, and their projector at the foot of the down pipe
            + opt("jelly", "<g class='v2'>" + projector(8, up[4] + 2, 1, (33, up[5] + 38), "Jf")
                  + put("jl", 0, 0, " style='animation:J 17s ease-in-out infinite alternate'") + "</g>"
                  + put("jl", 0, 0, " class='v3' style='filter:hue-rotate(300deg);--q:-6s;animation:K 21s -6s ease-in-out infinite alternate'"))
            # (round 8: the school of neon tetras that swam round the light box went, with its projector, at the
            # user's word)
            # the koi pair's projector, on the pier of the first storey
            + projector(104, up[1] + 6, -1, (66, up[1] + 28), "Ko")
            # signs upstairs: HOTEL in jade at the fifth storey, DENTAL in cyan at the eighth (round 8: they were
            # 旅店 and 牙科)
            + opt("signs", ("" if "nohalo" in EXP else soft("jg", 129, up[5] + 29, 2.2, 5.2, .5, " class='v2'")) + once("Lv", 122, up[5] + 2)
                  + "<g class='v3'>" + soft("cg", 129, U(8) + 34, 2.2, 6, .42) + once("Yk", 122, U(8) + 2) + "</g>")
            # the light box: its light on the wall, wide and near (it stutters with the box), the box, and the face
            # that goes dark
            + "<g class='Q'>" + soft("cg", sx + 11, sy + 52, 24, 28, .35) + soft("cg", sx + 11, sy + 48, 11, o=.9) + "</g>"
            + once("Sg", sx, sy)
            # (stage B) when the box stutters, sparks fall from the junction where its cable leaves the bracket
            + opt("sparks", once("Sk", sx + 12, sy - 2))
            + f"<rect class='q' x='{sx + cell[0]}' y='{sy + cell[1]}' width='18' height='26' fill='#04181c'/>"
            # cables: from the edge to the light box's bracket, and from it up across the lane into the dark
            + f"<path d='M0 {sy - 44}Q64 {sy + 16} {sx + 6} {sy + 1}M{sx + 17} {sy + 1}Q{LW + 50} {sy + 40} {LW + 170} {sy - 150}'/>"
            # the arcade's sign and its light
            + soft("vg", ax + 12, ay + 25, 10, 13, .75) + once("Nd", ax, ay))

        # ---- right, the tiled building
        def at(x, y):
            return x - RW, y

        tv = at(17, up[3] + 31)                                # the casements of the window with a screen behind it
        nx, ny = NIGHT
        bx, by = BOARD
        kx, ky = CROSS
        dx, dy = art.SHOP[0] + 15 - RW, TOP + art.SHOP[1] + 22    # the middle of the pharmacy's window
        right = (
            # behind the glass: a screen's light in one room, a violet light in another
            "<g class='R'>" + lit(*tv, "#4dd", " class='x' style='--f:.9s' opacity='.5'", 26, 80)
            + lit(*at(69, up[4] + 19), "#97e")
            # upstairs: a room lit pink behind a blind half down, a screen flickering behind a blind, two more
            + opt("upper", lit(*at(69, up[5] + 19), "#a36") + lit(*at(17, U(6) + 19), "#97e", " class='x v3' style='--f:2.1s' opacity='.6'")
                  + lit(*at(69, U(8) + 19), "#3aa") + lit(*at(17, U(12) + 19), "#2a7"))
            + tower(RSEQ, -RW)
            # (round 8) the robot at the window of the fourth storey, which opens it and leans out; its cage hangs in
            # front of the window over it now
            + opt("winbot", once("Wn", *R.WIN_AT))
            + cage(*at(68, up[4] + 18)) + cage(*at(16, up[5] + 18)) + opt("upper", cage(*at(68, U(9) + 18)))
            + (put("Ac", *at(112, up[5] + 34)) if "upper" in WITHOUT else put("af", *at(112, up[5] + 50), " class='v2'"))
            # the foot of the building, which the puddles give back: the first storey, the ground floor, the shade
            # over the edge toward the lane; the light of the pharmacy's window on the wall round it (faint: the
            # bars must stay dark); the two vending machines and theirs
            + "<g id='ro'>" + put("Ta", -RW, up[1]) + once("Gr", -RW, TOP) + edge(EDGE - RW, -1)
            + soft("jg", dx, dy, 6, 6.5, .3)
            # (round 8: the cyan one mirrored, so that its coin slot and buttons are beside the robot who buys a can
            # at it; the buttons of both light one after another, the pink one's half a round behind, one sprite for
            # the two)
            + f"<use href='#Vm' transform='translate({VEND[0] + 26} {M - 48})scale(-1 1)'/>" + put("Vm", VEND[1], M - 48, " class='h'")
            + opt("vendrun", once("Vr", VEND[0], M - 48 + R.RUN_AT[1]))
            + opt("buyer", once("By", *R.BUY_AT))
            + soft("cg", VEND[0] + 11, M - 28, 5.6, 6.6, .48, " class='x' style='--f:5.3s'") + soft("pg", VEND[1] + 11, M - 28, 5.6, 6.6, .48)
            # the pharmacy's cross, flat on the wall, and its light; then (not mirrored) the moth, which circles
            # its upper right corner, and the gecko
            + soft("jg", kx + 15, ky + 15, 7, o=.7) + once("Cr", kx, ky) + "</g>"
            + opt("upper", ("" if "novf" in EXP else soft("vf", -RW / 2, (up[4] - 1000) / 2, RW / sc["vf"][2], (up[4] + 1000) / sc["vf"][3], extra=" class='v2'")))
            + "<g id='mo'>" + once("Mt", kx + 28, ky - 10) + "</g>"
            + "<g id='gk'>" + once("Gk", -11, -4) + "</g>"
            # (stage B) a vent pipe beside the pharmacy's window, which lets out a puff of steam every 12 s
            + opt("vent", once("Vt", -22, TOP - 14))
            # two air conditioners side by side where the first storey meets the shop front, running
            + "".join(put("af", x, y) for x, y in COOL)
            # the night market's sign and its light; the patch that puts its lower character out; the arrow heads
            # under it
            + soft("pg", nx + 12, ny + 25, 20, 21, .8) + once("Ny", nx, ny)
            + f"<rect class='q' style='--q:-8s' x='{nx + 2}' y='{ny + art.NIGHT[1] - 1}' width='21' height='22' fill='#160a1c'/>"
            + once("Ch", nx + 8, ny + 52)
            # the billboard: its light, the screen (it flickers a little, as screens do), and its scan lines, which
            # crawl (a line as wide as the screen, of which every other pixel of its length shows)
            + soft("pg", bx + 44, by + 25, 15.5, 10.5, .6)
            # (it no longer flickers as a whole: an opacity animated on the group cost the graphics card about 11 ms a
            # second once its pictures changed under it; the pictures in turn and the crawling lines keep it alive)
            # (round 8, after the user asked for it back: it flickers as a whole again, as up to round 6.
            # NEON_EXP=nobbflick leaves that out; bbover tries a dark sheet over it that comes and goes instead)
            + (once("Bb", bx, by) if EXP & {"nobbflick", "bbover"} else "<g class='x' style='--f:4.3s'>" + once("Bb", bx, by) + "</g>")
            + (f"<rect x='{bx}' y='{by}' width='88' height='50' fill='#1c0f26' opacity='0' style='animation:X 4.3s infinite'/>" if "bbover" in EXP else "")
            + f"<path d='M{bx + 44} {by + 2}v46' style='stroke:#0005;stroke-width:84;stroke-dasharray:1 1;animation:c 30s linear infinite'/>"
            # holograms, version 2: a betta below the night market's arrow heads, a manta ray high up; their projectors
            + opt("betta", projector(-3, up[3] + 78, -1, (-30, up[3] + 62), "Bt")
                  + "<g" + self.swim("B", betta_way, 34, bob=0) + ">" + ('' if "noglow" in EXP else soft("vg", 0, 0, 3.4, 2.6, .4)) + once("Bt", -18, -13) + "</g>")
            + opt("ray", "<g class='v2'>" + projector(-160, up[5] + 56, 1, (-112, up[5] + 22), "Ry")
                  + "<g" + self.swim("Y", ray_way, 48, bob=0) + ">" + ('' if "noglow" in EXP else soft("jg", 2, 0, 5.5, 3.6, .3)) + once("Ry", -36, -22) + "</g></g>")
            # signs upstairs: ネット (an internet cafe) in violet at the fifth storey, over a running air conditioner;
            # ゆ (a bathhouse) at the seventh, whose tubes light one after another; REPAIR at the eleventh, whose I
            # stutters (round 8: they were 網咖, 當 and 修理)
            + opt("signs", ("" if "nohalo" in EXP else soft("vg", -28, up[5] + 25, 2.4, 4.6, .5, " class='v2'")) + once("Wk", -38, up[5] + 2)
                  + "<g class='v3'>" + soft("pg", -26, U(7) + 31, 3, o=.42) + once("Pw", -40, U(7) + 16)
                  + soft("cg", -28.5, U(11) + 17, 4.6, 1.8, .42) + once("Xl", -52, U(11) + 10)
                  + f"<rect class='q' style='--q:-5s' x='{-52 + R.REPAIR_PATCH[0]}' y='{U(11) + 10 + R.REPAIR_PATCH[1]}' width='{R.REPAIR_PATCH[2]}' height='{R.REPAIR_PATCH[3]}' fill='#160a1c'/></g>")
            + "</g>")

        # ---- underfoot. First the road's tile between the two sides, as often as the widest column needs it. (It is
        # drawn before the mirror: where it runs on under the right side's piece, a puddle there shows the building
        # mirrored over it, which is opaque wherever the right side has a puddle)
        midroad = "".join(put("Rm", art.RS + art.RT * k, ROAD) for k in range(5))
        # ... then what the puddles show: the foot of each building upside down
        mirror = f"<use href='#lo'{flip}/><use href='#ro' class='R'{flip}/>"
        # ... then the ground over it, opaque, with the puddles as holes: a piece from each side edge and a piece
        # between them. (A piece's outline is left open along its inner edge, so that edge gets no rim: no vertical
        # line where two pieces meet or overlap. The rim along the buildings is under the pavement.)
        # (stage B: the road is three opaque sprites with the puddles as holes in them: the tile between (above), the
        # left piece, then the right one over whatever it overlaps. The double yellow line, the gutter's water and its
        # grate are in them)
        road = (once("Rl", 0, ROAD) + f"<use href='#Rr' class='R' x='-{art.RS}' y='{ROAD}'/>")
        if "flatmid" in EXP:                               # (trial: the middle flat, as in stage A, and the yellow line drawn)
            midroad = (f"<rect x='299' y='{ROAD}' height='150' fill='#1b1628' style='width:calc(var(--w) - 598px)'/>"
                       f"<path d='M299 {ROAD + 2}.5H1290M299 {ROAD + 5}.5H1290' style='stroke:#5e5024;stroke-width:1'/>")
        if "flatroad" in EXP:                              # (for measuring only: stage A's road, flat, with the same puddles)
            midroad = ""
            road = (f"<path class='g' d='M300 730H-9V{M + 1}H300" + "".join(pond(x, ROAD + y, b) for (x, y), b in art.PONDS_L) + "'/>"
                    + f"<path class='g R' d='M-300 730H9V{M + 1}H-300" + "".join(pond(x, ROAD + y, b) for (x, y), b in art.PONDS_R) + "'/>"
                    + f"<rect x='299' y='{M}' height='174' fill='#1b1628' style='width:calc(var(--w) - 598px)'/>")
        land = (
            road
            # (round 8) the pavement's back edge across the lane's mouth, a dropped kerb: a pale lip, the lane's wet
            # floor a step down behind it (on the rows over the pavement's: the buildings' feet hide them everywhere else)
            + opt("sides", f"<path d='M0 {M - 2}.5H1290' style='stroke:#383149;stroke-width:1'/><path d='M0 {M - 3}.5H1290' style='stroke:#0b0814;stroke-width:1'/>")
            # the pavement (paler), the joints between its slabs, the kerb stone's edge and its face; on the road the
            # double yellow line
            + f"<rect y='{M}' width='1290' height='{WALK}' fill='#262233'/>"
            + f"<path d='M-9 {M + WALK // 2}H1290' style='stroke-width:{WALK};stroke-dasharray:1 43'/>"
            + f"<path d='M0 {M + WALK}.5H1290' style='stroke:#4a4462;stroke-width:1'/>"
            + f"<path d='M0 {M + WALK + 3}H1290' style='stroke-width:4'/>")

        # ---- what lies and falls on the ground: the pools of light in front of the two shop fronts, rings where
        # rain strikes the puddles, the manhole and its steam, the drips
        lx, ly = -50, ROAD + 68                                # the manhole's middle (from the right edge)
        (c1, cy1), (c2, _) = COOL
        wet = M + 7                                            # where a drop from an air conditioner meets its puddle

        def drip(i, x):
            """The i-th air conditioner's drip, from its drain at x: what the path of drips says about its pace, and
            the ring it makes. The ring's three frames take one round of the drip, and the first begins as the drop
            lands: it strikes, a small ring, a wide faint one, and the next drop strikes."""
            t, q = DRIPS[i]
            at = round((q - lands(wet - cy1 - 24.5) * t) % t, 1)     # how far into the ring's round the scene begins
            return (f" style='--q:-{n(q)}s;--t:{n(t)}s'",
                    put("Rp", x - 6, wet - 2, f" style='--p:{n(t)}s" + (f";--q:-{n(at)}s'" if at % t else "'")))
        (pace1, ring1), (pace2, ring2) = drip(0, c1 + 31), drip(1, c2 + 31)
        ground = (
            soft("cg", 60, M + 16, 14, 3.8, .4)
            # (a flattened box lay on the pavement in front of the arcade at first: at 1:1 it read
            # as a brown plank. art.flat_box() is kept)
            # rain striking the road everywhere but on the puddles (their rings are below): one wide sprite whose frames
            # each hold many drops striking, on the left and mirrored on the right
            + opt("splash", put("Sx", 0, ROAD) + f"<use href='#Sx' class='R' transform='translate(0 {ROAD})scale(-1 1)'/>")
            # the gutter's water running along the kerb to the grate
            + opt("gutter", f"<path class='o' d='M{art.GUTTER[1]} {ROAD + 1}.5H{art.GRATE[1]}'/>"
                  f"<path class='o R' d='M-{art.GUTTER[1]} {ROAD + 1}.5H-{art.GRATE[1]}'/>")
            + ring(40, ROAD + 16, 0) + ring(118, ROAD + 21, .45) + ring(84, ROAD + 108, .2)
            + f"<path class='d' d='M24 {TOP + 12}V{M + 7}M{rx} {RING[1] + 35}V{up[2]}'/>"
            + f"<path class='d' style='--q:-1.1s;--t:3.4s' d='M99 {TOP + 12}V{M + 7}M{ax + 12} {ay + 50}V{TOP - 1}'/>"
            + opt("frog", self.frog())
            + "<g class='R'>"
            # the two small puddles on the pavement where the air conditioners drip (the pools of light lie over them)
            + "<path class='g' d='" + "".join(pond(0, M + 3, b) for b in PONDS_AC) + "'/>"
            + soft("jg", dx, M + 14, 8.5, 3.2, .55) + soft("cg", VEND[0] + 11, M + 12, 6.5, 2.8, .4) + soft("pg", VEND[1] + 11, M + 12, 6.5, 2.8, .4)
            # a crushed can by the vending machines
            + opt("street", once("Cn", VEND[0] - 10, M + 10))
            + ring(-60, ROAD + 15, .3) + ring(-122, ROAD + 22, 0) + ring(-74, ROAD + 107, .5)
            + once("Mh", lx - 14, ly - 4)
            + f"<g transform='translate({lx} {ly})scale(1.7)'>"
            + "".join(put("sm", ox, -4, " class='u'" + (f" style='--q:-{q}s'" if q else ""))
                      for ox, q in ((-3, 0), (3, 3.2))) + "</g>"
            # drips: under the arrow heads, and from the first air conditioner's drain; from the billboard on to
            # that air conditioner, and from the second one's drain, down in front of the lit window. Each of the
            # two from a drain falls into its puddle and makes a ring there
            + f"<path class='d'{pace1} d='M{nx + 12} {ny + 70}V{by}M{c1 + 31} {cy1 + 23}V{wet}'/>" + ring1
            + f"<path class='d'{pace2} d='M{bx + 10} {by + 50}V{cy1}M{c2 + 31} {cy1 + 23}V{wet}'/>" + ring2
            + "</g>")

        # ---- rain: a tile of lines 256 wide, doubled and doubled again, each copy begun at another height so that
        # no two fall in step; slanted; and the whole once more, larger and so faster: the near layer. (The lines
        # begin above the top of the tallest window, 560 above the frame, by more than the one repeat they fall.)
        lines = "".join(f"M{x}-{y}V1300" for x, y in ((9, 912), (44, 1123), (71, 1005), (103, 1172), (138, 960), (170, 1062), (199, 892), (236, 1142)))
        rain = (f"<g id='rg' transform='skewX(-7)'><g id='rf'><g id='r1'><path id='rn' d='{lines}'/><use href='#rn' x='256' y='-99'/></g>"
                "<use href='#r1' x='512' y='-47'/><use href='#r1' x='1024' y='-180'/></g></g>"
                "<use href='#rg' transform='translate(-40 -400)scale(1.7)'/>")

        parts["street"] = "<g class='F'>" + lane + sides + midroad + mirror + land + left + right + ground + rain + "</g>"

        # ---- overhead: the slab that closes the top, and a strip of pink light along its edge (the rectangle's
        # stroke, one pixel wide: its other three sides are outside the picture)
        parts["top"] = "<rect x='-9' y='-9' width='2018' height='35.5' fill='#0a0714' stroke='#926'/>"

        if "bbover" in EXP:
            self.kf["X"] = "@keyframes X{17%{opacity:.25}36%{opacity:.05}55%{opacity:.3}78%{opacity:.1}}"
        parts["defs"] = self.defs()
        self.style = STYLE + "".join(v for v in self.kf.values() if v)
        return shorten("<svg xmlns='http://www.w3.org/2000/svg'><style>" + self.style + "</style>" + parts["defs"] + "<g class='S'>"
                       + "".join(parts[k] for k in ("street", "top")) + "</g></svg>")


def shorten(svg):
    """Every id becomes one letter. (The names in this file stay readable; the two sheets have one letter already.)
    An id is written as id='..', referred to as href='#..', and addressed in the style as #..{ or #..,"""
    ids = re.findall(r" id='([^']+)'", svg)
    assert len(ids) == len(set(ids)), "an id is defined twice"
    free = [c for c in string.ascii_letters if c not in ids] + [a + b for a in string.ascii_letters for b in string.ascii_letters
                                                               if a + b not in ids]
    for name in sorted(ids, key=len, reverse=True):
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


# the ground's height in CSS px: where an art pixel is 2 CSS px, and where it is 1.6 (125 % display scaling)
GROUND_PX = (2 * (H - MIRROR), round(1.6 * (H - MIRROR)))


def build_css(svg):
    edge = "#ff5caa26"
    wrap = "[data-slot=sidebar-wrapper]"
    col = "[data-chat-column]"
    rules = [
        # the dark of the place, violet, with a breath of magenta at the height of the lights; it fills the window,
        # so the sidebar's frosted glass has the same picture behind it
        wrap + "{background:linear-gradient(#0d0919,#1a1033 30%,#2a1242 56%,#1d1236 76%,#0c0817)!important}",
        # the scene fills the chat column. --ky makes the picture taller than the column, which is how the scene
        # learns the display scaling: at 125 % it then draws an art pixel as 1.6 CSS px, two device pixels
        # ... and over it, in the middle at the height of the lights, a breath of violet mist: the air of the lane
        # holds the signs' light. (A gradient here and not in the scene: painted into the far lane's picture, its
        # few shades showed as a box.)
        col + '{background:radial-gradient(40% 30% at 50% calc(100% - 500px),#6c36cc55,#0000),url("' + encode(svg)
        + '") 0 0/100% calc(100% + var(--ky,0px)) no-repeat!important}',
        "@media (1.2dppx<=resolution<=1.3dppx){" + col + f"{{--ky:{FLAG}px;--kg:{GROUND_PX[1]}px}}}}",
        # let both show through the layers that sit above them
        wrap + " :has([data-chat-column]),[data-chat-canvas],"
        "[data-chat-column] :has(.messages-timeline-scroll),.messages-timeline-scroll,[data-chat-composer-overlay]{background:#0000!important}",
        # reading column: a scrim keeps text legible over the lights. It is as wide as the text column (46rem) with a
        # short fade outside it, so the sides stay clear whatever the window's width. It has the lane's own dark, so
        # it does not show there; on the ground, which is paler and flat, its two edges would (two soft vertical
        # lines), so it stops where the ground begins: --kg above the bottom, the ground's height in CSS px
        "[data-chat-column] [data-workspace-area=conversation]{background:linear-gradient(90deg,#0000 calc(50% - 410px),"
        f"#0f0a1899 calc(50% - 340px) calc(50% + 340px),#0000 calc(50% + 410px)) 0 0/100% calc(100% - var(--kg,{GROUND_PX[0]}px)) no-repeat!important}}",
        "[data-chat-header]{background:linear-gradient(#0a0714b3,#0000)!important}",
        ".chat-markdown{text-shadow:0 1px 3px #07050fd9}",
        # frosted glass
        f'[data-slot=sidebar-inner]{{background:#140d2485!important;backdrop-filter:blur(14px) saturate(1.2);border-right:1px solid {edge}}}',
        "[data-chat-composer-overlay]{--glass-opacity:38%!important;--glass-blur:16px!important}",
        # the message box answers when it takes the focus: its outline turns to cyan neon with a soft glow round it
        "[data-slot=composer-host]{transition:box-shadow .5s}"
        "[data-slot=composer-host]:focus-within{--chat-composer-outline:#2fe6e099;box-shadow:0 0 22px #2fe6e033!important}",
        f"[data-user-message-bubble]{{background:#2a174470!important;backdrop-filter:blur(12px) saturate(1.3);border:1px solid {edge}!important}}",
        f".chat-markdown-codeblock{{background:#0c0816c2!important;border-color:{edge}!important;text-shadow:none}}",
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
*{box-sizing:border-box}html,body{margin:0;height:100%;background:#0f0b1c;color:#f0ecf6;font:15px/1.6 'Segoe UI','Microsoft JhengHei',sans-serif}
.bg{background:#0f0b1c}[data-slot="sidebar-wrapper"]{display:flex;height:100dvh;width:100%}
[data-slot="sidebar"]{width:256px;flex:none}[data-slot="sidebar-container"]{position:fixed;inset:0 auto 0 0;width:256px}
[data-slot="sidebar-inner"]{height:100%;padding:56px 14px;background:#140d24}
[data-thread-item]{padding:7px 10px;border-radius:8px;color:#bdb4cf}[data-thread-item].on{background:rgba(255,92,170,.16);color:#fff}
main{flex:1;display:flex;min-width:0;height:100vh}.shell{flex:1;display:flex;overflow:hidden}
[data-chat-column]{flex:1;display:flex;flex-direction:column;min-width:0}
[data-chat-header]{height:48px;display:flex;align-items:center;padding:0 20px;color:#d8d0e6}
[data-workspace-area]{flex:1;display:flex;flex-direction:column;min-height:0;position:relative}
[data-chat-canvas]{flex:1;display:flex;flex-direction:column;min-height:0}
.messages-timeline-scroll{flex:1;overflow:hidden;padding:18px 48px 170px}.col{max-width:736px;margin:0 auto}
[data-user-message-bubble]{margin:14px 0 22px auto;width:fit-content;max-width:80%;padding:10px 14px;border-radius:16px;background:#2a1744}
.chat-markdown-codeblock{margin:12px 0;padding:12px 14px;border:1px solid #3a2458;border-radius:10px;background:#0c0816;font:13px/1.5 Consolas,monospace;color:#f3c9e4}
[data-chat-composer-overlay]{position:absolute;inset:auto 0 20px 0;padding:0 48px}
[data-slot="composer-host"]{position:relative;isolation:isolate;max-width:736px;min-height:116px;margin:0 auto;border-radius:18px;padding:16px 18px 44px;color:#a79fbb}
[data-slot="composer-host"]:before{content:"";position:absolute;inset:0;border-radius:inherit;z-index:-1;
background:color-mix(in oklab,#1a1230 var(--glass-opacity,80%),transparent);backdrop-filter:blur(var(--glass-blur,16px)) saturate(var(--glass-saturation,1.08))}
</style><style>__CSS__</style></head><body>
<div data-slot="sidebar-wrapper" style="--sidebar-width:256px"><div data-slot="sidebar"><div data-slot="sidebar-container"><div data-slot="sidebar-inner" class="bg">
<div data-thread-item class="on">Neon Alley</div><div data-thread-item>Night market</div><div data-thread-item>Hologram notes</div>
<div data-thread-item>After the rain</div><div data-thread-item>Theme library</div></div></div></div>
<main data-slot="sidebar-inset" class="bg"><div class="shell bg"><div data-chat-column class="bg">
<header data-chat-header class="bg">Demo workspace / Neon Alley</header>
<div style="flex:1;display:flex;min-height:0"><div data-workspace-area="conversation" class="bg"><div data-chat-canvas>
<div class="messages-timeline-scroll bg"><div class="col">
<div data-user-message-bubble>A sunless neon city where robots live: rain-soaked streets, glowing signs, and holographic koi above the pavement.</div>
<div class="chat-markdown"><p>Little signs of life in a city that never sees the sun.</p>
<ul><li><b>Above the lane:</b> pink and cyan signs, floating koi and softly flickering windows.</li><li><b>The locals:</b> two robots chatting by the arcade television, one buying a drink, one leaning out of a window.</li><li><b>After the rain:</b> vending-machine lights, falling droplets and spreading ripples.</li></ul>
<div class="chat-markdown-codeblock">t3 theme set neon-alley</div></div>
</div></div>
<div data-chat-composer-overlay><div data-slot="composer-host">Ask anything. @ files, $ skills, / commands</div></div>
</div></div></div></div></div></main></div></body></html>"""


def main():
    sc = Scene()
    svg = sc.build()
    css = build_css(svg)
    problems = check(css)
    theme = {
        "version": 1,
        "name": "霓虹暗巷 Neon Alley",
        "appearance": "dark",
        "canvas": "#0f0b1c",
        "accent": "#ff5caa",
        "css": css,
    }
    if os.environ.get("NEON_OUT"):                            # a build for measuring only: nothing else is written
        (OUT / os.environ["NEON_OUT"]).write_text(json.dumps(theme, ensure_ascii=False), encoding="utf-8")
        print(os.environ["NEON_OUT"], "without", sorted(WITHOUT), len(css), "problems:", problems or "none")
        return
    (OUT / "scene.svg").write_text(svg, encoding="utf-8")
    (OUT / "theme.json").write_text(json.dumps(theme, ensure_ascii=False), encoding="utf-8")
    (OUT / "mock.html").write_text(MOCK.replace("__CSS__", css), encoding="utf-8")
    art.to_img(sc.cs).save(OUT / "sheet.png")
    rasters = len(base64.b64encode(sc.crisp)) + len(base64.b64encode(sc.blurred)) + len(sc.far_uri) - 23
    print(f"sheet {len(sc.crisp)} B, soft {len(sc.blurred)} B, far lane {len(sc.far)} B ({rasters} chars), svg markup {len(svg) - rasters} (style {len(sc.style)}), "
          f"ui css {len(css) - len(encode(svg))}, css {len(css)} / {LIMIT}")
    animated = len(re.findall(r'animation:|class=.(?:x|q|Q|d|u|h)\b', svg))      # (outside the f-string: Python before 3.12)
    print(f"  keyframes {len(re.findall(r'@keyframes ', svg))}, ids {len(re.findall(r' id=', svg))}, animated elements (not counting copies) "
          f"{animated}")
    print("  " + ", ".join(f"{k} {len(v) - (rasters if k == 'defs' else 0)}" for k, v in sc.parts.items())
          + f", encoding adds {len(encode(svg)) - len(svg) - 19}")
    print("problems:", problems or "none")


if __name__ == "__main__":
    main()
