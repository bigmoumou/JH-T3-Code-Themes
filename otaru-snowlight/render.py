"""Pack the simulated light transport in the T3 background image budget."""
from io import BytesIO
import struct
import numpy as np
from PIL import Image
from time import perf_counter
from river import Scene, N, FPS, H, W
from wicks import ROOT

NAME = 'otaru-snowlight'
TARGET = ROOT / (NAME+'.webp')
# One art file in T3. Above the fox sheet are the live canal and its
# reduced-motion strip. Only the canal changes between WebP frames.
STRIP = 512
FOX_TOP = H + STRIP
TILE, COLS, ROWS = 128, 12, 74
DENSITY = 2
# (First row, retained height in CSS pixels). The fox spends part of
# each visit below the snow. Strip transparent rows above the ears and
# below the paws, keeping the same baseline across all 888 poses.
# Four-pixel increments align row changes at 125%, 150% and 200% zoom.
BANDS = ((0,12), (5,20), (8,28), (14,36), (16,56),
         (38,64), (46,56), (52,52), (66,24), (70,16))
BOTTOM = 124
ROW_HEIGHTS = tuple(height * DENSITY
                    for (start, height), (end, _) in zip(BANDS, BANDS[1:] + ((ROWS,0),))
                    for _ in range(end-start))
CANVAS = (W, FOX_TOP + sum(ROW_HEIGHTS))
assert len(ROW_HEIGHTS) == ROWS and CANVAS == (1536,8192)
MAX_BYTES = 16 * 1024 * 1024
L, T = 160, 576
AREA = np.s_[T:, L:]


def fox_source():
    with Image.open(ROOT / 'snowfox.png') as source:
        assert source.size == (W, TILE * ROWS) and TILE * COLS == W
        return source.convert('RGBA')


def fox_sheet():
    source = fox_source()
    sheet = Image.new('RGBA', (W, sum(ROW_HEIGHTS)))
    y = 0
    for i, height in enumerate(ROW_HEIGHTS):
        row = source.crop((0, i*TILE, W, (i+1)*TILE))
        top = BOTTOM - height
        ink = row.getchannel('A').getbbox()
        assert not ink or (ink[1] >= top and ink[3] <= BOTTOM), f'Clipped fox in row {i}'
        # Crop each row on its own so negative top pads it with clear pixels.
        sheet.paste(row.crop((0, top, W, BOTTOM)), (0, y))
        y += height
    return sheet


def u24(n):
    return n.to_bytes(3, 'little')


def chunk(kind,data):
    return kind+struct.pack('<I',len(data))+data+(b'\0' if len(data)&1 else b'')


def encode_image(picture,method=4,**options):
    buf=BytesIO()
    picture.save(buf,format='WEBP',method=method,**options)
    return buf.getvalue()


def frame(x,y,w,h,webp):
    # Keep only the alpha and image payload of the still WebP. Frames are
    # opaque over moving pixels and transparent over the static plate.
    assert x%2==y%2==0
    # The full frame replaces even transparent pixels when a loop restarts.
    flags = 2 if (w, h) == CANVAS else 0
    header=u24(x//2)+u24(y//2)+u24(w-1)+u24(h-1)+u24(1000//FPS)+bytes([flags])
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
    ext=b'\x12\0\0\0'+u24(W-1)+u24(CANVAS[1]-1)
    animation=bytearray(b'WEBP'+chunk(b'VP8X',ext)+chunk(b'ANIM',bytes(6)))
    inside=scene.animate[AREA]
    alpha=inside.astype('uint8')*255
    assert not scene.animate[:T].any() and not scene.animate[:,:L].any()
    for i in range(N):
        rgb=scene.render(i)
        rgba=np.dstack((rgb[AREA]*inside[:,:,None],alpha))
        patch=encode_image(Image.fromarray(rgba), quality=quality, method=6)
        if i==0:
            # Pass frame zero through the identical lossy codec once, then
            # reuse those decoded pixels. Never flash the still at the seam.
            full=Image.new('RGBA',CANVAS)
            full.paste(Image.fromarray(np.vstack((scene.base,scene.base[-STRIP:]))))
            full.paste(fox_sheet(), (0, FOX_TOP))
            layer=Image.open(BytesIO(patch)).convert('RGBA')
            full.paste(layer,(L,T),layer)
            # Keep the source sheet byte-exact even where alpha is zero.
            animation+=frame(0,0,*full.size,encode_image(full,lossless=True,quality=90,exact=True))
        else:
            animation+=frame(L,T,rgba.shape[1],rgba.shape[0],patch)
        if i%50==0:
            print(f'{i+1}/{N}, {len(animation):,} bytes, {perf_counter()-start:.1f}s',flush=True)
    stream=b'RIFF'+struct.pack('<I',len(animation))+animation
    if len(stream)>MAX_BYTES:
        print('Over portable size target, lowering WebP quality',len(stream),quality)
        assert quality>65
        return pack(scene,quality-2,target)
    tmp=target.with_suffix('.pending.webp')
    tmp.write_bytes(stream)
    with Image.open(tmp) as decoded:
        assert decoded.size==CANVAS and decoded.n_frames==N and decoded.info['loop']==0
        decoded.seek(N-1)
        assert np.array_equal(np.asarray(decoded.convert('RGB'))[H:FOX_TOP],scene.base[-STRIP:])
    tmp.replace(target)
    print(f'{target.name} | {len(stream):,} bytes | q{quality} | {FPS} fps | {N/FPS:.1f}s',flush=True)


if __name__=='__main__':
    pack(Scene(),86)
