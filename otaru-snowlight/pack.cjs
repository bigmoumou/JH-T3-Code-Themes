// Build-time only. Keep the full-resolution brushwork in a stationary plate.
// CSS indexes the light differences without restarting an animated image.
const fs = require('node:fs');
const path = require('node:path');
const sharp = require('sharp');
const file = name => path.join(process.argv[2], name);
const {width, height, top, bottom, left, frames, columns,
       first, stride, tileWidth, tileHeight} = JSON.parse(fs.readFileSync(file('layout.json')));
const raw = (width, height) => ({raw: {width, height, channels: 4}});

function downsample(pixels) {
  return sharp(pixels, raw(width, bottom - top))
    .resize(tileWidth, tileHeight, {fit: 'fill', kernel: 'lanczos3'})
    .raw().toBuffer();
}

// Solve F = S + a(C - S) for an overlay C on the still S. Use the smallest
// opacity on an eight-step scale that keeps each colour channel in gamut.
// This preserves detail behind the ripples and compresses faint changes well.
function encodeLight(box, still) {
  for (let k = 0; k < box.length; k += 4) {
    if (!box[k + 3]) continue;
    let a = 1 / 8;
    for (let j = k; j < k + 3; j++) {
      const delta = box[j] - still[j];
      const range = delta < 0 ? still[j] : 255 - still[j];
      a = Math.max(a, Math.abs(delta) / Math.max(1, range));
    }
    a = Math.min(1, Math.ceil(a * 8) / 8);
    const step = Math.round(1 / a);
    for (let j = k; j < k + 3; j++) {
      const value = still[j] + (box[j] - still[j]) / a;
      box[j] = Math.min(255, Math.max(0, Math.round(value / step) * step));
    }
    box[k + 3] = Math.round(a * box[k + 3]);
  }
}

async function pack() {
  const atlas = Buffer.alloc(width * height * 4);
  fs.readFileSync(file('still.rgba')).copy(atlas);
  const layer = Buffer.alloc(width * (bottom - top) * 4);
  const rowBytes = (width - left) * 4;
  let still;
  for (let i = 0; i < frames; i++) {
    const patch = await sharp(file(i + '.webp')).ensureAlpha().raw().toBuffer();
    if (patch.length !== rowBytes * (bottom - top)) throw Error('Unexpected light crop');
    for (let y = 0; y < bottom - top; y++) {
      patch.copy(layer, (y * width + left) * 4, y * rowBytes, (y + 1) * rowBytes);
    }
    if (!still) {
      // The water and candle masks are constant over all exposures.
      const base = Buffer.from(atlas.subarray(top * width * 4, bottom * width * 4));
      for (let j = 3; j < base.length; j += 4) base[j] = layer[j];
      still = await downsample(base);
    }
    const tile = await downsample(layer);
    encodeLight(tile, still);
    const x = (i % columns) * tileWidth;
    const y = first + Math.floor(i / columns) * stride;
    for (let j = 0; j < tileHeight; j++) {
      tile.copy(atlas, ((y + j) * width + x) * 4, j * tileWidth * 4, (j + 1) * tileWidth * 4);
    }
  }
  await sharp(atlas, raw(width, height))
    .webp({lossless: true, quality: 90, effort: 3, exact: true})
    .toFile(file('atlas.webp'));
}

pack().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
