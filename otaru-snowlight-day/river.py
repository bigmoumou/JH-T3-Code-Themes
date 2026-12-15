"""Looping reflected radiance for the winter morning by the canal.

X, Y, Z are transverse, vertical and longitudinal in metres. The lens, eye
height, bathymetry and window positions are art-directed, not field data.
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


def surface_mask(polygon=WATER):
    shape=Image.new('L',(W,H))
    ImageDraw.Draw(shape).polygon(polygon,fill=1)
    margin=distance_transform_edt(np.asarray(shape))
    mask=np.clip((margin-1.8)/10,0,1)
    return (mask*mask*(3-2*mask)).astype('f')


def illumination_map():
    """Virtual vertical sources seen by the inclined facets of the canal.

    The bank follows the perspective of the quay. The lower window muntins
    break up the bright sky, while the red wall reflects the sun as a broad,
    softer shape. The moving field is independent of the painted sky.
    """
    y,x=np.ogrid[300:1260,0:1710]
    x,y=x.astype('f'),y.astype('f')
    top=np.interp(x,*zip(*BANK)).astype('f')
    z=np.clip((top-CY)/173.,.28,1.2)
    h=(y-top)/z
    # Bright upward-facing snow, dark retaining stones and the cornice.
    crest=(.70+.17*np.cos(.093*x)+.08*np.sin(.29*x))
    bright=crest*np.exp(-.5*((h-36.-7.*np.sin(.072*x))/11.)**2)
    bright+=.36*np.exp(-.5*((h-248.)/16.)**2)
    bright-=.31*np.exp(-.5*((h-11.)/6.)**2)
    # Rectangles of cool sky in the glass. Divide large windows into panes.
    for left,right,bottom,head,panes,gain in [
            (246,272,42,219,2,.76),(285,373,15,128,4,.48),
            (397,430,19,177,2,.57),(457,509,45,183,4,.73),
            (526,563,44,189,2,.88),(601,638,25,133,2,.46),
            (668,700,117,158,2,.62),(732,769,129,164,2,.65),
            (791,831,98,181,2,.56),(835,891,109,174,2,.55),
            (1105,1171,53,197,3,.84),(1393,1523,39,185,5,1.0)]:
        gate=smooth((x-left)/5.)*smooth((right-x)/5.)
        window=smooth((h-bottom)/12.)*smooth((head-h)/13.)
        pitch=(right-left)/panes
        rail=(.08+.92*smooth((np.abs((x-left)%pitch-pitch*.5)-1.1)/4.))
        rail=rail*(1.-.92*np.exp(-.5*((h-(bottom+.58*(head-bottom)))/5.)**2))
        bright+=gate*window*(gain*rail-.22)
    # Far ends of the reflected brick facade. Keep the coloured light
    # separate from highlights so the wall can scatter into slate water.
    brick=smooth((x-626.)/31.)*smooth((960.-x)/37.)
    clay=brick*smooth((h-48.)/42.)*smooth((348.-h)/88.)
    clay*=.66+.19*np.cos(.042*x+.009*h)+.08*np.sin(.167*x)
    # Sky gradient and fine variation from beams, shutters and stone.
    bands=(.47*np.sin(.039*x+.017*y)+.28*np.cos(.102*x-.021*y)
          +.51*np.cos(.069*y+.008*x)+.27*np.cos(.124*y-.008*x)
          +.17*np.cos(.212*y+.014*x))
    return (bright+.13*bands).astype('f'),clay.astype('f')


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
            slope=weight*(.00525*np.exp(-.5*((n-15.)/7.4)**2)
                          +.00195*np.exp(-.5*((n-28.)/9.4)**2))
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
        self.light,self.clay=illumination_map()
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
        self.wash=.63*blur+.37*fine+.57*(self.original-fine)
        self.shine=.53+.25*depth**.55
        self.cool=.53+.25*depth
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
        clay=map_coordinates(self.clay,coords,order=1,mode='nearest')
        cost=np.clip(dot*np.sqrt(ss/(1.+u*u+v*v)),0,1)
        fresnel=.0204+.9796*(1.-cost)**5
        # The sky enters at grazing angles. Two narrow banks of cloud
        # produce intermittently sharp silver crests, strongest near us.
        theta=F*ry+.10*rx*F
        threads=np.maximum(0.,np.cos(.082*theta+.45*np.sin(.028*rx*F)))**8
        sky=90.*fresnel+6.*np.cos(.044*theta)+threads*(10.+13.*self.depth)
        return np.stack((shine,sky,clay))

    def prepare(self):
        # Preserve the mean local value of the gouache over a loop.
        self.mean=sum(self.rays((i*.61803398875)%1.) for i in range(32))/32.

    def render(self, out, t):
        # Integrate one 40 ms exposure at two Gauss-Legendre nodes.
        dt=.5/(N*3.**.5)
        glass, sky, clay = .5*(self.rays(t-dt)+self.rays(t+dt))-self.mean
        light = glass*self.shine
        glint = .67*np.tanh(light.clip(min=0.)*1.30)
        dark = np.clip(-light*1.34,0.,.67)
        rgb=self.wash+(sky*self.cool)[:,None]*np.array([.88,.98,1.06],'f')
        rgb+=clay[:,None]*np.array([81.,33.,-8.],'f')
        rgb+=glint[:,None]*(np.array([271.,259.,240.],'f')-self.wash)
        rgb+=dark[:,None]*(np.array([30.,61.,87.],'f')-self.wash)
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
