"""Build the four snow layers, sidebar, frost and winter sunlight."""
import math
import random
import re
from random import Random

def svg(w, h, body, *, stretch=False):
    preserve = "none" if stretch else "xMidYMid meet"
    doc = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' "
           f"viewBox='0 0 {w} {h}' preserveAspectRatio='{preserve}'>{body}</svg>")
    uri = doc.replace("%", "%25").replace("#", "%23").replace('"', "%22")
    return 'url("data:image/svg+xml,' + uri + '")'


def snowbank(small=False):
    # Two lifted banks, a lower center and a blue lip on the shaded side.
    w,h = (260,11) if small else (736,23)
    d = ("M0 10Q3 7 8 7Q12 4 22 6Q29 1 43 4T67 6Q79 4 87 7T142 8"
         "Q158 7 171 8T191 7Q202 3 209 5Q214 2 222 3Q231 0 244 5Q256 5 260 10"
         "Q244 8 225 9L191 9Q181 12 173 9H65Q63 12 53 9Q31 8 0 10Z") if small else (
         "M0 21C5 14 10 12 18 12Q31 5 49 9Q65 2 89 6Q107 0 125 5"
         "C142 4 144 10 164 9S192 8 205 12Q213 14 231 12Q257 11 275 15"
         "Q307 14 326 16T383 16Q412 16 432 14Q448 12 467 14"
         "C487 17 510 7 534 10Q555 13 571 9T604 7Q622 1 634 4"
         "C650 0 664 3 681 7Q698 4 711 10Q729 10 736 21"
         "Q727 18 709 18Q703 21 689 18H649Q630 19 617 18"
         "Q612 24 607 19Q598 18 587 20T568 18L528 18Q519 21 510 18"
         "Q488 18 462 18T392 18H266Q249 20 238 18H195"
         "C178 18 173 21 167 18H133Q108 21 95 18Q90 22 80 18Q52 17 42 19Q25 17 0 21Z")
    b = ("<defs><linearGradient id='a' x2='0' y2='1'><stop stop-color='#fffdf8'/>"
         "<stop offset='.53' stop-color='#ffffff'/><stop offset='.79' stop-color='#eef5ff'/>"
         "<stop offset='1' stop-color='#bfd3ec'/></linearGradient></defs>"
         f"<path fill='#7890ae' opacity='.38' transform='translate(0 1)' d='{d}'/>"
         f"<path fill='url(#a)' d='{d}'/>")
    if not small:
        b += ("<path d='M17 13Q41 5 73 11T130 11Q90 17 70 13T17 13"
              "M552 13Q570 9 592 12T638 9Q627 17 591 14T552 13' fill='#cddff7' opacity='.42'/>")
        rng = random.Random(51)
        for _ in range(48):
            x = rng.choice((rng.randrange(18,209),rng.randrange(514,712)))
            b += f"<circle cx='{x}' cy='{rng.randrange(2,17)}' r='{rng.choice([.6,.8,1.15])}' fill='#fff'/>"
    return svg(w,h,b,stretch=True)


def treeline():
    # A very faint hand-cut line of evergreens on the bottom of the sidebar.
    rng = random.Random(96)
    b = ["<defs><g id='fir'>"
         "<path d='M0 -100L-14 -63L-6 -67L-22 -38L-12 -41L-30 -9L-3 -14V0H3V-14L28 -8L13 -39L22 -36L6 -67L13 -63Z'/>"
         "<path d='M0 -98L-12 -66L0 -72L11 -67L0 -75ZM-19 -39L0 -51L16 -42L0 -45ZM-24 -12L0 -25L22 -14L0 -19Z' fill='#f4f8ff'/></g></defs>"
         "<path d='M0 76Q45 62 104 95T244 92T320 81V160H0Z' fill='#bfcee5'/>"]
    for j,ink in enumerate(['#acbfdb','#8da9cf','#7694bb']):
        for x in range(-4,326,10+j*6):
            y = 127 + j*13 + rng.randrange(-8,5)
            h = int(rng.uniform(18,56) + (abs(x-165)/165)**3*rng.uniform(15,63))
            b.append(f"<use href='#fir' fill='{ink}' transform='translate({x},{y}) scale({h/100:.2f})'/>")
    b.append("<path d='M0 131Q59 148 130 135T267 140T320 137V160H0Z' fill='#f5f9ff'/>")
    return svg(320,160,''.join(b),stretch=True)


