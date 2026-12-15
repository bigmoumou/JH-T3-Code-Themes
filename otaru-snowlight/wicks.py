"""Analytic candle flame, recessed snow bounce and spill on the path."""
import json
import hashlib
from pathlib import Path
import numpy as np
from math import sin, cos, tau

ROOT = Path(__file__).resolve().parent
PLATE = ROOT / 'scene.png'
LIGHTS = json.loads(PLATE.with_suffix('.lights.json').read_text(encoding='utf-8'))
assert hashlib.sha256(PLATE.read_bytes()).hexdigest() == LIGHTS['sha256']

# Actual wick seats. The centres in the light survey are *above* these.
# (x, y, nominal flame length, half width, shelteredness)
SEATS = [(194.1, 663.5, 6.9, 1.3, .82), (226.9, 705.5, 10., 1.9, .88),
         (297., 770.7, 14., 2.7, .94), (381.3, 846.1, 19.4, 3.6, .86),
         (512.9, 932.7, 25.1, 4.8, 1.)]


def smooth(x):
    t = np.clip(x, 0., 1.)
    return t*t*(3.-2.*t)


def blob(x, y):
    return np.exp(-.5*(x*x + y*y))


class Wick:
    def __init__(self, i, art, river):
        self.i = i
        x, y, self.h, self.w, self.wind = SEATS[i]
        item = LIGHTS['candles'][i]
        rx, ry = item['suggestedGlowRadii']
        self.r = rx
        self.ratio = ry/rx
        rng = np.random.default_rng(801 + 31*i)
        self.phase = rng.uniform(0, tau, 12)
        y0, x0 = np.mgrid[:art.shape[0], :art.shape[1]]
        # Coordinates relative to the flame, positive up. Light can only
        # reach the snow on this side of the canal, not the water behind it.
        nx, ny = (x0-x)/rx, (y0-y)/ry
        field = (nx+.19)**2+(ny+.03)**2
        mask = (field < 1.49**2) & (river == 0) & (x0 > 145)
        self.index = np.nonzero(mask)
        self.X = X = (x0[mask]-x).astype('f')
        self.Y = Y = (y-y0[mask]).astype('f')
        x, y = (X/rx), (Y/ry)
        color = art[mask].astype('f')
        # Infer the local occlusion of snow from the painted warm/cool
        # transition. Cool ridges screen the hidden side of each cavity.
        warmth = smooth((color[:,0]-color[:,2]+14.)/111.)
        self.fade = fade = smooth((1.48-np.sqrt(field[mask]).astype('f'))/.44)
        self.wall = (blob((x+.02)/.74, (y-.19)/.75)*(.19+.81*warmth)*fade)
        self.lip = (blob((x+.56)/.59, (y+.43+.07*x)/.22) *
                    (.47+.53*warmth)*fade)
        self.paths = np.stack((x,y),axis=0)
        # Subtract the baked emissive core from the local lighting budget.
        # Sample the material at either side of the wick, leaving grain,
        # cup, rim and wick below the flame intact.
        lo = np.floor(SEATS[i][0]-self.w*1.55-1).astype(int)
        hi = np.ceil(SEATS[i][0]+self.w*1.55+1).astype(int)
        row = self.index[0]
        t = np.clip((self.index[1]-lo)/(hi-lo),0.,1.)[:,None].astype('f')
        material = art[row,lo]*(1.-t)+art[row,hi]*t
        core = smooth((1.25*self.h-Y)/(.20*self.h))*smooth((Y+.55)/.94)
        core *= smooth((1.55*self.w+.5-np.abs(X))/(.47*self.w+.4))
        self.material = color+(material-color)*core[:,None]
        self.flame = np.flatnonzero((np.abs(X)<self.h*.65+2) &
                                    (Y>-.7) & (Y<self.h*1.38+1))
        self.ink = np.array([1.,.72,.32],'f')
        self.fill = np.array([1.,.69,.25],'f')
        # Fixed projected source-to-wall vectors in a shallow snow recess.
        # The emitting centre sits a little in front of the back wall.
        self.z2 = .27 + .12*np.square(x+.2) + .09*smooth(.5-y)
        self.ref = self.z2 + x*x + (y-.18)**2

    def state(self, cycle):
        # A breeze travels down the row. Sheltered flames respond at
        # different phases and on different time scales. Integer harmonics
        # make both position and velocity continuous through the loop.
        t, p = tau*cycle, self.phase
        a = t-.102*self.i
        breeze = .59*sin(2*a+.64)+.28*sin(5*a-1.5)+.13*sin(8*a)
        puff = (.5+.5*cos(3*t+p[0]))**6
        eddy = .49*sin(7*t+p[1])+.34*sin(13*t+p[2])+.17*sin(24*t+p[3])
        lean = self.wind*(.145*breeze+.135*eddy+.12*puff*sin(5*t+p[4]))
        curl = .044*sin(17*t+p[5])+.022*sin(29*t+p[1])
        flutter = (.40*sin(4*t+p[6])+.27*sin(9*t+p[7])+.18*sin(15*t+p[8])
                   +.09*sin(27*t+p[9])+.06*sin(41*t+p[10]))
        feed = .59*sin(2*t+p[11])+.41*sin(5*t+p[3])
        power = 1.+.26*feed+.29*flutter-.15*puff-.28*abs(lean)
        length = 1.+.112*feed+.17*flutter-.105*puff-.23*abs(lean)
        return lean, curl, length, power

    def illuminate(self, image, cycle):
        lean, curl, length, power = self.state(cycle)
        x,y = self.paths
        # Irradiance ratio for an offset emitter, with a cosine falloff.
        # Snow scatters some of the flux through the front lip. A soft
        # shadow moves away from the tip as the flame leans into the recess.
        dx = lean*.195
        dy = .18*length
        d2 = self.z2+(x-dx)**2+(y-dy)**2
        flux = power*(self.ref/d2)**1.35
        side = (1.45*lean*x+.35*(length-1.)*y)
        change = self.wall*(flux-1.+side)
        spill = self.lip*((power-1.)*.95-.59*lean)
        ambient = blob((x-dx)/.40,(y-dy)/.42)*self.fade
        rgb = self.material + change[:,None]*(self.ink*92.)
        rgb += spill[:,None]*(self.fill*77.)
        rgb += ((power-.94)*ambient)[:,None]*(self.fill*29.)
        j = self.flame
        # Fixed wick, rising buoyant narrow flame, lagging tip. Its hot
        # inner core and cooler amber envelope have different contours.
        s = self.Y[j]/(length*self.h)
        t = np.clip(s,0,1)
        center = self.h*(lean*t**1.68+curl*t*np.sin(np.pi*t))
        radius = self.w*(1.07-.32*(length-1.))*(1.-t)**.77*(.65+1.22*t)
        distance = np.abs(self.X[j]-center)
        a = smooth((radius-distance+.53)/1.06)*smooth((s+.035)*8.)*smooth((1.015-s)*9.)
        amber = blob(distance/(radius*.92+.48), (s-.46)/.56)
        hot = blob(distance/(radius*.54+.45), (s-.39)/.35)
        fire = np.stack((248.+7.*amber, 167.+51.*amber+38.*hot,
                         58.+80.*amber+83.*hot),axis=1)
        rgb[j] += a[:,None]*(fire-rgb[j])
        image[self.index] = np.clip(rgb+.5,0,255).astype('uint8')
