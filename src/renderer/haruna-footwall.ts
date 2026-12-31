import { clamp01, lerp, SeededRng, smoothstep } from '../shared/math';
import type { transform } from './haruna-bank';
import { patch } from './haruna-ecotopes';
import type { Knot, StripMesh } from './haruna-sweep';

// One existing right-bank retaining run above Ikaho. All distances below
// are relative to the shoulder, in the original downhill survey direction.
export const lowerWall = (i: number, side: number) => side === 1 && i >= 2808 && i < 2833;

type Grade = Readonly<{ foot: number; top: number; wet: number }>;
type Corner = readonly [along: number, height: number];

// Cut the last course on the sloping underside of the cap. A change in
// wall height must not resize every stone underneath it.
function trim(corners: Corner[], ceiling: (z: number) => number) {
  const out: Corner[] = [];
  let [x, y] = corners[corners.length - 1]!;
  for (const [z, h] of corners) {
    const a = ceiling(x) - y;
    const b = ceiling(z) - h;
    if (a * b < 0) {
      const t = a / (a - b);
      out.push([lerp(x, z, t), lerp(y, h, t)]);
    }
    if (b >= 0) out.push([z, h]);
    x = z;
    y = h;
  }
  return out;
}

export function footwall(
  stone: StripMesh,
  seat: StripMesh,
  at: ReturnType<typeof transform>,
  i: number,
  a: Grade,
  b: Grade,
) {
  const rng = new SeededRng(41031 + i);
  const along = (z: number) => (i - 2808) * 3 + z;
  const foot = (z: number) => lerp(a.foot, b.foot, z / 3);
  const top = (z: number) => lerp(a.top, b.top, z / 3);
  const ceiling = (z: number) => top(z) - 0.115;
  // Interpolate the bank's own exposure. Break up the damp skirt near
  // the foot without inventing an outfall or a flow across the pavement.
  function damp(z: number, h: number) {
    const wet = lerp(a.wet, b.wet, z / 3);
    const streak = patch(along(z), h * 0.15, 0.64);
    return clamp01(wet * (1 + 0.48 * streak) + 0.22 * smoothstep(0.68, 0.04, h));
  }

  // The edge of Ditch in highland.py is at (+.064, +.021). The toe
  // falls to this edge. The last vertex is bankProfile's third return.
  function section(z: number, joint: boolean) {
    const t = top(z);
    const heel = foot(z) + 0.22 * t;
    const taper = clamp01(t / 0.22);
    const lip = t - 0.034 + (joint ? 0.048 : 0.066) * taper;
    const toe = -0.034 + 0.087 * taper;
    const under = t - 0.034 - 0.081 * taper;
    const knot = (r: number, h: number, value: number): Knot => [
      at(r, h, z),
      along(z) / 2.4,
      (h + r) / 2.4,
      value * (1 - 0.47 * damp(z, h)) * (joint ? 0.72 : 1),
    ];
    return [
      knot(0.064, 0.021, 0.68),
      knot(foot(z) - 0.19, toe - 0.015, 0.88),
      knot(foot(z) - 0.134, toe, 0.53),
      knot(foot(z) + 0.22 * toe - 0.068, toe, 0.39),
      knot(foot(z) + 0.22 * under - 0.068, under, 0.62),
      knot(heel - 0.151, under, 0.43),
      knot(heel - 0.151, lip - 0.022 * taper, 0.82),
      knot(heel - 0.133, lip, 1.04),
      knot(heel + 0.081, lip - 0.008, 0.83),
      knot(heel + 0.213, t - 0.048, 0.43),
    ];
  }
  const finishes = [
    0xa69e8c, 0x918973, 0x716e5e, 0x776f62, 0x685e50, 0xaaa899, 0xb2aa98, 0x958f7e, 0x706347,
  ];
  let prev = section(0, true);
  for (const z of [0.023, 0.75, 1.479, 1.5, 1.521, 2.25, 2.977, 3]) {
    const next = section(z, z === 1.5 || z === 3);
    finishes.forEach((color, j) =>
      seat.face(color, prev[j]!, prev[j + 1]!, next[j + 1]!, next[j]!),
    );
    prev = next;
  }

  // Alternating bed depths and skew joints follow the road grade. Dress
  // each block back into the continuous mortar above, even at cut ends.
  const colors = [0x99978c, 0xada693, 0x918e84, 0xaaa89f, 0x898980];
  const bed = (h: number, z: number) =>
    h + 0.043 * lerp(patch(along(0), h * 4, 1.1), patch(along(3), h * 4, 1.1), z / 3);
  let h = 0.014;
  for (const depth of [0.37, 0.26, 0.31, 0.34, 0.22, 0.32, 0.285, 0.24, 0.32, 0.3]) {
    if (h > Math.max(a.top, b.top)) break;
    let left = 0,
      upperLeft = 0;
    while (left < 3) {
      const end = left + rng.range(0.32, 0.74);
      const right = end > 2.75 ? 3 : end;
      const upperRight = right === 3 ? 3 : right + rng.range(-0.092, 0.092);
      const rim = trim(
        [
          [left, bed(h, left)],
          [right, bed(h, right)],
          [upperRight, bed(h + depth, upperRight)],
          [upperLeft, bed(h + depth, upperLeft)],
        ],
        ceiling,
      ).reverse();
      left = right;
      upperLeft = upperRight;
      if (rim.length < 3) continue;
      const mid = rim.reduce((s, p) => s + p[0], 0) / rim.length;
      const center = rim.reduce((s, p) => s + p[1], 0) / rim.length;
      const moss = damp(mid, center) > 0.58;
      const color = moss ? 0x818458 : colors[Math.floor(rng.next() * colors.length)]!;
      const relief = rng.range(0.088, 0.123);
      const light = rng.range(0.87, 1.13);
      const corner = (z: number, y: number, d: number, shade: number): Knot => [
        at(foot(z) + 0.22 * y - d, y, z),
        along(z) / 3.7,
        y / 3.1,
        shade * light * (1 - 0.51 * damp(z, y)),
      ];
      const base = rim.map(([z, y]) => corner(z, y, 0.056, 0.42));
      const face = rim.map(([z, y]) =>
        corner(
          lerp(z, mid, rng.range(0.045, 0.117)),
          lerp(y, center, rng.range(0.058, 0.159)),
          relief + rng.range(-0.008, 0.008),
          y > center ? 1 : 0.73,
        ),
      );
      stone.face(color, ...face);
      for (let j = 0; j < face.length; j++) {
        const k = (j + 1) % face.length;
        stone.face(color, face[k]!, face[j]!, base[j]!, base[k]!);
      }
    }
    h += depth;
  }
}