def corner_ice(right):
    """Six-armed crystals and tapered frost growing in from the glass rim."""
    # Work in a small, fixed local coordinate system so resizing the input
    # doesn't stretch the six-fold geometry or move the ice into the text.
    branch = (
        "M0 0V-16M0 -3L-3 -5M0 -3L3 -5M0 -6L-5 -9M0 -6L5 -9"
        "M-3 -8L-3 -10M3 -8L3 -10M0 -10L-4 -13M0 -10L4 -13"
        "M0 -13L-1.8 -14.3M0 -13L1.8 -14.3"
    )
    defs = (f"<defs><path id='twig' d='{branch}'/><g id='ice'>" +
            "".join(f"<use href='#twig' transform='rotate({a})'/>" for a in range(0,360,60)) +
            "<path d='M0 -4L3.46 -2V2L0 4L-3.46 2V-2Z'/></g>"
            "<path id='needle' d='M0 0L30 -4L10 0ZM7 0L18 -7L11 -1ZM14 -2L26 -7L17 -2Z"
            "M3 0L8 -5L6 0ZM22 -3L29 -6L25 -3Z'/></defs>")
    if right:
        # Leave room for the permission label just to the left of the bevel.
        crystals = [(9,32,.66,21), (29,63,.52,16), (9,10,.36,9), (68,63,.34,-7)]
        needles = [(2,48,1.18,-85), (1,27,.77,-78), (8,61,1.18,1),
                   (28,64,1.19,0), (55,64,1.4,3), (91,65,1.2,1)]
    else:
        crystals = [(22,49,.99,-14), (48,58,.58,7), (5,25,.45,-5), (82,62,.4,13)]
        needles = [(3,48,1.16,-84), (4,34,1.06,-76), (12,61,1.6,-5),
                   (25,61,1.24,-10), (47,63,1.64,-1), (75,64,1.45,1), (98,64,.94,-2)]
    shadow = '#496e9b' if right else '#617e9d'
    art = []
    for x,y,s,a in crystals:
        art.append(f"<g transform='translate({x} {y}) rotate({a}) scale({s})'>"
                   f"<use href='#ice' stroke='{shadow}' stroke-width='1.4' opacity='.37' y='.7'/>"
                   "<use href='#ice' stroke='#fff' stroke-width='1.05'/></g>")
    for x,y,s,a in needles:
        art.append(f"<use href='#needle' transform='translate({x} {y}) rotate({a}) scale({s})' "
                   "fill='white' opacity='.74'/>")
    rng = random.Random(101 if right else 312)
    dots = []
    for _ in range(42):
        x = rng.randrange(4,128)
        y = 64 - int((1-rng.random()**.5)*(13 if right else 22))
        if x < 14:
            y = rng.randrange(6,55)
        dots.append(f"M{x} {y}h.2")
    art.append(f"<path d='{''.join(dots)}' stroke='white' stroke-width='1.3' opacity='.87'/>")
    flip = "translate(132 0) scale(-1 1)" if right else "translate(0 0)"
    return svg(132,64,defs+f"<g transform='{flip}' stroke-linecap='round' fill='none'>"
               + "".join(art) + "</g>")


