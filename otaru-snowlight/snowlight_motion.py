"""Procedural wind and snow lantern for the Otaru night composer.
Compile once to a small, self-contained SVG. No scripts or frame timers in T3.
"""
import math
from pathlib import Path
from random import Random
from typing import NamedTuple

# Six lifts per minute, including two broader sweeps. A shorter interval
# changes how often the wind passes without speeding up individual grains.
PERIOD = 60
RIM = 60
LAMP_ANCHOR = 96
LANTERN = -32  # CSS px from the right-hand bank anchor


class Gust(NamedTuple):
    start: float       # seconds
    anchor: int        # responsive percent of the composer
    offset: int        # start of the patch, CSS px from anchor
    width: int         # distance the lifting edge travels, always rightward
    force: float
    grains: int
    height: float      # approximate depth of the bank under the patch


# Small eddies pass one snow bank. Broader fronts use percentage anchors so
# that they travel continuously across the ledge at every composer width.
GUSTS = (
    Gust(2.6,   8,   9, 154, .96, 44, 4),
    Gust(12.8, LAMP_ANCHOR,-172, 158, .92, 43, 4),
    Gust(32.6,  8,   2, 138, .79, 37, 4),
    Gust(51.9, 45, -52, 151, .88, 41, 2),
)


class Front(NamedTuple):
    start: float
    x0: int
    x1: int
    duration: float
    force: float
    grains: int


FRONTS = (
    Front(20.7, 4, 94, 4.06, 1.02, 122),
    Front(41.1, 29, 93, 2.84, .84, 68),
)


def num(n, precision=2):
    s = f'{n:.{precision}f}'.rstrip('0').rstrip('.')
    if s in ('', '-0'):
        return '0'
    return s.replace('0.', '.', 1) if s.startswith(('0.', '-0.')) else s


def pct(seconds):
    return num(100*seconds/PERIOD, 3)+'%'


def flight(size, phase):
    """Sample the particle velocity in a decaying gust with drag and gravity.

    Units are CSS pixels and seconds. This is a small visual simulation:
    the denser grains have more inertia and a higher settling speed.
    Stop at the first return to the snow surface, never rewind in view.
    """
    dt = 1/120
    tau = .073 + .154*size
    drag = 1 - math.exp(-dt/tau)
    settle = 21 + 31*size
    peak = 77 - 9*size + 8*math.sin(phase)
    spread = .58 + .09*math.cos(phase*.61)
    stream = 77 + 22*math.sin(phase*1.7)
    x = y = vx = vy = 0.
    points = [(0., 0.)]
    for i in range(1, 540):
        t = i*dt
        lift = peak*math.exp(-((t-.19)/spread)**2)
        eddy = math.sin(5*t+phase) + .47*math.sin(9.7*t+phase*1.43)
        air_x = stream*(.4+.6*math.exp(-1.11*t*t)) + 5*eddy
        air_y = lift + 5.6*eddy*min(1,t*3)
        vx += (air_x - vx)*drag
        vy += (air_y - settle - vy)*drag
        x += vx*dt
        y += vy*dt
        if y <= 0:
            points.append((x,0.))
            break
        points.append((x,-y))
    assert len(points)>10 and points[-1][1]==0
    return points


def trajectory(index, points):
    # Shorter intervals near take-off preserve acceleration. Use subpixel
    # positions and interpolate continuously, including the last descent.
    frames = []
    last = len(points)-1
    for j in range(14):
        u = j/13
        i = round(last*u**1.13)
        x,y = points[i]
        op = {0:'0',2:'.81',4:'1',9:'.87',12:'.39',13:'0'}.get(j)
        alpha = 'opacity:'+op+';' if op else ''
        stamp = pct(i/120)+(',to' if j==13 else '')
        frames.append(f'{stamp}{{{alpha}translate:{num(x,1)}px {num(y,1)}px}}')
    return f'@keyframes p{index}{{'+''.join(frames)+'}'+f'.p{index}{{animation-name:p{index}}}'


