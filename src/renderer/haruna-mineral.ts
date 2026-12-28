import * as T from 'three';
import { SeededRng, clamp01, lerp, smoothstep } from '../shared/math';
import { mulch } from './haruna-humus';
import type { Disposable } from './mesh-batch';

// Tileable, smooth octaves in physical axes. A long narrow field of seepage
// under the coping uses the same sampler as the aggregate, with a different
// aspect and seed. These are generated surface properties, never photos.
export function noise(rng: SeededRng, width: number, height: number, nx: number, ny = nx) {
  const field = Float32Array.from({ length: nx * ny }, () => rng.next());
  const out = new Float32Array(width * height);
  for (let y = 0; y < height; y++) {
    const v = (y * ny) / height,
      j = Math.floor(v);
    const t = smoothstep(0, 1, v - j);
    const a = j * nx,
      b = ((j + 1) % ny) * nx;
    for (let x = 0; x < width; x++) {
      const u = (x * nx) / width,
        i = Math.floor(u),
        k = (i + 1) % nx;
      const p = smoothstep(0, 1, u - i);
      out[x + y * width] = lerp(
        lerp(field[a + i]!, field[a + k]!, p),
        lerp(field[b + i]!, field[b + k]!, p),
        t,
      );
    }
  }
  return out;
}

export function repeating(bytes: Uint8Array<ArrayBuffer>, w: number, h: number) {
  const map = new T.DataTexture(bytes, w, h);
  map.wrapS = map.wrapT = T.RepeatWrapping;
  map.minFilter = T.LinearMipmapLinearFilter;
  map.magFilter = T.LinearFilter;
  map.anisotropy = 8;
  map.generateMipmaps = true;
  map.needsUpdate = true;
  return map;
}

export function mineral(
  resources: Disposable[],
  type: 'paint' | 'soil' | 'face' | 'bark' | 'grit',
) {
  const paint = type === 'paint',
    bark = type === 'bark';
  const w = 1024,
    h = type === 'paint' ? 512 : 1024;
  const rng = new SeededRng(bark ? 1074 : paint ? 819 : 659);
  const cloud = noise(rng, w, h, bark ? 24 : 5, 6);
  const chip = noise(rng, w, h, bark ? 92 : 36, bark ? 13 : 35);
  const grain = noise(rng, w, h, bark ? 285 : 151, bark ? 61 : 156);
  const drip = noise(rng, w, h, 129, 8);
  const p = new Uint8ClampedArray(w * h * 4);
  if (type === 'grit') {
    // Exposed concrete and grit have no vertical run-off direction.
    const cracks = noise(rng, w, h, 54);
    const speck = noise(rng, w, h, 383);
    for (let i = 0; i < w * h; i++) {
      const salt = rng.next() - 0.5;
      const chip = cracks[i]!;
      const pit = smoothstep(0.71, 0.94, speck[i]! + 0.19 * salt);
      const stain = smoothstep(0.42, 0.91, 0.44 * cloud[i]! + 0.31 * grain[i]! + 0.25 * chip);
      const f =
        0.773 +
        0.22 * (chip - 0.5) +
        0.26 * (speck[i]! - 0.5) +
        0.337 * salt -
        0.42 * pit -
        0.236 * stain;
      p[4 * i] = 255 * f;
      p[4 * i + 1] = 255 * (f + 0.044 * stain);
      p[4 * i + 2] = 255 * (f - 0.103 * stain);
      p[4 * i + 3] = 255;
    }
    const map = repeating(new Uint8Array(p.buffer), w, h);
    resources.push(map);
    return map;
  }
  for (let i = 0; i < w * h; i++) {
    const u = chip[i]!,
      v = grain[i]!,
      a = cloud[i]!,
      b = drip[i]!;
    const fleck = rng.next() + rng.next() - 1;
    const pore = smoothstep(0.68, 0.91, v + fleck * 0.114);
    const stain = smoothstep(0.47, 0.8, 0.59 * b + 0.24 * a + 0.17 * u);
    const moss =
      type === 'face'
        ? smoothstep(0.52, 0.82, 0.51 * a + 0.18 * b + 0.24 * u + 0.13 * v + 0.04 * fleck)
        : 0;
    const scratch = smoothstep(0.22, 0.54, Math.abs(b - 0.5) + fleck * 0.22);
    const valley = bark ? smoothstep(0.104, 0.016, Math.abs(u + 0.29 * b - 0.53)) * 0.47 : 0;
    const f = paint
      ? 0.947 + 0.058 * fleck - 0.21 * stain - 0.055 * scratch - 0.046 * pore
      : 0.765 +
        (a - 0.5) * 0.37 +
        (u - 0.5) * 0.36 +
        (v - 0.5) * 0.39 +
        fleck * 0.3 -
        pore * 0.29 -
        stain * (type === 'soil' ? 0.05 : 0.27) -
        valley;
    const green = moss * 0.78;
    p[i * 4] = 255 * lerp(f, 0.18, green);
    p[i * 4 + 1] = 255 * lerp(f - 0.045 * stain, 0.32 + 0.12 * v, green);
    p[i * 4 + 2] = 255 * lerp(f - 0.12 * stain, 0.055, green);
    p[i * 4 + 3] = 255 * clamp01(0.71 + 0.17 * v - 0.18 * stain);
  }
  if (type === 'soil') mulch(p, w, h);
  const map = repeating(new Uint8Array(p.buffer), w, h);
  resources.push(map);
  return map;
}
