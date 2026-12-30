import { crossings, visitors, watchPosts } from '../shared/circuit/north-sectors';
import type { Track } from '../shared/circuit/track';
import { lerp, smoothstep } from '../shared/math';
import { woodland } from './circuit-grove';
import type { Venue } from './venue-kit';

// Circuit metres. Rooflines and spacing are reconstructed, not surveyed
// property boundaries. Allow the low saddle between the two rows to show.
export const adenau = [
  ['Inn', 198, 12.4, -4548, 1.1, 1, 0xfff8ef],
  ['Haus', 174, 13.3, -4540, 1.4, 0.93, 0xe1ecee],
  ['Haus', 150, 15.4, -4550, 1.37, 1.03, 0xf9dfce],
  ['Haus', 183, 13.4, -4572, 0.45, 1.08, 0xd2d8cd],
  ['Haus', 224, 11.6, -4579, 0.38, 1.05, 0xefe5d6],
  ['Inn', 242, 10.5, -4614, 0.09, 0.96, 0xd8e0ea],
  ['Haus', 241, 11.2, -4640, 0.17, 0.97, 0xc7cfcf],
  ['Haus', 219, 11.8, -4621, 0.48, 1.06, 0xf3e6ce],
  ['Haus', 282, 11.3, -4562, -2.66, 1.06, 0xfff4da],
  ['Haus', 287, 10.7, -4582, -2.94, 0.97, 0xb8c6d2],
  ['Haus', 309, 10.1, -4598, -2.95, 1.09, 0xffeee0],
  ['Inn', 301, 11.4, -4631, -3.08, 0.93, 0xe2e1de],
  ['Haus', 326, 13.8, -4654, 2.1, 1.01, 0xece0d7],
  ['Haus', 212, 16, -4482, 4.37, 1, 0xddd3ca],
] as const;

// Local profiles through different parts of the lap: index, length on
// either side, left/right rise over the track shoulder, cut or meadow.
const folds = [
  [269, 236, 7, 2],
  [427, 164, -6, 6],
  [660, 202, 2, -6],
  [931, 258, -8, -4],
  [1147, 137, 3, 2],
  [1612, 142, -4, 1],
  [1844, 205, -11, 11],
  [1975, 254, -9, 14],
  [2140, 183, -7, 9],
  [2280, 204, 10, 7],
  [2563, 142, 9, -5],
  [2736, 202, -8, 14],
  [3041, 376, 15, -6],
  [3297, 290, 5, 12],
  [3496, 210, -4, 13],
  [3860, 163, 5, 8],
  [4190, 241, 11, -5],
  [4465, 226, 6, 3],
  [4654, 185, -2, 5],
  [4854, 182, -3, -6],
  [4995, 202, 12, -5],
  [5299, 135, 7, 5],
  [5405, 186, 9, -1],
  [5686, 383, -6, 6],
  [6007, 442, -5, 2],
  [6275, 106, 4, 7],
] as const;

