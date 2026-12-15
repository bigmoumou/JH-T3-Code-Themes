"""Portable H.264 preview. Sample the WebP and theme snow/halo layers."""
from render import NAME,TARGET,N,H,W,ROOT,Image,np
from river import FPS
import json
import re
import xml.etree.ElementTree as ET
from urllib.parse import unquote
from math import floor,cos,pi
import imageio_ffmpeg as ff

INK = np.array([255.,252.,250.],'f')
SPEED=.63


def groups(xml, name):
    return xml.findall('{http://www.w3.org/2000/svg}'+name)


def draw_glow(out, xml, time):
    for g in groups(xml,'g'):
        anim=groups(g,'animate')[0]
        phase=(time/float(anim.get('dur')[:-1]))%1
        stops=[float(s) for s in anim.get('values').split(';')]
        lum=np.interp(phase,np.linspace(0,1,len(stops)),stops)
        for item in groups(g,'ellipse'):
            x,y,u,v=[float(item.get(k)) for k in ('cx','cy','rx','ry')]
            x0,y0,x1,y1=max(0,int(x-u)),max(0,int(y-v)),min(W,int(x+u)+1),min(H,int(y+v)+1)
            Y,X=np.ogrid[y0:y1,x0:x1]
            r=np.hypot((X-x)/u,(Y-y)/v)
            a=(lum*float(item.get('opacity'))*np.interp(r,[0.,.37,1.],[.84,.42,0.]))[:,:,None]
            col=np.stack([np.interp(r,[0.,.37,1.],c) for c in
                         [(255,255,239),(231,193,160),(173,120,105)]],axis=-1)
            q=out[y0:y1,x0:x1]
            q[:]=q+(col-q)*a+.5


class Flakes:
    def __init__(self, xml, css, layer):
        tile=ET.fromstring(xml)
        self.w,self.h=int(tile.get('width')),int(tile.get('height'))
        self.name=['far','mid','near','close'][layer]
        self.dx=[52,56,72,118][layer]
        self.gust=[9,18,30,48][layer]
        self.period=[11.9,8.7,6.85,5.46][layer]/SPEED
        self.offset=[4.2,7.4,3.2,2.7][layer]
        keys=css.split('@keyframes ot-'+self.name+'{')[1].split('}}')[0]
        moves=re.findall(r'([0-9]+)%\{transform:translate3d\(([-0-9]+)',keys)
        self.stops,self.steps=np.array(moves,dtype='f').T
        self.soft=float(re.search(r"<stop offset='([.0-9]+)'",xml)[1])
        self.flakes=[]
        for g in groups(tile,'g'):
            for item in groups(g,'ellipse'):
                x,y,rx,ry=[float(item.get(k)) for k in ('cx','cy','rx','ry')]
                self.flakes.append((x,y,rx,ry,.61*float(g.get('opacity'))))

    def draw(self,out,time):
        # Match the two superposed translations of the theme keyframes.
        mid=(time+self.offset)/self.period%1
        gust=(time+2.)/(19.3/SPEED)%1
        points=[0,.14,.36,.51,.69,.86,1.]
        vals=[0,-.5,1,.45,-.95,.23,0]
        i=int(np.searchsorted(points,gust,side='right'))-1
        t=(gust-points[i])/(points[i+1]-points[i])
        breeze=self.gust*(vals[i]+(vals[i+1]-vals[i])*(1.-cos(pi*t))/2.)
        dx=np.interp(100*mid,self.stops,self.steps)-self.dx+breeze
        dy=self.h*mid
        for x,y,rx,ry,a in self.flakes:
            # Small subpixel kernels keep distant flakes from strobing.
            X=(x+dx)%self.w
            Y=(y+dy)%self.h
            nx,ny=int(rx+2),int(ry+2)
            xx=np.arange(-nx,nx+1,dtype='f')-(X-floor(X))
            yy=np.arange(-ny,ny+1,dtype='f')-(Y-floor(Y))
            r=np.hypot(xx[None,:]/rx,yy[:,None]/ry)
            edge=min(self.soft,max(0.,1.-1./rx))
            z=(np.interp(r,[0.,edge,1.+.34/rx],[1.,.94,0.])*a).astype('f')[:,:,None]
            for row in range(floor(Y)-self.h,H+ny,self.h):
                if row < -ny: continue
                y0,y1=max(row-ny,0),min(row+ny+1,H)
                for col in range(floor(X)-self.w,W+nx,self.w):
                    if col < -nx:continue
                    x0,x1=max(col-nx,0),min(col+nx+1,W)
                    q=out[y0:y1,x0:x1]
                    alpha=z[y0-row+ny:y1-row+ny,x0-col+nx:x1-col+nx]
                    q[:]=q+(INK-q)*alpha+.5


def export():
    css=json.loads((ROOT/'theme.json').read_text(encoding='utf8'))['css']
    tiles=[unquote(s) for s in re.findall(r'url\("data:image/svg\+xml,([^"]+)"\)',css)]
    glow=ET.fromstring(tiles[0])
    snow=[Flakes(tile,css,i) for i,tile in enumerate(tiles[1:5])]
    target=ROOT/(NAME+'.mp4')
    temp=ROOT/(NAME+'.tmp.mp4')
    writer=ff.write_frames(str(temp),(W,H),fps=FPS,quality=None,codec='libx264',
              output_params=['-preset','fast','-crf','16','-threads','4',
                             '-movflags','+faststart','-an'],ffmpeg_log_level='error')
    writer.send(None)
    try:
        with Image.open(TARGET) as source:
            for i in range(N):
                source.seek(i)
                rgb=np.asarray(source.convert('RGB'))[:H].copy()
                draw_glow(rgb,glow,i/FPS)
                for layer in snow:
                    layer.draw(rgb,i/FPS)
                writer.send(rgb)
    finally:
        writer.close()
    reader=ff.read_frames(str(temp))
    meta=next(reader)
    assert meta['size']==(W,H) and meta['fps']==FPS and sum(1 for _ in reader)==N
    temp.replace(target)
    print('Movie verified:', meta['codec'],meta['size'],meta['fps'],meta['duration'],target.stat().st_size)
if __name__=='__main__':
    export()
