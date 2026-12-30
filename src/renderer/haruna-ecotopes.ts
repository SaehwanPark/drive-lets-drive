import grid from '../data/generated/haruna-ecotopes.json';
import { clamp01, lerp, smoothstep } from '../shared/math';
import { basin } from './haruna-shoulders';

// Construction-time fields only. The same hillside is shared by both
// directions and by adjacent hairpins. Never query a driving snapshot.
const { step } = grid;
const key = (x: number, z: number) => x * 65536 + z;
const knots = new Map<number, number>();
for (const [x, z, ...data] of grid.rows)
  for (let i = 0; i < data.length; i++) knots.set(key(x! + i * step, z!), data[i]!);

// Fixed patches roughen the survey's boundaries. They cannot generate
// a valley, a path or any new slope, even outside the surveyed collar.
export function patch(x: number, z: number, size: number) {
  const u = x / size,
    v = z / size;
  const i = Math.floor(u),
    j = Math.floor(v);
  function value(a: number, b: number) {
    const n = Math.imul(a, 0x297a2d39) ^ Math.imul(b, 0x5b074f43) ^ 0x776a5931;
    const k = Math.imul(n ^ (n >>> 15), 0x45d9f3b);
    return (k ^ (k >>> 16)) / 2147483648;
  }
  const t = smoothstep(0, 1, u - i);
  const at = (r: number) => lerp(value(i, r), value(i + 1, r), t);
  return lerp(at(j), at(j + 1), smoothstep(0, 1, v - j));
}

export function exposure(x: number, z: number) {
  const a = step * Math.floor(x / step),
    b = step * Math.floor(z / step);
  const u = (x - a) / step,
    v = (z - b) / step;
  const A = knots.get(key(a, b)),
    B = knots.get(key(a + step, b));
  const C = knots.get(key(a, b + step)),
    D = knots.get(key(a + step, b + step));
  if (A === undefined || B === undefined || C === undefined || D === undefined) return;
  const component = (shift: number, mask: number) =>
    lerp(
      lerp((A >>> shift) & mask, (B >>> shift) & mask, u),
      lerp((C >>> shift) & mask, (D >>> shift) & mask, u),
      v,
    );
  return {
    altitude: 600 + 4 * component(0, 255),
    slope: 2 * component(8, 31),
    north: component(13, 31) / 15 - 1,
    relief: component(18, 127) / 63 - 1,
    runoff: component(25, 127) / 127,
  };
}

export function habitat(x: number, z: number) {
  const site = exposure(x, z);
  // Remote silhouettes use a neutral broadleaf mixture. Do not extend
  // a drainage axis across a void or out of the surveyed strip.
  const { altitude, slope, north, relief, runoff } = site ?? {
    altitude: 1000,
    slope: 20,
    north: 0,
    relief: 0,
    runoff: 0,
  };
  const grove = patch(x, z, 33),
    opening = patch(x, z, 11);
  const high = smoothstep(810, 1170, altitude);
  const cliff = smoothstep(31, 50, slope);
  const ridge = smoothstep(0.12, 0.89, relief);
  const hollow = smoothstep(-0.05, -0.91, relief);
  const wet = clamp01(
    0.18 + 0.59 * runoff + 0.24 * hollow + 0.129 * north - 0.19 * ridge - 0.1 * cliff,
  );
  const light = clamp01(0.54 - 0.27 * north + 0.19 * ridge - 0.15 * hollow + 0.14 * opening);
  const warmth = 0.63 * light + 0.26 * high + 0.17 * grove + 0.078 * opening - 0.29 * wet;
  // Cedar and cypress occur in plantations nearer the foot. Group them
  // on sheltered lower slopes, away from scree and waterlogged soil.
  const plantation = smoothstep(0.08, 0.69, grove + 0.26 * north - 0.21 * ridge);
  const cedar =
    (0.042 + plantation * (0.68 - 0.51 * high)) * (1 - 0.55 * cliff) * (1 - 0.73 * runoff);
  const cover = clamp01(
    0.55 + 0.22 * wet + 0.18 * grove + 0.16 * opening - 0.19 * ridge - 0.28 * cliff,
  );
  const height = 1 + 0.19 * wet - 0.13 * high - 0.27 * ridge - 0.31 * cliff + 0.12 * grove;
  return { wet, runoff, ridge, cliff, light, cedar, cover, height, warmth, opening };
}

// Inferred margins read along the down-run tangent from the aerial tiles.
// Entries hold metres along the road, NW and SE widths, and the SE trail.
// The maintained strip bends back into woodland before the high point.
const plateau = [
  [-115, 132, 156, 38],
  [0, 129, 151, 41],
  [125, 138, 167, 70],
  [186, 122, 148, 86],
  [308, 94, 132, 74],
  [443, 68, 124, 64],
  [580, 39, 101, 50],
  [680, 21, 73, 45],
  [795, 19, 48, 28],
  [895, 15, 37, 22],
  [1050, 13, 31, 32],
  [1240, 12, 18, 49],
  [1395, 8, 10, 68],
] as const;
export function boundary(along: number, column: 1 | 2 | 3) {
  const k = plateau.findIndex((p) => p[0] >= along);
  if (k <= 0) return plateau[k === 0 ? 0 : plateau.length - 1]![column];
  const a = plateau[k - 1]!,
    b = plateau[k]!;
  return lerp(a[column], b[column], (along - a[0]) / (b[0] - a[0]));
}

export function trail(along: number) {
  return boundary(along, 3) + 1.24 * patch(along, 0, 23) + 0.31 * patch(along, 9, 9);
}

export function grassland(x: number, z: number) {
  const { along, cross } = basin(x, z);
  const across = Math.abs(cross);
  const width = boundary(along, cross < 0 ? 1 : 2);
  const edge = across - width * (1 + 0.18 * patch(x, z, 41));
  const field = smoothstep(-180, -90, along) * smoothstep(1400, 1250, along);
  const path = along < -108 || along > 1010 ? Infinity : Math.abs(cross - trail(along));
  const open = field * smoothstep(12, -12, edge);
  return { open, path, edge, cross, along };
}

// Clearance is measured from the OUTER edge of the 1 m shoulder, including
// the other arm of a bend. A scuffed core, a clipped verge and a soft fringe.
export function regrowth(gap: number, path: number, mown: number) {
  const shoulder = smoothstep(0.44, 1.49 + 2.63 * mown, gap);
  const foot = smoothstep(0.67, 1.97, path);
  const height = (0.085 + 0.915 * shoulder) * foot;
  const density = smoothstep(0.36, 1.16 + 1.21 * mown, gap) * smoothstep(0.51, 1.52, path);
  return { height, density };
}
