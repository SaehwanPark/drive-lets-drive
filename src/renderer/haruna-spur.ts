import { clamp01, SeededRng, smoothstep } from '../shared/math';
import { MeshBatch, type Point } from './mesh-batch';
import type { grove } from './circuit-grove';

const fall = (x: number, c: number, r: number) => Math.exp(-(((x - c) / r) ** 2));

// A notched spur, wooded saddle and a higher broken ridgeline farther east.
// The previous lattice is lowered only beyond the surveyed shelf.
export function rim(x: number, z: number) {
  const near =
    fall(x, 852 + 33 * Math.cos(0.018 * z), 67) *
    (59 - 35 * fall(z, -398, 85) + 26 * Math.cos(z * 0.019 + 1.7));
  const saddle =
    fall(x, 991 + 44 * Math.sin(0.023 * z), 81) *
    (92 + 12 * Math.sin(z * 0.04) + 24 * Math.sin(0.013 * z));
  const high =
    fall(x, 1202 - 53 * Math.cos(0.013 * z), 111) *
    (167 + 35 * Math.sin(z * 0.022) + 24 * Math.cos(z * 0.039));
  const forest =
    3.3 * Math.sin(0.077 * z + 0.062 * x) +
    1.7 * Math.cos(0.142 * z - 0.094 * x) +
    0.8 * Math.cos(0.211 * z + 0.35 * x);
  return 165 + near + saddle + high + forest;
}

export function larch(
  stands: ReturnType<typeof grove>,
  height: (x: number, z: number, prior?: boolean) => number,
) {
  const lights = new MeshBatch(),
    houses = new MeshBatch(),
    rng = new SeededRng(992);
  for (let x = 775; x < 1260; x += 7) {
    for (let z = -673; z < -96; z += 6) {
      const px = x + rng.range(-2.8, 2.8),
        pz = z + rng.range(-2.6, 2.6);
      const y = height(px, pz);
      const density =
        0.47 * Math.sin(0.062 * x + 0.051 * z) + 0.38 * Math.cos(z * 0.037 + x * 0.012);
      // Consume the old seed sequence outside the replanted ravine.
      if (height(px, pz, true) < 199 || rng.next() > 0.68 + density) continue;
      const h = rng.range(5, 11.7) + 2 * density;
      const tint = density > 0.62 ? 0x798667 : density < -0.04 ? 0x9a8a5d : 0x61796c;
      const fir = rng.next() > 0.59;
      const w = h * (fir ? 0.81 : 1.15);
      stands[fir ? 'fir' : 'beech'].push({
        center: [px, y - h * (fir ? 0.19 : 0.29), pz],
        size: [w, h, w],
        yaw: rng.range(0, 6.28),
        color: tint,
      });
    }
  }
  for (let j = 0; j < 176; j++) {
    const z = -624 + j * 2.75,
      x = 928 + 24 * Math.sin(0.026 * z) + rng.range(-26, 34);
    const y = height(x, z);
    if (
      j % 9 === 0 ||
      y > 256 ||
      Math.hypot(height(x + 2, z) - height(x - 2, z), height(x, z + 2) - height(x, z - 2)) > 1.56
    )
      continue;
    const beam: Point = [x, y + 4.9, z];
    houses.box(0x534a3d, [3.1, 9.2, 3.7], [x, y, z]);
    houses.box(0x41464b, [4.3, 0.58, 4.5], beam);
    for (let k = 0; k < 3; k++) {
      const tint = rng.next() < 0.31 ? 0xffaf53 : 0xffe1a9;
      lights.box(
        tint,
        [0.1, rng.range(0.34, 0.85), 0.61],
        [x - 1.59, y + 3.5, z - 1.15 + k * 1.13],
      );
    }
  }
  return { houses, lights };
}

export function buried(x: number, z: number, y: number) {
  const edge = clamp01(Math.min((x - 729) / 31, (1470 - x) / 102, (z + 767) / 68, (-19 - z) / 76));
  // The measured valley now dips below the former 127 m return.
  // Drop only the concealed backing here, away from both road arms.
  const valley = smoothstep(0, 32, Math.min(x - 782, 1090 - x, z + 733, -294 - z));
  return y + (127 - 51 * valley - y) * edge;
}
