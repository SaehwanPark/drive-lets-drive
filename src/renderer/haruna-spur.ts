import { clamp01, SeededRng } from '../shared/math';
import { MeshBatch } from './mesh-batch';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';

export function rim(x: number, z: number, y: number) {
  const blend = clamp01(
    Math.min((x - 727) / 58, (1280 - x) / 130, (z + 769) / 117, (-38 - z) / 109),
  );
  if (!blend) return y;
  const dx = x - 731;
  const line = 0.78 * Math.cos(z * 0.028 + x * 0.015) + 0.22 * Math.sin(z * 0.116 - x * 0.045);
  const distant =
    192 + 0.198 * dx + 23 * line + 17 * Math.cos(x * 0.036 - z * 0.022) + 8 * Math.sin(z * 0.048);
  return y + (distant - y) * blend;
}
export function gully(x: number, z: number, y: number) {
  const blend = clamp01(
    Math.min((x - 729) / 61, (1376 - x) / 185, (z + 768) / 153, (-28 - z) / 141),
  );
  if (!blend) return y;
  const river = -362 + 66 * Math.sin((x - 730) * 0.024);
  const stream = Math.abs(z - river) * 0.7 + (x - 762) * 0.34;
  const hum =
    0.64 * Math.sin(z * 0.029 + x * 0.022) +
    0.24 * Math.cos(z * 0.062 - x * 0.031) +
    0.12 * Math.sin(z * 0.13);
  return y + (176 + stream * 0.55 + hum * 18 - y) * blend * blend * (3 - 2 * blend);
}
export function crop(stands: ReturnType<typeof grove>) {
  for (const trees of Object.values(stands)) {
    for (let j = trees.length - 1; j >= 0; j--) {
      const [x, , z] = trees[j]!.center;
      if (x < 675 || x > 1130 || z < -721 || z > -83) continue;
      const inner = x < 890 && x > 673 + 0.26 * Math.abs(z + 389);
      if (
        inner ||
        (x < 1020 && (Math.sin(x * 0.032 - z * 0.041) > -0.45 || trees[j]!.size[1] > 19))
      )
        trees.splice(j, 1);
    }
  }
}

// Settlements lie on the opposite shoulder. Extend their foundations into
// the slope. Occupancy is fixed for both approaches and all clock stages.
export function terrace(field: ReturnType<typeof relief>) {
  const houses = new MeshBatch(),
    lit = new MeshBatch(),
    rng = new SeededRng(5274);
  for (let i = 0; i < 76; i++) {
    const z = -618 + 6 * i + rng.range(-3, 3);
    const x = 835 + 42 * Math.cos(z * 0.039) + 11 * (i % 4);
    const y = field.ground(x, z);
    if (!Number.isFinite(y)) continue;
    const floors = i % 12 === 1 ? 7 : i % 5 === 3 ? 4 : 2;
    const w = floors > 3 ? 9 : 5;
    const roof = y + 3.2 * floors;
    houses.box(i % 3 ? 0xa28e73 : 0xc7baa7, [9, roof - y + 14, 2 * w], [x, (y + roof - 14) / 2, z]);
    houses.box(i % 3 ? 0x494340 : 0x6c4a39, [10.5, 0.76, 2 * w + 1.46], [x, roof, z]);
    for (let f = 0; f < floors; f++) {
      const h = y + 1.8 + f * 3.2;
      houses.box(0x373c43, [0.6, 1.5, w * 1.82], [x - 4.58, h, z]);
      houses.box(0xaea296, [1.8, 0.25, w * 2.02], [x - 4.9, h - 1.27, z]);
      for (let u = 1; u < 2 * w - 1; u += 2.3) {
        if (rng.next() > 0.61) continue;
        lit.box(f % 4 ? 0xffd388 : 0xfff5dc, [0.13, 1.28, 1.49], [x - 4.93, h, z + u - w]);
      }
    }
  }
  return { houses, lit };
}