export function northGround(track: Track, old: Venue | undefined, valley?: Venue['contour']) {
  const P = track.points;
  const sites = Array.from(visitors(track));
  const pockets = [
    ...sites.map(({ x, z, camp }) => ({ x, z, r: camp ? 25 : 15 })),
    ...adenau.map(([, x, , z]) => ({ x, z, r: 23 })),
    ...crossings.map(([i]) => ({ ...P[i]!, r: 25 })),
    ...[...watchPosts, 923, 3688, 5354].map((i) => ({ ...P[i]!, r: 17 })),
  ];
  // Inspect only the nearby part of each winding hillside, including
  // around switchbacks. Do not extend a tangent plane across another road.
  const cells = new Map<number, number[]>();
  const key = (x: number, z: number) => Math.floor(x / 96) * 1024 + Math.floor(z / 96);
  const profile = new Map<number, readonly [number, number]>();
  for (const [center, length, left, right] of folds) {
    const stop = P[center]!.s;
    for (let i = center - Math.ceil(length / 3); i <= center + Math.ceil(length / 3); i += 3) {
      const p = P[i]!;
      const w = 1 - smoothstep(length * 0.48, length, Math.abs(p.s - stop));
      if (!w) continue;
      profile.set(i, [left * w, right * w]);
      for (let u = -96; u <= 96; u += 96)
        for (let v = -96; v <= 96; v += 96) {
          const k = key(p.x + u, p.z + v);
          const list = cells.get(k);
          if (list) list.push(i);
          else cells.set(k, [i]);
        }
    }
  }
  const contour: NonNullable<Venue['contour']> = (x, z, raw, d) => {
    let y = old?.contour?.(x, z, raw, d) ?? raw;
    if (d < 5.6) return y;
    const candidates = cells.get(key(x, z));
    if (!valley && candidates && d < 80) {
      let closest = -1,
        dist = (d + 14) ** 2;
      for (const i of candidates) {
        const p = P[i]!;
        const delta = (x - p.x) ** 2 + (z - p.z) ** 2;
        if (delta < dist) {
          closest = i;
          dist = delta;
        }
      }
      if (closest >= 0) {
        const p = P[closest]!,
          side = (x - p.x) * p.rx + (z - p.z) * p.rz;
        const rise = profile.get(closest)![Number(side > 0)]!;
        const w = smoothstep(6, 29, d) * (1 - smoothstep(46, 84, d));
        const rough =
          0.81 + 0.22 * Math.cos(z * 0.031 + x * 0.017) + 0.13 * Math.sin(x * 0.079 - z * 0.092);
        y += rise * w * rough;
      }
    }
    // The restored crossings and level foundations follow the new earth,
    // never the asphalt. Retain the legacy hills if the survey is unavailable.
    if (valley) y = valley(x, z, y, d);
    for (const [i, , half] of crossings) {
      const p = P[i]!,
        dx = x - p.x,
        dz = z - p.z;
      const a = Math.abs(dx * p.rz - dz * p.rx),
        r = Math.abs(dx * p.rx + dz * p.rz);
      if (a > half + 23 || r > 67) continue;
      const w =
        smoothstep(5.6, 9, d) * (1 - smoothstep(half, half + 19, a)) * (1 - smoothstep(27, 67, r));
      y = lerp(y, p.y + (i === 1242 ? 7.61 : 8.08), w);
    }
    if (x > 110 && x < 358 && z < -4450 && z > -4690) {
      for (const [kind, u, h, v] of adenau) {
        const r = Math.hypot(u - x, v - z),
          pad = kind === 'Haus' ? 8 : 12;
        if (r < pad + 7)
          y = lerp(y, h - 0.22, smoothstep(6, 11, d) * (1 - smoothstep(pad, pad + 7, r)));
      }
    }
    return y;
  };
  const clear = (
    _course: Track,
    field: Parameters<NonNullable<Venue['landscape']>>[1],
    stands: Parameters<NonNullable<Venue['landscape']>>[2],
  ) => {
    for (const kind of woodland) {
      const near =
        kind === 'spruce' || kind === 'birch' || kind === 'hazel' ? old?.crowns?.[kind] : undefined;
      stands[kind] = stands[kind].filter((tree) => {
        const [x, , z] = tree.center;
        const radius = tree.size[0] * 0.36;
        for (const a of pockets) {
          if (
            Math.abs(x - a.x) < a.r + radius &&
            (x - a.x) ** 2 + (z - a.z) ** 2 < (a.r + radius) ** 2
          )
            return false;
        }
        if (!near || !cells.has(key(x, z))) return true;
        const h = tree.size[1];
        const band = Math.sin(x * 0.026 - z * 0.073) + Math.cos(z * 0.036 + x * 0.047);
        if (band < 1.45 || field.closest(x, z).d < 0.31 * h + 2.3) return true;
        // The detailed canopy has its own green pigments. A green-on-green
        // multiplier crushes side light along the descending shoulder.
        near.push(valley ? { ...tree, color: kind === 'spruce' ? 0xd9e7e5 : 0xebe5cf } : tree);
        return false;
      });
    }
  };
  return { contour, clear };
}
