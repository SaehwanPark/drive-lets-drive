import type { Point } from './mesh-batch';
import { StripMesh, type Knot } from './haruna-sweep';
import { SeededRng } from '../shared/math';

function tip(p: Point, a: number, r: number, h: number): Point {
  return [p[0] + Math.cos(a) * r, p[1] + h, p[2] + Math.sin(a) * r];
}
const knot = (p: Point, c: number): Knot => [p, 0, 0, c];

// A folded, curling blade. The central vein stays a little brighter
// than the two faces. Spent blades lose their green and their lift.
function shoot(
  brush: StripMesh,
  p: Point,
  a: number,
  length: number,
  height: number,
  drop: number,
  width: number,
  tint: number,
  strength: number,
  grass = false,
) {
  const skew = 0.38 * Math.sin(a * 7);
  const level = (t: number) => height * t - drop * t * t;
  const edge = (t: number) => {
    const mid = tip(p, a + skew * (1 - t), length * t * (grass ? 0.33 + 0.67 * t : 1), level(t));
    const r =
      width *
      (grass ? 0.81 + 0.36 * t : Math.sin(Math.PI * t ** 0.84) * 0.91 + 0.087) *
      (t >= 1 ? 0.012 : 1);
    const u = (0.94 + 0.35 * t) * strength * (grass ? 0.23 + 0.88 * t : 0.53 + 0.48 * t);
    const q = a + Math.PI * 0.5 + skew * (1 - t * 2);
    return [
      knot(tip(mid, q, -r, -r * (0.37 + skew)), u * 0.86),
      knot(mid, u * 1.07),
      knot(tip(mid, q, r, -r * (0.37 - skew)), u * 0.65),
    ] as const;
  };
  let last = edge(0);
  for (let k = 1; k <= 4; k++) {
    const next = edge(k / 4);
    brush.face(tint, last[0], last[1], next[1], next[0]);
    brush.face(tint, last[1], last[2], next[2], next[1]);
    last = next;
  }
}

function tuft(brush: StripMesh, rng: SeededRng, straw: boolean) {
  const n = straw ? 57 : 65;
  for (let j = 0; j < n; j++) {
    const a = j * 2.401 + rng.range(-0.34, 0.34);
    const spent = rng.next() < (straw ? 0.48 : 0.16);
    const p = tip([0, -0.064, 0], a, rng.range(0.004, 0.136), 0);
    const spread = rng.range(0.053, spent ? 0.407 : 0.327);
    const rise = rng.range(0.19, 0.61) - spread * 0.15;
    const dip = spent ? 0.82 * rise : rng.range(0.087, 0.48) * rise + spread * 0.217;
    const tint = spent
      ? j % 2
        ? 0xa67c44
        : 0xba9e68
      : [0x9c9b4e, 0x7b9149, 0x858238, 0x6c8143][j % 4]!;
    shoot(
      brush,
      p,
      a,
      spread,
      rise,
      dip,
      rng.range(0.0034, 0.0086),
      tint,
      rng.range(0.53, 1.26),
      true,
    );
  }
  if (straw) {
    const spikes = 1 + Math.floor(4 * rng.next());
    for (let i = 0; i < spikes; i++) {
      const a = i * 2.41 + rng.range(-0.63, 0.51),
        r = rng.range(0.072, 0.256),
        h = rng.range(0.47, 0.71);
      const q: Point = [0, -0.016, 0];
      const p = tip(q, a, r, h);
      brush.strand([q, tip(q, a, r * 0.32, h * 0.6), p], 0.0029, 0x948438, 3);
      for (let j = 0; j < 13; j++) {
        const e = tip(p, a, 0.0038 * j, j * 0.008);
        const b = a + j * 2.47;
        const l = tip(e, b, 0.012 + 0.017 * (1 - j / 13), 0.016);
        const m = tip(l, b, 0.004, 0.018);
        brush.face(
          0xd0b477,
          knot(e, 0.77),
          knot(tip(l, b + 1.57, 0.005, 0), 1),
          knot(m, 1.15),
          knot(tip(l, b - 1.57, 0.004, 0), 1),
        );
      }
    }
  }
}

