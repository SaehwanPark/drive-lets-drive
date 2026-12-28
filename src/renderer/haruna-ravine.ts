import { Color } from 'three';
import { elevation } from './haruna-contours';
import { lerp, SeededRng, smoothstep } from '../shared/math';
import type { grove } from './circuit-grove';

// Join the detailed road mesh to the D15 valley floor. The two
// tributaries on the compressed ridge beyond the tile are inferred.
function extent(x: number, z: number) {
  const valley = smoothstep(0, 38, Math.min(x - 800, 1288 - x, z + 714, -326 - z));
  const south = smoothstep(0, 46, Math.min(x - 994, 1288 - x, z + 318, -90 - z));
  return Math.max(valley, south);
}

function channel(x: number, z: number) {
  const bend = 9 * Math.sin((x - 935) * 0.044);
  const fork = Math.max(0, x - 946);
  const main = z + 545 - bend + 0.32 * fork;
  const arm = z + 545 - bend - 0.56 * fork;
  return Math.max(
    smoothstep(32, 0, Math.abs(main)),
    smoothstep(19, 0, Math.abs(arm)) * smoothstep(0, 55, fork),
  );
}

// A lower, broken shoulder below the inferred southern summit, beyond
// D15. Keep the cleft between the two spurs open from the approach.
function shoulder(x: number, z: number) {
  if (z <= -318) return 0;
  const spine = 1056 + 0.41 * (z + 223) + 11 * Math.sin(0.066 * z);
  const rise = 71 - 13 * Math.cos(0.08 * z) + 6 * Math.sin(0.17 * z);
  return rise * Math.exp(-(((x - spine) / 74) ** 2));
}

export function ravineHeight(x: number, z: number, y: number) {
  const weight = extent(x, z);
  if (!weight) return y;
  // Never interpolate across a tile edge. The east skirt starts one
  // cell inside the last measured column, then recedes into the ridge.
  const survey = smoothstep(0, 36, Math.min(z + 704, -312 - z)) * smoothstep(1080, 988, x);
  const valley = survey ? elevation(Math.min(x, 988), z) : y;
  const rib = Math.sin(0.126 * z + 0.051 * x + 1.4 * Math.sin(0.077 * x));
  const scree = Math.sin(0.33 * x - 0.29 * z) * Math.cos(0.48 * z + 0.17 * x);
  const ridge = y + shoulder(x, z) + 4.6 * rib + 2.3 * scree - 15 * channel(x, z);
  return lerp(y, lerp(ridge, valley, survey), weight);
}

// Retire the two crossed planes inside the new stands. Seed separately
// so no change in cover can move a house, a roadside stem or a reflector.
export function plantRavine(
  stands: ReturnType<typeof grove>,
  ground: (x: number, z: number) => number,
) {
  for (const kind of ['fir', 'beech'] as const) {
    stands[kind] = stands[kind].filter(({ center: [x, , z] }) => extent(x, z) < 0.5);
  }
  plant(800, -714, -326, 332981);
  plant(994, -318, -90, 1907);

  function plant(west: number, north: number, south: number, seed: number) {
    const rng = new SeededRng(seed);
    const tint = new Color();
    const cedar = new Color(0x395951),
      oak = new Color(0x738544);
    for (let i = west; i < 1288; i += 4.7) {
      for (let j = north; j < south; j += 4.7) {
        const x = i + rng.range(-2.1, 2.1),
          z = j + rng.range(-2.1, 2.1);
        const y = ground(x, z);
        if (y < 90 || rng.next() > extent(x, z)) continue;
        const dx = (ground(x + 3, z) - ground(x - 3, z)) / 6;
        const dz = (ground(x, z + 3) - ground(x, z - 3)) / 6;
        const slope = Math.hypot(dx, dz);
        const gully = channel(x, z);
        const exposed = smoothstep(0.84, 1.67, slope);
        if (rng.next() < 0.037 + exposed * 0.38) continue;
        const cluster = Math.sin(0.058 * x - 0.11 * z) + 0.52 * Math.cos(0.17 * x + 0.072 * z);
        const needle = rng.next() < 0.46 + 0.27 * cluster + 0.31 * gully;
        const height = rng.range(7.4, 14.6) * (1.08 + 0.19 * gully - 0.21 * exposed);
        const spread = height * (needle ? 1.24 : 1.57);
        const light = rng.range(0.78, 1.13) * (1 - 0.34 * gully - 0.19 * Math.tanh(dx - dz));
        tint
          .copy(cedar)
          .lerp(oak, needle ? rng.range(0, 0.26) : rng.range(0.46, 1))
          .multiplyScalar(light);
        stands[needle ? 'spruce' : 'birch'].push({
          center: [x, y - 0.38, z],
          size: [spread, height * (needle ? 1.22 : 1), spread * rng.range(0.73, 1.13)],
          yaw: rng.range(0, Math.PI * 2),
          color: tint.getHex(),
        });
      }
    }
  }
}
