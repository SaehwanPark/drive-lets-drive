import { ridgeCrowd, ridgeOffset } from '../shared/circuit/south-fields';
import type { Track } from '../shared/circuit/track';
import { edge } from '../shared/circuit/ribbon';
import { SeededRng, smoothstep, lerp } from '../shared/math';
import type { Venue } from './venue-kit';
import type { Build } from './south-pits';
import { verge } from './eifel';
import { offset } from './circuit-location';
import { woodland } from './circuit-grove';
import type { Point } from './mesh-batch';

const hedge = (i: number) => i >= 1387 && i < 1842;
const cut = (i: number) => i >= 256 && i < 315;
const upland = (i: number) => i >= 535 && i < 694;
export const replacement = (i: number) => hedge(i) || cut(i) || upland(i);
const fixtures = [
  [157, 1, 9.4, 'Enamel'],
  [163, 1, 9.9, 'Enamel'],
  [171, 1, 10.2, 'Enamel'],
  [603, -1, 2.16, 'Telephone'],
  [767, 1, 2.9, 'Telephone'],
  [1833, -1, 3.8, 'Pivot'],
  [1908, -1, 3.6, 'Pivot'],
  [2203, 1, 4.39, 'Pivot'],
  [2229, 1, 9.7, 'Enamel'],
  [2232, 1, 9.7, 'Enamel'],
  [2235, 1, 9.7, 'Enamel'],
] as const;

export function highlands(track: Track, village?: Venue) {
  const { points } = track;
  const spine = points.filter(
    (_, i) =>
      i % 3 === 0 && ((i >= 242 && i < 402) || (i >= 452 && i < 1064) || (i >= 1375 && i < 1845)),
  );
  const sites = fixtures.map(([i, side, back, name]) => {
    const p = points[i]!,
      r = edge(p, side * 4) + side * back;
    const [x, , z] = offset(p, r, 0);
    return { x, z, p, r, side, name };
  });
  // The archived Aschenschlag bend opens towards wire fences and a
  // broad field. Lift the rear edge into view above the roadside wire,
  // fading both the pasture and the clearing before Seifgen.
  const meadow = (s: number) => smoothstep(1727, 1890, s) * (1 - smoothstep(2159, 2325, s));
  function contour(x: number, z: number, y: number, d: number) {
    const base = village?.contour?.(x, z, y, d) ?? y;
    if (d <= 6.8 || d > 98 || z < 226 || (x < -1910 && z > 1380)) return base;
    let dist = 104 ** 2,
      near;
    for (const p of spine) {
      const u = (x - p.x) ** 2 + (z - p.z) ** 2;
      if (u < dist) {
        dist = u;
        near = p;
      }
    }
    if (!near || Math.sqrt(dist) > d + 14) return base;
    const sign = (x - near.x) * near.rx + (z - near.z) * near.rz < 0 ? -1 : 1;
    const s = near.s,
      lane = edge(near, sign * 4);
    const extent = (a: number, b: number) =>
      smoothstep(a, a + 87, s) * (1 - smoothstep(b - 83, b, s));
    const crest = extent(785, 1270);
    const pasture = extent(1480, 3335);
    const forest = extent(4460, 5860);
    const width = Math.min(1, crest + pasture + forest);
    const undulation = Math.cos(z * 0.073 + x * 0.031) + Math.cos(x * 0.04 - z * 0.062);
    const meadowSide = sign < 0 ? 0.53 + Math.sin(s * 0.037) : 4.35 + Math.cos(s * 0.019);
    const pastureRise = lerp(
      sign < 0 ? -7.14 : 1.7 + 4.51 * Math.sin(s * 0.013),
      meadowSide,
      meadow(s),
    );
    const fall =
      near.y +
      lane * near.bank -
      0.33 +
      undulation * 0.67 +
      smoothstep(3, 31, d) *
        (crest * (sign > 0 ? 6.1 : 9.81) +
          pasture * pastureRise +
          forest * (sign > 0 ? 7.85 : -4.18));
    return lerp(base, fall, width * smoothstep(6.8, 15, d) * (1 - smoothstep(46, 93, d)));
  }
  const open = points
    .filter((_, i) => i % 5 === 0 && i > 528 && i < 788)
    .map((p) => ({
      x: p.x - p.rx * (26 - 23 * meadow(p.s)),
      z: p.z - p.rz * (26 - 23 * meadow(p.s)),
      r: 42 + 79 * meadow(p.s) + 21 * Math.cos(p.s * 0.019) + 8 * Math.sin(p.s * 0.047),
    }));
  const ridges = ridgeCrowd.map((i) => points[i]!);
  const clear = (
    field: Field,
    stands: Parameters<NonNullable<Venue['landscape']>>[2],
    surveyed: boolean,
  ) => {
    for (const kind of woodland)
      stands[kind] = stands[kind].filter(({ center: [x, , z] }) => {
        if (sites.some((p) => (x - p.x) ** 2 + (z - p.z) ** 2 < 7.4 ** 2)) return false;
        if (z < 495 || z > 2220) return true;
        if (z < 967 && ridges.some((p) => (x - p.x) ** 2 + (z - p.z) ** 2 < 29.6 ** 2))
          return false;
        if (surveyed) return true;
        if (z < 1070 || x < -1310 || x > -250) return true;
        return !open.some((p) => (x - p.x) ** 2 + (z - p.z) ** 2 < p.r ** 2);
      });
    if (surveyed) return;
    const rng = new SeededRng(42168);
    for (let i = 531; i < 781; i += 7) {
      const p = points[i]!;
      const d = 46 + 14 * Math.cos(p.s * 0.013);
      const farm = meadow(p.s);
      if (farm > 0.19) {
        // Single trees in field corners interrupt the low boundary.
        for (let k = 0; k < 9; k++) {
          const [x, , z] = offset(p, 23 + 7.5 * Math.sin(p.s * 0.018) + k * 1.57, 0, 2.08 * k);
          const y = field.ground(x, z);
          if (!Number.isFinite(y) || field.closest(x, z).d < 12.6) continue;
          const w = 1.7 + 0.49 * Math.sin(z * 0.74);
          const tall = i % 5 === 0 && k === 5;
          stands[tall ? 'beech' : 'hazel'].push({
            center: [x, y, z],
            size: tall ? [4.6, 7.8, 4.1] : [w * 1.19, w * 0.76, w],
            color: tall ? 0x6f853d : 0x788642,
            yaw: Math.cos(0.69 * p.s + k),
          });
        }
      }
      for (let j = 0; j < 7; j++) {
        const [x, , z] = offset(p, -d + rng.range(-1.44, 1.87), 0, j * 2.54);
        const y = field.ground(x, z);
        if (!Number.isFinite(y) || field.closest(x, z).d < 13.5) continue;
        const w = rng.range(1.65, 3.53);
        stands.hazel.push({
          center: [x, y, z],
          size: [w, rng.range(1.6, 3.41), w * 1.26],
          color: i % 3 === 0 ? 0x6b713c : 0x667840,
          yaw: rng.range(0, 6.28),
        });
      }
    }
  };
  return { contour, sites, clear };
}