def lean_keys():
    # A pressure pulse at the wick uses the same travel time as its snow.
    frames = ['0%,100%{transform:none}']
    spill = frames.copy()
    hits = [(g.start + (LANTERN-g.offset)/front_speed(g), g.force)
            for g in GUSTS if g.anchor == LAMP_ANCHOR and g.offset <= LANTERN < g.offset+g.width]
    # Aim the broad fronts at the right-hand candle. The exact position
    # varies from 86% to 92% across common input widths.
    for f in FRONTS:
        t = (90-f.x0)/(f.x1-f.x0)
        if 0 < t < 1:
            hits.append((f.start + t*f.duration, f.force))
    for contact,force in sorted(hits):
        for dt,k in [(-.21,0),(.13,.79),(.48,1),(.81,.6),(1.17,.78),(1.78,.06),(2.29,0)]:
            skew = num(-19*k*force,1)  # flame tip is above the pivot
            height = num(1-.19*k)
            frames.append(f'{pct(contact+dt)}{{transform:skewX({skew}deg) scaleY({height})}}')
            # Light spills slightly farther onto the downwind side of the lip.
            shift = num(1.95*k*force,1)
            spill.append(f'{pct(contact+dt)}{{transform:translateX({shift}px)}}')
    return ('@keyframes lean{'+''.join(frames)+'}'
            '@keyframes spill{'+''.join(spill)+'}')


def fire_css():
    # Move only the luminous core. The aperture, shell and wick stay fixed.
    # Light leaking through the snow follows the flame with a smaller range.
    flame, light = [], []
    for i in range(43):
        a = math.tau*i/42
        v = .55*math.sin(a*3) + .29*math.sin(8*a+.41) + .16*math.sin(13*a-.71)
        skew = 7*math.sin(4*a+.28) + 3.3*math.sin(9*a) + 2.6*math.sin(16*a+.22)
        k = num(100*i/42,1)+'%'
        flame.append(f'{k}{{transform:skewX({num(skew,1)}deg) scale({num(1-.12*v)},{num(.96+.25*v)})}}')
        light.append(f'{k}{{opacity:{num(.59+.16*v)}}}')
    return ('.flame{animation:flame 8.83s linear infinite}'
            f'.light{{animation:cast 8.83s linear infinite,spill {PERIOD}s ease-in-out infinite}}'
            f'.lean{{animation:lean {PERIOD}s ease-in-out infinite}}'
            '@keyframes flame{'+''.join(flame)+'}'
            '@keyframes cast{'+''.join(light)+'}'+lean_keys())


def front_speed(g):
    return 123*g.force


def snowfall_breeze():
    """Monotone horizontal motion over one full tile, synchronized with the rim.

    The original Y periods and starting offsets remain independent. Traversing
    exactly a repeat width over two minutes lets the layer wrap invisibly.
    """
    pulses = [(g.start, g.width/front_speed(g), g.force) for g in GUSTS]
    pulses += [(f.start, f.duration, f.force) for f in FRONTS]
    samples = PERIOD*2
    distances = [0.]
    for i in range(samples):
        t = (i+.5)/2
        speed = .32
        for start, duration, force in pulses:
            # A low base velocity prevents a stop between gusts.
            z = (t-start-duration*.5-.53)/(.66+.38*duration)
            speed += 1.62*force*math.exp(-z*z)
        distances.append(distances[-1]+speed)
    values = [num((lap+d/distances[-1])/2,5)
              for lap in range(2) for d in distances[:-1]]
    return f"ot-wind {2*PERIOD}s linear("+','.join(values)+",1) infinite"