def snow(svg, layer):
    """Smallest flakes are in the distance. Near flakes are out of focus."""
    rng = Random(7221 + layer)
    width, height, count, r0, r1 = (
        (557, 397, 42, .82, 1.61),
        (689, 467, 36, 1.42, 2.36),
        (763, 547, 24, 2.16, 3.45),
        (918, 635, 12, 3.4, 5.65)
    )[layer]
    softness = ['.71', '.63', '.45', '.23'][layer]
    result = [f"<defs><radialGradient id='f'><stop stop-color='white'/>"
              f"<stop offset='{softness}' stop-color='#fffcfa' stop-opacity='.94'/>"
              "<stop offset='1' stop-color='#fbfdff' stop-opacity='0'/></radialGradient></defs>"]
    for alpha in [.6, .82, 1]:
        result.append(f"<g opacity='{alpha}' fill='url(#f)'>")
        for _ in range(count // 3):
            x = rng.randrange(8, width - 8)
            y = rng.randrange(8, height - 8)
            radius = rng.uniform(r0, r1)
            result.append(f"<ellipse cx='{x}' cy='{y}' rx='{radius:.1f}' ry='{radius*rng.uniform(.87,1.23):.1f}'/>")
        result.append('</g>')
    return svg(width, height, ''.join(result))


def tinted(url,colors):
    for src,dst in colors.items():
        url=url.replace('%23'+src+"'",'%23'+dst+"'")
    return url


def rim(url):
    # A thin, warm sun-facing edge and a cooler shaded base.
    url=tinted(url,{'fffdf8':'fff8ea','ffffff':'fffffd','eef5ff':'deebfa',
                    'bfd3ec':'abc4de','7890ae':'557698','cddff7':'acc6e7'})
    gradient=("<linearGradient id='rim' x2='1' y2='0'><stop stop-color='%23ffdcab' stop-opacity='.70'/>"
              "<stop offset='.28' stop-color='%23fff0cf' stop-opacity='.12'/>"
              "<stop offset='.75' stop-color='%23e6ecf9' stop-opacity='.06'/>"
              "<stop offset='1' stop-color='%238aaed8' stop-opacity='.24'/></linearGradient>")
    path=re.search(r"<path fill='url\(%23a\)' d='([^']+)'/>",url)[1]
    return url.replace('</defs>',gradient+'</defs>').replace('</svg>',
        f"<path d='{path}' fill='url(%23rim)' opacity='.68'/></svg>")


def snow_light():
    # Sun on glass, snow and icicles. No artificial lamp light in the morning.
    body=["<defs><radialGradient id='glow'>"
          "<stop stop-color='#fff9e7' stop-opacity='.84'/>"
          "<stop offset='.37' stop-color='#fff2d1' stop-opacity='.42'/>"
          "<stop offset='1' stop-color='#ffe9ca' stop-opacity='0'/></radialGradient></defs>"]
    def pulse(n, period, mean, amount):
        a=[]
        for k in range(65):
            t=k*math.tau/64
            value=.53*math.sin(t+.8*n)+.32*math.sin(3*t+2.3*n)+.15*math.sin(7*t+.43*n)
            a.append(f'{mean+amount*value:.3f}')
        return "<animate attributeName='opacity' values='"+";".join(a)+f"' dur='{period}s' repeatCount='indefinite'/>"
    def light(x,y,r,s,opacity):
        return f"<ellipse cx='{x}' cy='{y}' rx='{r}' ry='{s}' fill='url(#glow)' opacity='{opacity}'/>"
    # A cloud thinning in front of the sun reads almost imperceptibly.
    # Group sun-facing edges together instead of flashing individual bulbs.
    groups = [
        [(289,55,124,20,.74),(175,90,88,20,.56),(315,145,40,12,.45),
         (109,470,6,9,.47),(135,470,6,9,.46),(169,509,5,6,.31)],
        [(870,341,104,29,.7),(1139,365,107,18,.63),(1422,269,139,30,.79),
         (993,393,57,11,.76),(1344,326,6,21,.9),(1302,344,5,24,.77)],
        [(1457,363,33,22,.75),(1136,538,24,19,.57),(1450,523,58,21,.62),
         (1081,485,36,9,.85),(821,418,10,22,.78)],
        [(91,612,85,15,.95),(180,764,94,14,.86),(348,879,81,17,.69),
         (623,893,61,19,.68),(488,804,84,13,.79),(1358,623,139,26,.61)]]
    for i, patches in enumerate(groups):
        body.extend(['<g>',pulse(i,35.4+i*4.3,.073,.066)])
        body.extend(light(*entry) for entry in patches)
        body.append('</g>')
    return svg(1536,1536,''.join(body))


def snow_assets():
    a = dict(FAR=snow(svg,0), MID=snow(svg,1), NEAR=snow(svg,2),
                  CLOSE=snow(svg,3),
                  # Skip 28px of identical shoreline so fractional cover
                  # scales can't sample the moving row above the strip.
                  STILL=svg(1536,1536,"<path shape-rendering='crispEdges' d='M-4 1052H1540V1540H-4Z'/>"),
                  BANK=snowbank(), DUST=snowbank(True), TREES=treeline(),
                  ICELEFT=corner_ice(False), ICERIGHT=corner_ice(True))
    a['LIGHTS']=snow_light()
    a['BANK'],a['DUST']=rim(a['BANK']),rim(a['DUST'])
    a['TREES']=tinted(a['TREES'],{'bfcee5':'d7e4ed','acbfdb':'bccfdf','8da9cf':'95b3c7',
                    '7694bb':'789bad','f4f8ff':'fafcfd','f5f9ff':'e4edf4'})
    a['ICELEFT']=tinted(a['ICELEFT'],{'fff':'fefdf3','617e9d':'976f50'})
    a['ICERIGHT']=tinted(a['ICERIGHT'],{'fff':'ffffff','496e9b':'4e789a'})
    return a
