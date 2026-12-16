"""Decode every frame, checking registration, motion and the wrap."""
from render import TARGET, STRIP, FOX_TOP, CANVAS, MAX_BYTES, TILE, COLS, ROWS, BOTTOM, ROW_HEIGHTS, fox_sheet, fox_source
from river import H,W, N,FPS,WATER,surface_mask, np, Image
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
    still=np.nonzero(~moving[576:])
    still=(still[0]+576,still[1])
    fixed=base[still]
    sampled=[]
    cand=[]
    with Image.open(TARGET) as reader:
        assert reader.size==CANVAS and reader.n_frames==N and reader.info['loop']==0
        for i in range(N):
            reader.seek(i)
            rgba=np.asarray(reader.convert('RGBA'))
            assert np.array_equal(rgba[FOX_TOP:],sprites), f'Fox sheet changed in frame {i}'
            frame=rgba[:FOX_TOP,:,:3]
            assert reader.info['duration']==1000//FPS
            assert np.array_equal(frame[H:],base[-STRIP:])
            assert np.array_equal(frame[:576],base[:576])
            assert np.array_equal(frame[still],fixed)
            if '--samples' in sys.argv and i in (0,45,175):
                Image.fromarray(frame[:H]).save(TARGET.with_name('preview_check-%d.png'%i),compress_level=1)
            sampled.append(frame[580:H:3,192:W:3].astype(np.int16))
            signal=[]
            for j,(x,y,h,_,_) in enumerate(SEATS):
                w=lights[j]
                pixels=frame[w.index].astype('f')
                wall=(w.wall>.4)&(np.abs(w.X)>h*.30)
                Y=(w.Y>.20*h)&(w.Y<1.35*h)&(np.abs(w.X)<h*.52)
                hot=np.clip(pixels[Y,1]-178.,0.,85.)
                assert hot.sum()>0, (i,j)
                signal.append([pixels[wall,0].mean(),(hot*w.X[Y]).sum()/hot.sum()])
            cand.append(signal)
    sample=np.array(sampled)
    c=np.array(cand)
    def delta(s,step):
        return np.abs(s-np.roll(s,step,axis=0)).mean(axis=tuple(range(1,s.ndim)))
    def score(s):
        d=delta(s,1)
        return [round(float(x),3) for x in [d[0],np.median(d),np.max(d),np.mean(delta(s,6))]]
    print('Frames:',N,'Still and all nonanimated pixels exact. Differences: wrap, median, max, 240ms')
    results={}
    for key,(x,y,w,h) in {'bridge':(248,607,171,53),'near glow':(1380,750,146,123),
                    'centre':(679,687,143,100),'dark waves':(921,870,425,149)}.items():
        cut=sample[:,(y-580)//3:(y-580+h)//3,(x-192)//3:(x-192+w)//3]
        results[key]=score(cut)
        print(key,results[key])
        assert .28<results[key][0]/results[key][1]<1.85
        assert results[key][3]>results[key][1]*1.15
    amp=np.ptp(c,axis=0)
    for j in range(len(SEATS)):
        print('Flame',j+1,'snow brightness span, tip centre span:px',amp[j])
    assert np.all(amp[:,0]>12) and np.all(amp[:,1]>.3)
    print('Candle independence: maximum abs correlation',np.max(np.abs(np.corrcoef(c[:,:,0].T)-np.eye(5))))
    assert np.max(np.abs(np.corrcoef(c[:,:,0].T)-np.eye(5)))<.93
    assert TARGET.stat().st_size<=MAX_BYTES
    print('PASS', TARGET.stat().st_size)
if __name__=='__main__':
    check()
