import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';
import { SeededRng, clamp01 } from '../shared/math';

type Field = ReturnType<typeof relief>;
type Trees = ReturnType<typeof grove>;
export function meadow(field: Field, stands: Trees) {
  const rng = new SeededRng(2270);
  for (let z = -532; z < -217; z += 2.2) {
    for (let x = 678; x < 744; x += 2.05) {
      const u = x + rng.range(-1.1, 1.1),
        v = z + rng.range(-1.1, 1.1);
      const y = field.ground(u, v),
        d = field.closest(u, v).d;
      if (!Number.isFinite(y) || d < 6.4 || y < 194) continue;
      const band =
        0.5 * Math.cos(u * 0.24 + v * 0.17) +
        0.25 * Math.sin(u * 0.12 - v * 0.153) +
        0.25 * Math.sin(v * 0.68);
      if (rng.next() > 0.64 + 0.37 * band) continue;
      const outer = clamp01((Math.abs(v + 389) - 21 + band * 11) / 45);
      const height = rng.range(0.88, 2.64) * (0.87 + outer * 0.57 + band * 0.34);
      const width = rng.range(2.24, 4.34);
      const rock = rng.next() < (band < -0.38 ? 0.37 : 0.041);
      const kind = rock ? 'scree' : band > 0.31 ? 'hazel' : 'bracken';
      const dx = (field.ground(u + 1, v) - field.ground(u - 1, v)) / 2;
      const dz = (field.ground(u, v + 1) - field.ground(u, v - 1)) / 2;
      if (!Number.isFinite(dx + dz)) continue;
      const tint = rock ? 0x948775 : band > 0.66 ? 0xc09936 : band < -0.11 ? 0x9b9147 : 0x637e32;
      stands[kind].push({
        center: [u, y - 0.18, v],
        size: [width, height, width],
        color: tint,
        grade: [dx, dz],
        yaw: rng.range(0, 6.28),
      });
    }
  }
}
