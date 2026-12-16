"""Build a single-frame background and two CSS sprite sequences for T3."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
from PIL import Image
from time import perf_counter
from river import Scene, N, FPS, H, W
from wicks import ROOT

NAME = 'otaru-snowlight'
TARGET = ROOT / (NAME+'.webp')
# Keep the original still strip so the 888 fox crops stay at the same offsets.
# The upper 1024 rows now hold a complete, stationary canal.
STRIP = 512
FOX_TOP = H + STRIP
TILE, COLS, ROWS = 128, 12, 74
DENSITY = 2
IDLE_SKIP = 9000  # CSS pixels to move the absent fox past the light tiles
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
FOX_END = FOX_TOP + sum(ROW_HEIGHTS)
assert len(ROW_HEIGHTS) == ROWS and FOX_END == 8192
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


# Only the bottom 448 rows receive animated light. Each exposure has a
# four-pixel guard above and below it for subpixel background positioning.
COLUMNS, GUARD = 4, 4
TILE_W, TILE_H = W // COLUMNS, (H - T) // COLUMNS
STRIDE = TILE_H + 2 * GUARD
CANVAS = W, FOX_END + ((N + COLUMNS - 1) // COLUMNS) * STRIDE
assert CANVAS == (1536, 15752) and N == 250 and FPS == 25


def light_tile(sheet, i):
    row, col = divmod(i, COLUMNS)
    x, y = col * TILE_W, FOX_END + row * STRIDE + GUARD
    return sheet.crop((x, y, x + TILE_W, y + TILE_H))


def canal_frame(sheet, i):
    """Sample the same still and translucent light crop as the CSS."""
    frame = sheet.crop((0, 0, W, H)).convert('RGB')
    light = light_tile(sheet, i).resize((W, H - T), Image.Resampling.BILINEAR)
    frame.paste(light, (0, T), light)
    return frame


def pack(scene, target=TARGET):
    start = perf_counter()
    assert not scene.animate[:T].any() and not scene.animate[:, :L].any()
    inside = scene.animate[AREA]
    alpha = inside.astype('uint8') * 255
    with TemporaryDirectory(dir=target.parent, prefix='.snowlight-') as directory:
        stage = Path(directory)
        layout = dict(width=W, height=CANVAS[1], top=T, left=L, frames=N,
                      tileWidth=TILE_W, tileHeight=TILE_H, columns=COLUMNS,
                      stride=STRIDE, first=FOX_END + GUARD, bottom=H)
        (stage / 'layout.json').write_text(json.dumps(layout), encoding='utf8')
        plate = Image.new('RGBA', (W, FOX_END))
        plate.paste(Image.fromarray(np.vstack((scene.base, scene.base[-STRIP:]))))
        plate.paste(fox_sheet(), (0, FOX_TOP))
        (stage / 'still.rgba').write_bytes(plate.tobytes())
        for i in range(N):
            rgb = scene.render(i)[AREA]
            rgba = np.dstack((rgb * inside[:, :, None], alpha))
            # Keep the same exposure and compression as the original loop.
            Image.fromarray(rgba).save(stage / f'{i}.webp', quality=86, method=6)
            if (i + 1) % 50 == 0:
                print(f'{i+1}/{N} lights, {perf_counter()-start:.1f}s', flush=True)
        subprocess.run(['node', str(ROOT / 'pack.cjs'), directory], check=True)
        out = stage / 'atlas.webp'
        assert out.stat().st_size <= MAX_BYTES
        with Image.open(out) as image:
            assert image.n_frames == 1 and image.size == CANVAS
            assert image.crop((0, 0, W, FOX_END)).tobytes() == plate.tobytes()
        out.replace(target)
    print(f'{target.name} | {target.stat().st_size:,} bytes | {FPS} fps | {N/FPS:.1f}s')


if __name__ == '__main__':
    pack(Scene())
