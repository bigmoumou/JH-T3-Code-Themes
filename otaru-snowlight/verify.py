"""Check the static sheet, all crop positions, animation and the loop seam."""
from render import (TARGET, STRIP, FOX_TOP, FOX_END, CANVAS, MAX_BYTES, TILE,
                    COLS, ROWS, BOTTOM, ROW_HEIGHTS, fox_sheet, fox_source,
                    T, GUARD, STRIDE, COLUMNS, IDLE_SKIP, DENSITY, light_tile, canal_frame)
from scipy.ndimage import maximum_filter
from hashlib import sha256
from river import H, W, N, WATER, surface_mask, np, Image
from wicks import PLATE, SEATS, Wick
import sys

def check():
    sprites=np.asarray(fox_sheet())
    source=np.asarray(fox_source())
    # Restore every original 128px row, including any transparent margins.
    y=0
    for i,h in enumerate(ROW_HEIGHTS):
        original=source[i*TILE:(i+1)*TILE]
        restored=np.zeros_like(original)
        n=min(BOTTOM,h)
        restored[BOTTOM-n:BOTTOM]=sprites[y+h-n:y+h]
        assert np.array_equal(restored,original), f'Row {i} changed in packing'
        y+=h
    assert y==len(sprites)
    cells=source.reshape(ROWS,TILE,COLS,TILE,4).transpose(0,2,1,3,4).reshape(-1,TILE,TILE,4)
    assert len(cells)==888
    # Empty snow at either end, a full seated pose, and room at all edges.
    alpha=cells[:,:,:,3]
    assert alpha[0].max()==alpha[-1].max()==0 and (alpha[318]>128).sum()>4000
    assert alpha[:,[0,-1],:].max()<=12 and alpha[:,:,[0,-1]].max()<=12
    assert (alpha[230:741,117:121]>128).any(axis=(1,2)).all()
    assert not np.array_equal(cells[318],cells[579])
    base=np.asarray(Image.open(PLATE).convert('RGB'))
    mask=surface_mask(WATER)
    moving=mask>0
    lights=[Wick(j,base,mask) for j in range(len(SEATS))]
    for w in lights:
        moving[w.index]=True
    # A Lanczos footprint plus bilinear sampling can reach a few pixels
    # beyond the source mask. Check the unfiltered plate exactly below.
    still=np.nonzero(~maximum_filter(moving, size=33))
    fixed=base[still]
    unique=set()
    sampled=[]
    cand=[]
    reference=[]
    original=base.copy()
    with Image.open(TARGET) as sheet:
        assert sheet.size==CANVAS and sheet.n_frames==1 and sheet.mode=='RGBA'
        rgba=np.asarray(sheet)
        assert np.array_equal(rgba[:H,:,:3],base) and rgba[:H,:,3].min()==255
        assert np.array_equal(rgba[H:FOX_TOP,:,:3],base[-STRIP:])
        assert np.array_equal(rgba[FOX_TOP:FOX_END],sprites)
        bands=rgba[FOX_END:,:,3].reshape(-1,STRIDE,W)
        assert not bands[:,:GUARD].any() and not bands[:,-GUARD:].any()
        # The first empty fox pose must skip the light tiles beneath it.
        assert FOX_END + IDLE_SKIP*DENSITY >= CANVAS[1]
        for i in range(N):
            tile=light_tile(sheet,i)
            assert tile.getchannel('A').getbbox()
            unique.add(sha256(tile.tobytes()).digest())
            frame=np.asarray(canal_frame(sheet,i))
            assert np.array_equal(frame[:T],base[:T])
            assert np.array_equal(frame[still],fixed)
            if '--samples' in sys.argv and i in (0,45,175):
                Image.fromarray(frame[:H]).save(TARGET.with_name('preview_check-%d.png'%i),compress_level=1)
            sampled.append(frame[580:H:3,192:W:3].astype(np.int16))
            signal=[]
            raw=[]
            for j,(x,y,h,_,_) in enumerate(SEATS):
                w=lights[j]
                pixels=frame[w.index].astype('f')
                wall=(w.wall>.4)&(np.abs(w.X)>h*.30)
                Y=(w.Y>.20*h)&(w.Y<1.35*h)&(np.abs(w.X)<h*.52)
                w.illuminate(original,i/N)
                for result, values in ((signal,pixels),(raw,original[w.index].astype('f'))):
                    hot=np.clip(values[Y,1]-178.,0.,85.)
                    assert hot.sum()>0, (i,j)
                    result.append([values[wall,0].mean(),(hot*w.X[Y]).sum()/hot.sum()])
            cand.append(signal)
            reference.append(raw)
    assert len(unique)==N
    sample=np.array(sampled)
    c=np.array(cand)
    def delta(s,step):
        return np.abs(s-np.roll(s,step,axis=0)).mean(axis=tuple(range(1,s.ndim)))
    def score(s):
        d=delta(s,1)
        return [round(float(x),3) for x in [d[0],np.median(d),np.max(d),np.mean(delta(s,6))]]
    print('Frames:',N,'Static plate and fox exact. Light changes at wrap, median, max, 240ms')
    results={}
    for key,(x,y,w,h) in {'bridge':(248,607,171,53),'near glow':(1380,750,146,123),
                    'centre':(679,687,143,100),'dark waves':(921,870,425,149)}.items():
        cut=sample[:,(y-580)//3:(y-580+h)//3,(x-192)//3:(x-192+w)//3]
        results[key]=score(cut)
        print(key,results[key])
        assert .28<results[key][0]/results[key][1]<1.85
        assert results[key][3]>results[key][1]*1.15
    ref=np.array(reference)
    amp=np.ptp(c,axis=0)
    # Check the full-resolution flame trajectories before sampling.
    assert np.all(np.ptp(ref[:,:,1],axis=0)>.3)
    for j,w in enumerate(lights):
        # The far wick is less than two tile pixels tall. Check its motion
        # relative to its projected width and verify the original light curve.
        sweep=.1*w.w if w.h < 2*COLUMNS else .3
        corr=np.corrcoef(c[:,j,0],ref[:,j,0])[0,1]
        print('Flame',j+1,'brightness span, tip span (px)',amp[j],'light correlation',round(corr,3))
        assert amp[j,0]>12 and amp[j,1]>sweep and corr>.95
    print('Candle independence: maximum abs correlation',np.max(np.abs(np.corrcoef(c[:,:,0].T)-np.eye(5))))
    assert np.max(np.abs(np.corrcoef(c[:,:,0].T)-np.eye(5)))<.93
    assert TARGET.stat().st_size<=MAX_BYTES
    print('PASS', TARGET.stat().st_size)
if __name__=='__main__':
    check()
