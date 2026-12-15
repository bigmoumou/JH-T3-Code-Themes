"""Decode the morning animation and check registration, motion and continuity."""
from render import TARGET,STRIP
from river import H,W, N,FPS,WATER,surface_mask, np, Image
from wicks import PLATE, SEATS, Wick
import sys

def check():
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
        assert reader.size==(W,H+STRIP) and reader.n_frames==N and reader.info['loop']==0
        for i in range(N):
            reader.seek(i)
            frame=np.asarray(reader.convert('RGB'))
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
                # The shaded wick has much brighter red and green than its
                # surroundings. Weight the warm core, excluding lit snow.
                hot=np.clip(pixels[Y,1]-213.,0.,42.)*np.clip((pixels[Y,0]-235.)/14.,0.,1.)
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
    for key,(x,y,w,h) in {'bridge':(248,607,171,53),'morning windows':(1380,750,146,123),
                    'centre':(679,687,143,100),'foreground':(921,870,425,149)}.items():
        cut=sample[:,(y-580)//3:(y-580+h)//3,(x-192)//3:(x-192+w)//3]
        results[key]=score(cut)
        print(key,results[key])
        assert .28<results[key][0]/results[key][1]<1.85
        assert results[key][3]>results[key][1]*1.15
    amp=np.ptp(c,axis=0)
    for j in range(len(SEATS)):
        print('Flame',j+1,'snow brightness span, tip centre span:px',amp[j])
    # The shaded snow should react gently, without a candle lighting
    # the entire bank in broad daylight. The small distant flame can
    # only move a fraction of a pixel in a 1536-wide frame.
    assert np.isfinite(amp).all()
    assert np.all((amp[:,0]>2.) & (amp[:,0]<39.)) and np.all(amp[:,1]>.15)
    print('Candle independence: maximum abs correlation',np.max(np.abs(np.corrcoef(c[:,:,0].T)-np.eye(5))))
    assert np.max(np.abs(np.corrcoef(c[:,:,0].T)-np.eye(5)))<.93
    assert TARGET.stat().st_size<16_000_000
    print('PASS', TARGET.stat().st_size)
if __name__=='__main__':
    check()
