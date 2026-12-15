"""Looping reflected radiance for the snow-candle illustration.

X, Y, Z are transverse, vertical and longitudinal in metres. The lens, eye
height, bathymetry and emitting windows are art-directed, not field data.
Only the virtual light field is sampled along rays; the drawing stays put.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from math import tau, sin, cos
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
from PIL import Image, ImageDraw
from wicks import PLATE, ROOT, Wick, smooth

W, H, FPS = 1536, 1024, 25
PERIOD = 10
N = FPS*PERIOD
F, EYE, CX, CY = 1240., 3.25, 745., 528.
# Deliberately inset at the snowy quay, the bridge and the candle niches.
BANK = [(254,597),(278,595),(285,585),(306,580),(348,580),(366,584),
        (369,593),(408,594),(466,602),(538,609),(638,618),(721,626),
        (829,638),(918,647),(1010,658),(1098,670),(1196,682),(1291,692),
        (1407,703),(1536,718)]
# Walk up the near bank. The small shelves between candles protrude
# much farther into the canal than a straight line between the wicks.
NEAR = [(229,616),(226,626),(232,641),(238,659),(245,666),(265,678),
        (272,687),(296,696),(310,704),(317,712),(335,720),(358,731),
        (373,747),(387,759),(416,764),(435,768),(446,779),(454,787),
        (470,796),(483,806),(499,811),(528,819),(564,832),(575,843),
        (600,852),(614,862),(628,882),(643,895),(670,904),(692,924),
        (711,936),(736,944),(752,955),(775,965),(809,972),(822,980),
        (840,993),(850,1002),(881,1009),(908,1020),(919,1024)]
WATER = BANK+[(1536,1024)]+NEAR[::-1]+[(236,606)]
# Screen positions of virtual emitters in calm water, calibrated to painted
# light streaks. Split larger window groups into individual panes.
PANES = [(253,597,671,2.9,.86),(266,595,672,3.5,1.0),
         (299,585,647,2.1,.76),(365,587,633,2.3,.76),(388,593,634,1.9,.32),
         (415,597,669,3.7,.86),(465,603,642,2.3,.40),(496,604,683,4.4,.93),
         (542,609,705,4.1,.60),(550,612,722,5.6,1.06),(557,613,710,3.5,.78),
         (599,619,698,4.4,.53),(620,615,692,3.2,.21),
         (739,644,796,5.8,.65),(749,645,826,7.7,.87),(761,646,778,4.9,.63),
         (814,654,769,4.7,.32),(868,657,746,3.1,.22),
         (925,668,781,4.7,.31),(1132,691,790,5.1,.83),(1142,681,826,7.2,.98),
         (1163,698,795,5.1,.78),(1297,706,813,4.7,.22),
         (1424,739,868,7.8,.86),(1439,737,868,9.,.92),
         (1464,740,903,11.,1.13),(1479,731,902,10.,1.11),(1501,733,875,7.,1.04)]


def surface_mask(polygon=WATER):
    shape=Image.new('L',(W,H))
    ImageDraw.Draw(shape).polygon(polygon,fill=1)
    margin=distance_transform_edt(np.asarray(shape))
    mask=np.clip((margin-1.8)/10,0,1)
    return (mask*mask*(3-2*mask)).astype('f')


def illumination_map():
    # Light behind window muntins. Limited footprints: a reflected pane
    # can enter a neighbouring dark patch, not stretch across the river.
    y,x = np.ogrid[300:1260, 0:1710]
    x,y = x.astype('f'),y.astype('f')
    bright = np.zeros((len(y),x.size),'f')
    for cx,top,bottom,r,e in PANES:
        xx=(x-cx)/r
        yy=(y-top)/(bottom-top)
        aperture=np.exp(-1.24*((yy-.45)*2.)**2)
        bars=1.-.79*np.exp(-((yy-.37)/.042)**2)-.58*np.exp(-((yy-.65)/.029)**2)
        bright+=e*(aperture*bars*np.exp(-.69*xx**2)
                   +.12*aperture*np.exp(-.105*xx**2))
    # Soft, cool shapes beyond the reflected quay. The horizontal bands
    # represent the dark eaves, snow and sky lighting, not a texture scroll.
    wall = (.49*np.sin(.033*x+.015*y)+.25*np.sin(.112*x-.021*y)
            +.38*np.cos(.067*y+.008*x)+.26*np.cos(.129*y-.009*x)
            +.19*np.cos(.24*y+.016*x)+.11*np.sin(.34*y-.023*x))
    return np.minimum(bright,1.38), wall


def spectrum():
    # Opposing wave trains, a weaker oblique bank return, fine wind ripples.
    # Solve the finite-depth gravity/capillary dispersion relation for each
    # harmonic so the animation is differentiable across the 10 s seam.
    rng=np.random.default_rng(73158)
    for direction,weight,cycles in [
          (167,1.0,(6,8,10,12,13,14,16,17,19,22,24,27,31,35,41)),
          (205,.68,(7,9,11,13,15,18,20,21,25,29,33,39)),
          (20,.48,(7,10,12,15,16,18,23,27,32,38)),
          (-34,.31,(9,11,14,17,21,26,33))]:
        for n in cycles:
            a=np.deg2rad(direction+rng.uniform(-13,13))
            omega2=(tau*n/PERIOD)**2
            k=omega2/9.81
            for _ in range(5):
                k=omega2/((9.81+.000074*k*k)*np.tanh(k*3.2))
            slope=weight*(.0059*np.exp(-.5*((n-15.)/7.4)**2)
                          +.0023*np.exp(-.5*((n-28.)/9.4)**2))
            yield n, k, sin(a), cos(a), slope, rng.uniform(0,tau)


class Canal:
    def __init__(self, base):
        self.mask=surface_mask(WATER)
        self.loc=np.nonzero(self.mask>0)
        y,x=[s.astype('f') for s in self.loc]
        self.u=u=(x-CX)/F
        self.v=v=(y-CY)/F
        Z=EYE/v
        X=Z*u
        ax,ay=zip(*BANK)
        bank=np.interp(x,ax,ay).astype('f')
        # The virtual facades lie behind the quay. Close to the bridge
        # tiny changes in height reveal a narrow strip of reflected sky.
        self.zratio=np.clip(.88*(bank-CY)/(y-CY),.04,.96)
        self.depth=depth=np.clip((y-584.)/435.,0.,1.)
        self.light,self.wall=illumination_map()
        self.edge=(self.mask[self.loc]*smooth((y-576)/32))[:,None]
        self.modes=list(spectrum())
        self.basis=np.empty((2*len(self.modes),len(y)),'f')
        for j,(n,k,dx,dz,w,phi) in enumerate(self.modes):
            phase=k*(dx*X+dz*Z)+phi
            # Perspective foreshortening gives the far water a much larger
            # world-space pixel footprint. Filter out subpixel waves there.
            footprint=(k*Z/F)*np.hypot(dx,(dx*u+dz)/v)
            amp=w*np.exp(-.5*(.67*footprint)**2)
            self.basis[2*j]=amp*np.cos(phase)
            self.basis[2*j+1]=amp*np.sin(phase)
        # Stationary dry-brush pigment, with a softer wash underneath
        # instead of frozen points of light competing with the new rays.
        p=base.astype('f')
        self.original=p[self.loc]
        fine=gaussian_filter(p,(.9,.72,0))[self.loc]
        blur=gaussian_filter(p,(4.7,2.1,0))[self.loc]
        self.wash=.60*blur+.40*fine+.68*(self.original-fine)
        self.shine=(.62+.46*depth**.45)*(1.-.20*smooth((x-1330.)/105.))
        self.cool=.47+.54*depth
        self.mean=None

    def rays(self,t):
        coef=np.empty((3,len(self.basis)),'f')
        for j,(n,k,dx,dz,_,_) in enumerate(self.modes):
            a=cos(tau*n*t)
            b=sin(tau*n*t)
            coef[:,2*j]=(a*dx,a*dz,-b/k)
            coef[:,2*j+1]=(b*dx,b*dz,a/k)
        sx,sz,elev=coef@self.basis
        u,v=self.u,self.v
        # Reflection of ray (u,-v,1) about local normal (-sx,1,-sz).
        ss=1.+sx*sx+sz*sz
        dot=(v+u*sx+sz)/ss
        rz=1.-2.*sz*dot
        rx=(u-2.*sx*dot)/rz
        ry=(2.*dot-v)/rz
        reach=1.-self.zratio*(1.-elev/EYE)
        x=CX+F*(u+(rx-u)*reach)
        y=CY+F*(v+(ry-v)*reach+2.*elev*v*self.zratio/EYE)
        coords=np.stack((y-300,x))
        shine=map_coordinates(self.light,coords,order=1,mode='nearest')
        wall=map_coordinates(self.wall,coords,order=1,mode='nearest')
        cost=np.clip(dot*np.sqrt(ss/(1.+u*u+v*v)),0,1)
        fresnel=.0204+.9796*(1.-cost)**5
        # Reflections at shallow angles are stronger. Long-wavelength
        # sky fill and much sharper strips of cold light between the roofs.
        sky=(fresnel*112.+wall*14.+
             5.*np.cos(.049*(CY+F*ry)+.012*rx*F))
        return np.stack((shine,sky))

    def prepare(self):
        self.mean=sum(self.rays((i*.61803398875)%1.) for i in range(32))/32.
        # Occlusion / angular falloff outside the main light paths. Do not
        # let a single steep ripple flash as brightly as the source window.
        field=np.zeros((H,W),'f')
        field[self.loc]=self.mean[0]
        vicinity=gaussian_filter(field,(15.,7.))[self.loc]
        self.shine *= .39+.61*smooth(vicinity/.16)

    def render(self, out, t):
        # Integrate one 40 ms exposure at two Gauss-Legendre nodes.
        # This tames the short, bright reflections without slowing swells.
        dt=.5/(N*3.**.5)
        direct, sky = .5*(self.rays(t-dt)+self.rays(t+dt))-self.mean
        warmth = direct*self.shine
        # Warm energy, reflection gaps and a weak blue skylight are
        # shaded separately to keep the colour of the source gouache.
        ice = sky*self.cool
        glint = .81*np.tanh(warmth.clip(min=0.)*1.55)
        dark = np.clip(-warmth*1.61,0,.85)
        rgb = self.wash + ice[:,None]*np.array([.58,.76,1.],'f')
        rgb += glint[:,None]*(np.array([306.,214.,116.],'f')-self.wash)
        rgb += dark[:,None]*(np.array([31.,41.,68.],'f')-self.wash)
        out[self.loc]=np.clip(self.original+self.edge*(rgb-self.original)+.5,0.,255.).astype('uint8')


class Scene:
    def __init__(self):
        self.base=np.asarray(Image.open(PLATE).convert('RGB'))
        assert self.base.shape==(H,W,3)
        self.river=Canal(self.base)
        self.lights=[Wick(i,self.base,self.river.mask) for i in range(5)]
        self.animate=self.river.mask>0
        for l in self.lights:
            self.animate[l.index]=True
        self.river.prepare()

    def render(self, frame_index):
        t=frame_index/N
        rgb=self.base.copy()
        self.river.render(rgb,t)
        for w in self.lights:
            w.illuminate(rgb,t)
        return rgb
