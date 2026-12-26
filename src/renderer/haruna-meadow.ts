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

export function bluff(x: number, z: number, y: number) {
  const v =
    clamp01((x - 675) / 44) *
    clamp01((746 - x) / 13) *
    clamp01((z + 600) / 86) *
    clamp01((-159 - z) / 111);
  const hollow = clamp01((Math.abs(z + 398) - 19) / 52);
  const shelf = 2.5 * Math.sin(x * 0.105 - z * 0.123) + 1.9 * Math.cos(x * 0.32 + z * 0.126);
  return y - v * hollow * (12 - shelf * 1.6);
}

export function stand(field: Field, trees: Trees) {
  const rng = new SeededRng(723);
  for (let j = 0; j < 890; j++) {
    const x = rng.range(684, 740),
      z = rng.range(-525, -259);
    if (Math.abs(z + 398) < 25 + 10 * Math.cos(x * 0.147)) continue;
    const y = field.ground(x, z),
      d = field.closest(x, z).d;
    if (d < 7.5 || !Number.isFinite(y)) continue;
    const shadow = Math.sin(x * 0.089 + z * 0.23) * 0.6 + Math.cos(z * 0.121) * 0.4;
    const tall = rng.next() < 0.19 + shadow * 0.14;
    const h = rng.range(6.32, 12.44) * (tall ? 1 : 0.46),
      w = h * (tall ? 0.73 : 1.41);
    const tint = shadow > 0.46 ? 0xe09844 : shadow < -0.47 ? 0x5d7349 : 0x739044;
    trees[tall ? 'beech' : 'scree'].push({
      center: [x, y - (tall ? 1.4 : 0.86), z],
      size: [w, h, w],
      color: tall ? tint : 0x737263,
      yaw: rng.range(0, 6.28),
    });
  }
}
