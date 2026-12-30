import type { relief } from './circuit-relief';
import { SeededRng, smoothstep, lerp } from '../shared/math';
import { edge } from '../shared/circuit/ribbon';
import type { Track } from '../shared/circuit/track';
import { woodland, type grove } from './circuit-grove';
import { offset } from './circuit-location';

export const vergeFrom = 1092,
  vergeTo = 1332;
export const historicVerge = (i: number) => i >= vergeFrom && i < vergeTo;

// The plotted houses stand on the *outside* of the final right turn.
// Ground-floor elevations are reconstructed metres in the circuit datum.
export const farmsteads = [
  ['Farm', -2104, 14.72, 1765, 2.85, 0.96, 0xf2eadb],
  ['Barn', -2124, 15.22, 1761, 3.37, 0.94, 0xdad4c6],
  ['Farm', -2143, 14.61, 1742, 2.04, 1.07, 0xe5dbbb],
  ['Farm', -2173, 13.11, 1727, 2.3, 0.92, 0xd6bc97],
  ['Barn', -2192, 13.37, 1711, 1.02, 1.1, 0xeadecb],
  ['Farm', -2214, 13.13, 1712, 1.47, 1.08, 0xe6eee9],
  ['Farm', -2193, 14.44, 1756, 3.67, 0.85, 0xccc5a4],
  ['Barn', -2178, 14.64, 1775, 2.09, 0.88, 0xf1eed3],
  ['Farm', -2136, 18.52, 1820, 0.66, 0.91, 0xf9e8cd],
  ['Farm', -2223, 13.16, 1673, 1.38, 1, 0xe4c9b2],
] as const;

export function farmland(x: number, z: number) {
  const u = (x + 2159) / 202,
    v = (z - 1714) / 191;
  return u * u + v * v;
}
export function clearFields(stands: ReturnType<typeof grove>) {
  for (const kind of woodland)
    stands[kind] = stands[kind].filter((p) => {
      const [x, , z] = p.center;
      if (x > -1950 || x < -2390 || z > 1938 || z < 1400) return true;
      const cover = farmland(x, z);
      if (z < 1660 && z > 1430 && x < -1980 && x > -2170 && Math.abs(x + 0.71 * z + 975) < 42)
        return false;
      if (cover > 1.15) return true;
      if (kind === 'bracken') return cover > 0.69;
      if (cover < 0.55) return false;
      const boundary = Math.sin(0.067 * z + 0.023 * x) + Math.cos(0.036 * x - 0.023 * z);
      return boundary > 1.13 && cover > 0.71;
    });
}

export const villageBounds = (x: number, z: number) =>
  x >= -2380 && x <= -1920 && z >= 1390 && z <= 1940;

export function villageProfile({ points }: Track) {
  const spine = points.slice(1072, 1365);
  const post = points[1310]!;
  const [hx, , hz] = offset(post, -16.4, 0);
  return (x: number, z: number, y: number, d: number) => {
    if (d < 5.8 || !villageBounds(x, z)) return y;
    let nearest = spine[0]!,
      r2 = Infinity;
    for (const p of spine) {
      const q = (x - p.x) ** 2 + (z - p.z) ** 2;
      if (q < r2) {
        r2 = q;
        nearest = p;
      }
    }
    const a = nearest;
    const left = (x - a.x) * a.rx + (z - a.z) * a.rz < 0;
    const wall = edge(a, left ? -4 : 4);
    const distance = Math.max(0, Math.sqrt(r2) - Math.abs(wall));
    const coverage = smoothstep(3500, 3660, a.s) * (1 - smoothstep(4216, 4340, a.s));
    const blend = smoothstep(5.8, 12, d) * (1 - smoothstep(96, 168, distance)) * coverage;
    const lip = a.y + wall * a.bank;
    const platform = left ? smoothstep(3870, 3905, a.s) * (1 - smoothstep(3980, 4000, a.s)) : 0;
    const hillside =
      lip -
      0.39 +
      Math.min(distance, 28) * (left ? 0.081 : 0.022) +
      Math.sin(x * 0.061 + z * 0.085) * 0.49 +
      platform * 1.68;
    const pasture =
      12.01 +
      (z - 1670) * 0.023 +
      Math.sin(0.051 * x + 0.021 * z) * 1.36 +
      Math.cos(z * 0.084) * 0.68;
    const bank = lerp(hillside, pasture, smoothstep(13, 46, distance));
    let elevation = lerp(y, bank, blend);
    for (const [name, px, py, pz, , scale] of farmsteads) {
      const radius = (name === 'Barn' ? 10.5 : 8.4) * scale;
      const f =
        smoothstep(6.3, 12, d) * (1 - smoothstep(radius, radius + 9, Math.hypot(x - px, z - pz)));
      elevation = lerp(elevation, py, f);
    }
    return lerp(
      elevation,
      post.y - 0.21,
      smoothstep(5.8, 9, d) * (1 - smoothstep(6.8, 14, Math.hypot(x - hx, z - hz))),
    );
  };
}

// Uneven rows behind the plaster houses and compact orchard crowns
// between the two plots. Keep the wires, porch and roofs unobstructed.
export function plantOrchards(field: ReturnType<typeof relief>, stands: ReturnType<typeof grove>) {
  const rng = new SeededRng(514);
  for (let j = 0; j < 5; j++)
    for (let i = 0; i < 21; i++) {
      if (rng.next() < 0.33) continue;
      const x = -2252 + 9.18 * i + rng.range(-3.2, 2.5);
      const z =
        (j < 2 ? 1796 + j * 11.5 : 1694 + (j - 2) * 18.16) +
        0.132 * (x + 2212) +
        rng.range(-3.8, 3.8);
      const y = field.ground(x, z);
      if (!Number.isFinite(y) || field.closest(x, z).d < 22) continue;
      if (
        farmsteads.some(
          ([name, b, , c, , k]) => Math.hypot(b - x, c - z) < (name === 'Farm' ? 11.8 : 14) * k,
        )
      )
        continue;
      const h = rng.range(4.61, 9.16);
      const width = h * rng.range(0.67, 0.94);
      stands.beech.push({
        center: [x, y - 0.39, z],
        size: [width, h, width],
        color: rng.next() < 0.4 ? 0x91a657 : 0x778b53,
        yaw: rng.next() * 6.28,
      });
    }
}