def powder():
    rng = Random(112016)
    # Clouds are made of grains with a local soft halo. No separate,
    # independently moving mist is drawn ahead of the particles.
    defs = (
        "<defs><radialGradient id='mist'><stop stop-color='#d9eeff' stop-opacity='.058'/>"
        "<stop offset='1' stop-color='#d8edff' stop-opacity='0'/></radialGradient>"
        "<g id='a' opacity='.76'><circle r='.68'/><circle cx='-3.7' cy='1.1' r='.4'/></g>"
        "<circle id='b' r='.8' opacity='.81'/>"
        "<g id='c' opacity='.86'><circle r='.92'/><circle cx='3.4' cy='2.2' r='.43'/></g>"
        "<circle id='d' r='1.03' opacity='.76'/>"
        "<g id='e'><ellipse rx='9' ry='4.6' fill='url(#mist)'/><circle r='.6'/>"
        "<circle cx='4.1' cy='-1.83' r='.43'/><circle cx='-5.4' cy='-.78' r='.54'/>"
        "<circle cx='2.3' cy='2.5' r='.35'/></g>"
        "<g id='f' opacity='.84'><circle r='.74'/><circle cx='-1.6' cy='-2.6' r='.49'/>"
        "<circle cx='-5.2' cy='1.74' r='.42'/></g></defs>")
    rules = [f'.dust use{{animation-duration:{PERIOD}s;animation-delay:var(--t);'
             'animation-iteration-count:infinite;animation-timing-function:linear;opacity:0}']
    paths = 24
    for i in range(paths):
        points = flight((i+.5)/paths, rng.random()*math.tau)
        rules.append(trajectory(i, points))
    parts = [defs,"<g class='dust' fill='#edf7ff'>"]
    def grain(x, arrival, y=''):
        i = rng.randrange(paths)
        obj = rng.choice(('aeffa', 'baebf', 'cebbc', 'dcddc')[i//6])
        delay = num(arrival-PERIOD)
        return f"<use href='#{obj}' class='p{i}' x='{x}'{y} style='--t:{delay}s'/>"

    for g in GUSTS:
        assert g.width > 0 and g.force > 0
        parts.append(f"<svg x='{g.anchor}%' width='1' height='1' overflow='visible'>"
                     f"<g transform='translate({g.offset} {num(RIM-g.height)}) scale({num(g.force)})'>")
        for j in range(g.grains):
            # The front advances along the bank. Grain adhesion and local
            # shelter give each patch a slightly different lift-off time.
            dx = g.width * (j + rng.random())/g.grains
            x = num(dx/g.force,1)
            arrival = g.start + dx/front_speed(g) + rng.uniform(0,.5)
            parts.append(grain(x, arrival))
        parts.append('</g></svg>')

    for f in FRONTS:
        assert 0 <= f.x0 < f.x1 <= 100 and f.force > 0
        parts.append(f"<g transform='translate(0 {RIM}) scale(1 {num(f.force)})'>")
        for j in range(f.grains):
            u = (j+rng.random())/f.grains
            x = f.x0 + u*(f.x1-f.x0)
            depth = 1.1 + 3.6*math.sin(2*math.pi*(x-50)/137)**2
            arrival = f.start + u*f.duration + rng.betavariate(1.2,2.4)*.72
            parts.append(grain(num(x,1)+'%', arrival, f" y='-{num(depth/f.force,1)}'"))
        parts.append('</g>')
    parts.append('</g>')
    return ''.join(rules), ''.join(parts)


def composer_weather():
    lamp = Path(__file__).with_name('lantern.svg').read_text(encoding='utf8')
    lamp = lamp.replace('@ANCHOR@', str(LAMP_ANCHOR)).replace('@OFFSET@', str(LANTERN))
    lamp = ''.join(line.strip() for line in lamp.splitlines())
    rules, dust = powder()
    # Percentage anchors on a viewport without a viewBox keep grains circular
    # and the flame the same size on wide and narrow composers.
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='100%' height='100%'>"
           "<style>"+fire_css()+rules+"</style>"+dust+lamp+"</svg>")
    uri = svg.replace('%','%25').replace('#','%23').replace('"','%22')
    # Keep the data URI valid when the demo embeds the CSS in an HTML style.
    uri = uri.replace('<style>','%3Cstyle%3E').replace('</style>','%3C/style%3E')
    return 'url("data:image/svg+xml,'+uri+'")'