function fern(brush: StripMesh, rng: SeededRng) {
  for (let j = 0; j < 9; j++) {
    const a = j * 2.43 + rng.range(-0.34, 0.34);
    const span = rng.range(0.29, 0.624);
    const h = rng.range(0.84, 1.22) - span * 0.16;
    const fall = span * 0.84 + h * 0.224;
    const value = rng.range(0.61, 1.13);
    const tint = j % 3 ? 0x71933f : 0x809747;
    function stem(t: number) {
      return tip([0, -0.033, 0], a, t * span * (0.53 + 0.47 * t), h * t - fall * t * t);
    }
    brush.strand(
      [stem(0), stem(0.2), stem(0.36), stem(0.58), stem(0.79), stem(1)],
      0.0037,
      0x788043,
      3,
    );
    for (let i = 0; i < 13; i++) {
      const t = 0.16 + 0.063 * i;
      const p = stem(t);
      const s = 0.136 * Math.sin(Math.PI * (t - 0.063) ** 0.687) + 0.033;
      for (const sign of [1, -1]) {
        const b = a + sign * (1.33 - t * 0.61);
        const mid = tip(p, b, s * 0.52, 0.047);
        const point = tip(p, b, s, 0.035 - i * 0.0036);
        const w = (1.25 - t * 0.64) * 0.018;
        const u = value * (0.37 + 0.65 * t);
        const l = tip(mid, b + 1.57, w, -0.016);
        const r = tip(mid, b - 1.57, w, -0.007);
        brush.face(tint, knot(p, u * 0.53), knot(l, u * 0.74), knot(point, u * 1.17), knot(mid, u));
        brush.face(tint, knot(p, u * 0.52), knot(mid, u), knot(point, u * 1.17), knot(r, u * 0.91));
      }
    }
  }
}

function bamboo(brush: StripMesh, rng: SeededRng) {
  for (let k = 0; k < 7; k++) {
    const a = k * 2.395 + rng.range(-0.42, 0.42);
    const h = rng.range(0.49, 1.19),
      reach = rng.range(0.156, 0.467);
    const root = tip([0, -0.08, 0], a, rng.range(0, 0.061), 0);
    const stem = (u: number) => tip(root, a + 0.13 * u, u * reach, h * u);
    brush.strand([root, stem(0.35), stem(0.72), stem(1)], 0.0059, 0x76672f, 4);
    for (let b = 0; b < 3; b++) {
      const t = 0.56 + 0.205 * b;
      const mid = stem(t);
      const v = a + (b % 2 ? -1 : 1) * rng.range(0.47, 1.26);
      const end = tip(mid, v, 0.092, 0.09);
      brush.strand([mid, end], 0.0036, 0x918f45, 3);
      const tint = [0x859950, 0x477435, 0x778e38, 0x72873b][(k + b) % 4]!;
      for (let j = 0; j < 6; j++) {
        const p = j % 2 ? end : mid;
        const angle = v + 1.271 * (j / 2.5 - 1);
        const l = rng.range(0.167, 0.333);
        shoot(
          brush,
          p,
          angle,
          l,
          rng.range(0.047, 0.29),
          l * rng.range(0.46, 1.056),
          l * 0.124,
          tint,
          (0.42 + b * 0.32) * rng.range(0.68, 1.1),
        );
      }
    }
  }
}

export const plants = ['sedge', 'straw', 'fern', 'bamboo'] as const;
export type Herb = (typeof plants)[number];
export function herb(kind: Herb, seed: number) {
  const brush = new StripMesh();
  const rng = new SeededRng(seed);
  if (kind === 'bamboo') bamboo(brush, rng);
  else if (kind === 'fern') fern(brush, rng);
  else tuft(brush, rng, kind === 'straw');
  // The volume of a clump, including the back of a curved leaf, receives
  // the skylight. Retain the split down the middle of each blade.
  const geo = brush.geometry();
  const n = geo.getAttribute('normal');
  for (let j = 0; j < n.count; j++) {
    const y = 0.42 + 0.66 * Math.abs(n.getY(j));
    const x = n.getX(j),
      z = n.getZ(j);
    const w = 1 / Math.hypot(x, y, z);
    n.setXYZ(j, w * x, w * y, w * z);
  }
  return geo;
}