type Profile = ReturnType<typeof highlands>;
type Field = Parameters<NonNullable<Venue['landscape']>>[1];

export function hillsides(
  { points }: Track,
  { shell, glass }: Build,
  profile: Profile,
  field: Field,
  stands: Parameters<NonNullable<Venue['landscape']>>[2],
  surveyed = false,
) {
  const rng = new SeededRng(192706),
    leaves = new SeededRng(1934);
  for (let i = 256; i < 1842; i++) {
    if (!replacement(i) || (surveyed && hedge(i))) continue;
    const p = points[i]!,
      q = points[i + 1]!;
    for (const sign of [-1, 1]) {
      const at = verge(p, q, sign);
      const h = hedge(i) ? 1 + Math.cos(0.039 * p.s + sign) * 0.119 : 1;
      const tone = hedge(i) ? (Math.sin(i * 0.19 + sign) > 0.58 ? 0xdfbb89 : 0xe5eec7) : 0xffffff;
      if (hedge(i)) {
        // Keep the clipped core and vary the leaf tips along each side.
        // The shoots start just outside the old wall, clear of the runoff.
        for (let z = leaves.range(-0.07, 0.19); z < 3; z += leaves.range(0.42, 0.86)) {
          const height = leaves.range(0.89, 1.37) * h;
          const w = leaves.range(0.54, 0.95);
          const center = at(0.14 + w * 0.5, -0.128, z);
          const autumn = Math.sin((p.s + z) * 0.031 + sign) * 0.53 + Math.sin(i * 0.24) * 0.28;
          stands.hazel.push({
            center,
            size: [w, height, leaves.range(0.68, 1.18)],
            color: autumn > 0.54 ? 0x93713d : leaves.next() > 0.39 ? 0x6d813a : 0x858742,
            yaw: leaves.range(0, 6.28),
          });
        }
      }
      shell.add(
        hedge(i) ? 'Hornbeam' : 'Hurdle',
        (x, y, z) => at(0.089 + x, hedge(i) ? y * h * 0.91 : y, (z * 3) / 3.21),
        tone,
        rng.range(0.77, 1.019),
      );
    }
    if (!cut(i)) continue;
    const at = (x: number, y: number, z: number): Point => {
      const t = z / 3.21;
      const one = offset(p, ridgeOffset - 1.37 + x, 0),
        two = offset(q, ridgeOffset - 1.37 + x, 0);
      const u = lerp(one[0], two[0], t),
        v = lerp(one[2], two[2], t);
      return [u, field.ground(u, v) + y, v];
    };
    shell.add('Hurdle', at, 0xfff5df, 1.12);
  }
  for (const i of ridgeCrowd) {
    const p = points[i]!;
    for (let j = 0; j < 5; j++) {
      if (j !== 2 && rng.next() < 0.23) continue;
      const [x, , z] = offset(p, ridgeOffset + rng.range(-0.44, 0.94), 0, (j - 2) * 1.079);
      const y = field.ground(x, z) - 0.069,
        k = rng.range(0.88, 1.086);
      const yaw = Math.atan2(p.rz, p.rx) + rng.range(-0.32, 0.47),
        rx = k * Math.cos(yaw),
        rz = k * Math.sin(yaw);
      shell.add(
        (['Watcher', 'Photographer', 'Reader'] as const)[(i + j) % 3]!,
        (u, h, v) => [x + rz * u - rx * v, y + k * h, z - rx * u - rz * v],
        0xfff8ef,
        rng.range(0.73, 1.08),
      );
    }
  }
  for (const { p, x, z, side, name } of profile.sites) {
    const y = Math.max(field.ground(x, z) - 0.058, p.y - 0.47);
    const at = (u: number, h: number, v: number): Point => [
      x + side * u * p.rx + v * p.rz,
      y + h,
      z + side * u * p.rz - v * p.rx,
    ];
    shell.add(name, at);
    if (name === 'Telephone') glass.add('Pane', at);
  }
}
