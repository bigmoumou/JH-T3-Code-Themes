"""Pack the simulated light transport in the T3 background image budget."""
from io import BytesIO
import struct
import numpy as np
from PIL import Image
from time import perf_counter
from river import Scene, N, FPS, H, W
from wicks import ROOT

NAME = 'otaru-snowlight-day'
TARGET = ROOT / (NAME+'.webp')
# The static lower half is stored below the viewport for reduced motion.
STRIP = 512
L, T = 160, 576
AREA = np.s_[T:, L:]


def u24(n):
    return n.to_bytes(3, 'little')


def chunk(kind,data):
    return kind+struct.pack('<I',len(data))+data+(b'\0' if len(data)&1 else b'')


def encode_image(picture,**options):
    buf=BytesIO()
    picture.save(buf,format='WEBP',method=4,**options)
    return buf.getvalue()


def frame(x,y,w,h,webp):
    # Keep only the alpha and image payload of the still WebP. Frames are
    # opaque over moving pixels and transparent over the static plate.
    assert x%2==y%2==0
    header=u24(x//2)+u24(y//2)+u24(w-1)+u24(h-1)+u24(1000//FPS)+b'\0'
    payload=b''
    i=12
    while i<len(webp):
        size=int.from_bytes(webp[i+4:i+8],'little')
        j=i+8+size+(size&1)
        if webp[i:i+4] in (b'VP8L',b'VP8 ',b'ALPH'):
            payload+=webp[i:j]
        i=j
    assert payload
    return chunk(b'ANMF',header+payload)


def pack(scene, quality, target=TARGET):
    """First full frame is lossless. All other frames are transparent
    deltas on a shared, never-cleared canvas. No flicker on the buildings."""
    start=perf_counter()
    ext=b'\x12\0\0\0'+u24(W-1)+u24(H+STRIP-1)
    animation=bytearray(b'WEBP'+chunk(b'VP8X',ext)+chunk(b'ANIM',bytes(6)))
    inside=scene.animate[AREA]
    alpha=inside.astype('uint8')*255
    assert not scene.animate[:T].any() and not scene.animate[:,:L].any()
    for i in range(N):
        rgb=scene.render(i)
        rgba=np.dstack((rgb[AREA]*inside[:,:,None],alpha))
        patch=encode_image(Image.fromarray(rgba), quality=quality)
        if i==0:
            # Pass frame zero through the identical lossy codec once, then
            # reuse those decoded pixels. Never flash the still at the seam.
            full=Image.fromarray(np.vstack((scene.base,scene.base[-STRIP:])))
            layer=Image.open(BytesIO(patch)).convert('RGBA')
            full.paste(layer,(L,T),layer)
            animation+=frame(0,0,*full.size,encode_image(full,lossless=True))
        else:
            animation+=frame(L,T,rgba.shape[1],rgba.shape[0],patch)
        if i%50==0:
            print(f'{i+1}/{N}, {len(animation):,} bytes, {perf_counter()-start:.1f}s',flush=True)
    stream=b'RIFF'+struct.pack('<I',len(animation))+animation
    if len(stream)>15_985_000:
        print('Over portable size target, lowering WebP quality',len(stream),quality)
        assert quality>52
        return pack(scene,quality-(5 if len(stream)>17_200_000 else 2),target)
    tmp=target.with_suffix('.pending.webp')
    tmp.write_bytes(stream)
    with Image.open(tmp) as decoded:
        assert decoded.size==(W,H+STRIP) and decoded.n_frames==N and decoded.info['loop']==0
        decoded.seek(N-1)
        assert np.array_equal(np.asarray(decoded.convert('RGB'))[H:],scene.base[-STRIP:])
    tmp.replace(target)
    print(f'{target.name} | {len(stream):,} bytes | q{quality} | {FPS} fps | {N/FPS:.1f}s',flush=True)


if __name__=='__main__':
    pack(Scene(),78)
