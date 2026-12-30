import type { Track } from '../shared/circuit/track';
import { SeededRng } from '../shared/math';
import { offset } from './circuit-location';
import type { Survey } from './eifel-grid';
import { adenau } from './north-ground';
import { northSite } from './ahr-lands';
import type { Field, Local } from './ahr-paths';
import type { grove } from './circuit-grove';

type Put = (
  name: 'Fence' | 'AhrHedge' | 'Coppice' | 'AhrBloom' | 'Reed',
  at: Local,
  tint?: number,
  k?: number,
) => void;
export type Home = readonly ['Haus', number, number, number, number, number, number];

// Beyond the public road, separate settlement at Döttingen. Use the returns
// and aerial as a guide to height and spacing, not as a cadastral survey.
export function roofs(track: Track, survey: Survey): Home[] {
  const result: Home[] = [];
  for (const [i, d, a] of [
    [5858, 108, 0.48],
    [5864, 89, 0.73],
    [5864, 110, 0.61],
    [5882, 89, 1.75],
    [5888, 108, 1.8],
    [5894, 130, 0.41],
    [5900, 89, 1.67],
    [5906, 70, 0.51],
    [5912, 108, 0.73],
    [5924, 130, 0.61],
    [5948, 89, 0.44],
  ] as const) {
    const [x, , z] = offset(track.points[i]!, -d, 0);
    const q = survey.sample(x, z);
    if (!q || q.height < 2.8 || q.height > 13) continue;
    const k = Math.min(1.12, Math.max(0.81, q.height / 8.65));
    const tone = [0xcecec1, 0xc9c5ba, 0xe3c596, 0xbebbc1];
    result.push(['Haus', x, q.y + 0.276, z, a, k, tone[result.length % 4]!]);
  }
  return result;
}

function garden(field: Field, put: Put) {
  for (const [j, [kind, x, , z, angle, k]] of adenau.entries()) {
    const rx = Math.cos(angle),
      rz = -Math.sin(angle);
    for (const side of [-1, 1]) {
      const d = side * k * (kind === 'Inn' ? 8.32 : 6.13);
      for (let n = -2; n <= 2; n++) {
        if ((n === 0 && side > 0) || ((j + n + 1) * 11) % 8 === 0) continue;
        const t = (n + 0.5 * (j % 2)) * 2.42;
        const a = x + d * rx + t * rz,
          b = z + d * rz - t * rx;
        if (field.closest(a, b).d < 6.8) continue;
        const occupied = adenau.some(([key, u, , v, theta, size], i) => {
          if (i === j) return false;
          const dx = a - u,
            dz = b - v,
            r = Math.cos(theta),
            s = -Math.sin(theta);
          return (
            Math.abs(dx * r + dz * s) < (key === 'Inn' ? 8 : 5) * size + 1.8 &&
            Math.abs(dx * s - dz * r) < (key === 'Inn' ? 11 : 6) * size + 1.8
          );
        });
        if (occupied) continue;
        const at: Local = (u, h, v) => {
          const X = a + side * (rx * u + rz * v),
            Z = b + side * (rz * u - rx * v);
          return [X, field.ground(X, Z) + h - 0.065, Z];
        };
        put('Fence', at);
        put('AhrHedge', at, j % 2 ? 0xb0d3bd : 0xe2deb1, 1.42);
      }
    }
  }
}

export function scrub(
  track: Track,
  field: Field,
  survey: Survey,
  stands: ReturnType<typeof grove>,
  put: Put,
) {
  garden(field, put);
  const rng = new SeededRng(11723);
  for (let i = 41; i < track.points.length - 41; i += 3) {
    // Existing bridge abutments, lay-bys, terraces and dedicated plantings
    // keep their local planting limits.
    if (
      (i > 1190 && i < 1550) ||
      (i > 2244 && i < 2290) ||
      (i > 2410 && i < 2550) ||
      (i > 3624 && i < 3867) ||
      (i > 4422 && i < 4516) ||
      (i > 4610 && i < 4667) ||
      (i > 5969 && i < 6042) ||
      Math.abs(i - 6168) < 11
    )
      continue;
    const p = track.points[i]!;
    for (const s of [-1, 1]) {
      const radius = rng.range(16.62, 27.41);
      const [x, , z] = offset(p, s * radius, 0);
      const d = field.closest(x, z).d;
      const q = survey.sample(x, z);
      if (!q || d < 6.39 || !northSite(track, x, z, q)) continue;
      const y = field.ground(x, z);
      const dx = (field.ground(x + 1, z) - field.ground(x - 1, z)) * 0.5;
      const dz = (field.ground(x, z + 1) - field.ground(x, z - 1)) * 0.5;
      const steep = Math.hypot(dx, dz);
      const yaw = rng.range(0, 6.283),
        rx = Math.cos(yaw),
        rz = Math.sin(yaw);
      const size = rng.range(0.645, 1.214);
      const at: Local = (a, h, b) => {
        const u = (a * rx + b * rz) * size,
          v = (a * rz - b * rx) * size;
        return [x + u, y + h * size + (u * dx + v * dz) * 0.41, z + v];
      };
      const open = q.cover < 0.09;
      const light = 0.83 + 0.24 * Math.cos(0.085 * p.s) + 0.15 * dz;
      if (!open && q.cover < 0.76 && q.height > 3 && steep < 0.37 && rng.next() < 0.46) {
        put('Coppice', at);
        put('AhrBloom', at, q.wet > 0.16 ? 0xa8d1ad : 0xe3dca9, 1.42 * light);
      } else if (!open && steep > 0.4 && q.wet < 0.12 && rng.next() < 0.65) {
        const height = Math.min(1.19, 0.36 + steep * 0.84);
        stands.scree.push({
          center: [x, y - 0.31 * height, z],
          size: [2.35 * size, height, 2.76 * size],
          yaw,
          color: 0x918572,
          grade: [dx, dz],
        });
      } else if (q.wet > 0.13 || (!open && rng.next() < 0.29)) {
        stands.bracken.push({
          center: [x, y - 0.09, z],
          size: [2.4 * size, 0.76 * size, 2.34 * size],
          yaw,
          color: q.wet > 0.26 ? 0x70914c : 0xa7a761,
          grade: [dx, dz],
        });
      } else if (open && rng.next() < 0.27 && steep < 0.38) put('Reed', at, 0xffffff, light);
    }
  }
}
