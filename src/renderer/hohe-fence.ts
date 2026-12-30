import { smoothstep, lerp, SeededRng } from '../shared/math';
import { ridgeCrowd, ridgeOffset } from '../shared/circuit/south-fields';
import type { Track } from '../shared/circuit/track';
import { offset } from './circuit-location';
import { verge } from './eifel';
import type { relief } from './circuit-relief';
import type { Point } from './mesh-batch';
import type { Earthwork, Plot } from './eifel-inlay';

export type Field = ReturnType<typeof relief>;
export type Local = (x: number, y: number, z: number) => Point;
export const parts = [
  'Stool',
  'Renewal',
  'HoheLeaf',
  'HoheBud',
  'SplitPost',
  'Tension',
  'Yarrow',
  'Bent',
  'FiveBar',
  'Hinges',
  'Hayloft',
  'Ironwork',
  'Windrow',
] as const;
export type Give = (
  key: (typeof parts)[number],
  at: Local,
  tint?: number,
  brightness?: number,
) => void;

export function join(a: Plot, b: Plot, span: number, field: Field): Local {
  const [x, z] = a,
    [u, v] = b;
  const r = Math.hypot(u - x, v - z);
  const ax = (v - z) / r,
    az = (x - u) / r;
  const h = field.ground(x, z),
    k = field.ground(u, v);
  return (w, y, t) => [
    lerp(x, u, t / span) + w * ax,
    y + lerp(h, k, t / span),
    lerp(z, v, t / span) + w * az,
  ];
}

export function along(field: Field, track: Track, give: Give, bed: Earthwork) {
  const leaf = new SeededRng(57926);
  for (let i = 1387; i < 1842; i++) {
    const p = track.points[i]!,
      q = track.points[i + 1]!;
    for (const side of [-1, 1]) {
      const vergeAt = verge(p, q, side);
      const reverse = leaf.next() < 0.47;
      const autumn = Math.cos(p.s * 0.014 + side * 1.22) + 0.47 * Math.sin(p.s * 0.071 + side);
      const renew = leaf.next() < 0.49 + autumn * 0.19;
      const clipped = (x: number, y: number, z: number): Point => {
        const t = reverse ? 3 - z : z;
        const h =
          0.966 + Math.cos(0.027 * (p.s + t) + side) * 0.115 + 0.046 * Math.sin(0.14 * (p.s + t));
        // The lowest leaf tip can overhang its stem. Keep the entire
        // hedge outside the original wall, including the mitred ends.
        return vergeAt(0.174 + Math.max(-0.118, x), y * h, t);
      };
      give(renew ? 'Renewal' : 'Stool', clipped, 0xffffff, leaf.range(0.831, 1.138));
      give(
        renew ? 'HoheBud' : 'HoheLeaf',
        clipped,
        autumn > 0.75 ? 0xfad796 : 0xebf3d8,
        leaf.range(0.831, 1.124),
      );
    }
  }

  // The inner fence and outer line of spectators are already in the
  // course. Wear broadens near the rail and narrows between the groups.
  const shore = (i: number, d: number): Plot => {
    const [x, , z] = offset(track.points[i]!, d, 0);
    return [x, z];
  };
  const wear = (i: number) => {
    const n = Math.min(...ridgeCrowd.map((k) => Math.abs(i - k)));
    const width = 1.38 * (1 - smoothstep(0, 3.1, n));
    const t = ridgeOffset + 0.67 + Math.sin(i * 0.29) * 0.43;
    return [shore(i, t - 0.46 - width * 0.66), shore(i, t + 0.44 + width * 0.52)] as const;
  };
  for (let i = 257; i < 314; i++) {
    const [a, b] = wear(i),
      [c, d] = wear(i + 1);
    bed.quad(a, b, d, c, i % 6 === 1 ? 0x9c855e : 0x938159);
  }
  for (const [start, end, side, back] of [
    [542, 583, 1, 26],
    [632, 671, 1, 39],
    [802, 845, 1, 24],
    [1018, 1052, 1, 24],
    [1096, 1129, 1, 24],
    [1411, 1444, -1, 22],
    [1493, 1512, -1, 24],
  ] as const) {
    const path = (i: number) => shore(i, side * (back + Math.cos(i * 0.162) * 2.74));
    for (let i = start; i < end; i++) {
      const a = path(i),
        b = path(i + 1);
      if (field.closest(...a).d < 10 || field.closest(...b).d < 10) continue;
      const frame = join(a, b, 3.5, field);
      give('SplitPost', frame, 0xffffff, leaf.range(0.83, 1.17));
      give('Tension', frame);
      if (i === end - 1 || field.closest(...path(i + 2)).d < 10)
        give('SplitPost', join(b, a, 3.5, field));
    }
  }
}

export function clumps(field: Field, track: Track, give: Give) {
  const rng = new SeededRng(6833);
  const plant = (i: number, d: number, t: number, rough: boolean, h: number) => {
    const [x, , z] = offset(track.points[i]!, d, 0, t);
    const c = Math.cos(i * 1.913 + t),
      s = Math.sin(i * 1.913 + t);
    const w = rng.range(0.66, 1.61);
    give(
      rough ? 'Yarrow' : 'Bent',
      (u, y, v) => {
        const a = x + w * (u * c - v * s),
          b = z + w * (u * s + v * c);
        return [a, field.ground(a, b) + y * h, b];
      },
      0xffffff,
      rng.range(0.71, 1.17),
    );
  };
  for (let i = 256; i < 1842; i++) {
    if (i < 315) {
      for (let j = 0; j < 7; j++) {
        const outer = j > 3;
        const d = outer ? rng.range(24, 28) : rng.range(15, 19);
        plant(i, d, rng.range(0, 3.21), true, rng.range(0.78, 1.48));
      }
      continue;
    }
    if (i < 452 || (i >= 1177 && i < 1387)) continue;
    const up = i >= 1387;
    const edge = up ? Math.cos(0.186 * i) > 0.36 : Math.sin(0.173 * i) < -0.56;
    if (!edge && rng.next() > 0.17) continue;
    const side = rng.next() < 0.62 ? 1 : -1;
    const mowed = !up && side === 1;
    for (let j = 0; j < 5; j++) {
      const d = rng.range(13, up ? 16.2 : 24.3);
      const rough = !mowed || d > 19.5;
      plant(i, side * d, rng.range(0.12, 3.04), rough, rng.range(0.76, 1.43));
    }
  }
}
