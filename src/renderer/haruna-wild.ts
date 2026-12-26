import { SeededRng } from '../shared/math';
import { MeshBatch, type Point } from './mesh-batch';
import type { grove } from './circuit-grove';

// A continuous watershed with pockets of wet undergrowth.
export function gully(x: number, z: number) {
  const centre = -410 + 54 * Math.sin((x - 784) * 0.027);
  const delta = Math.abs(centre - z);
  const high = 0.5 + 0.5 * Math.sin(0.014 * x + 0.03 * z);
  const ridge =
    Math.sin(z * 0.044 + x * 0.013) * 6.4 +
    4.9 * Math.sin(z * 0.026 + x * 0.065) +
    2 * Math.sin(0.09 * z + 0.12 * x);
  return (
    173 + Math.pow((x - 726) / 620, 1.3) * 152 + Math.min(1, delta / 192) * (62 + high * 51) + ridge
  );
}

export function groveFloor(
  stands: ReturnType<typeof grove>,
  height: (x: number, z: number) => number,
) {
  const rng = new SeededRng(2668),
    lights = new MeshBatch(),
    houses = new MeshBatch();
  for (let p = 0; p < 190; p++) {
    const x = rng.range(752, 1280),
      z = rng.range(-654, -98);
    const wet = (Math.cos(z * 0.093 - x * 0.057) + Math.cos(x * 0.036 + z * 0.033)) * 0.25 + 0.5;
    for (let k = 0; k < 33; k++) {
      const px = x + rng.range(-21, 21),
        pz = z + rng.range(-17, 17);
      if (px < 765 || pz < -672) continue;
      const y = height(px, pz);
      const steep = Math.abs(y - height(px - 4, pz + 3)) > 3.7;
      const h = (steep ? rng.range(4.2, 8.6) : rng.range(7.6, 17.8)) * (0.64 + 0.41 * wet),
        w = h * 0.78;
      const tint = steep ? 0x9a9860 : wet < 0.22 ? 0xc18d44 : wet < 0.54 ? 0x69754d : 0x48695e;
      stands[steep || wet < 0.25 ? 'beech' : 'fir'].push({
        center: [px, y - 2.1, pz],
        size: [w, h, w],
        yaw: rng.range(0, 6.28),
        color: tint,
      });
    }
  }
  for (let i = 0; i < 58; i++) {
    const z = -640 + i * 8;
    const x = 918 + Math.sin(0.031 * z) * 41 + rng.range(-5, 5);
    if (i % 11 > 7 || (z > -344 && z < -288)) continue;
    const y = height(x, z) + rng.range(3, 6);
    houses.box(0x928671, [7, 11, 8], [x, y - 5.5, z]);
    for (const side of [-1, 1]) {
      const a = (k: number, t: number): Point => [x + t * side, y + 1.96 - 0.44 * t, z + k];
      houses.quad(0x45494c, a(-5, 0), a(5, 0), a(5, 4.7), a(-5, 4.7));
    }
    for (let j = 0; j < 5; j++) {
      lights.box(
        rng.next() > 0.22 ? 0xffcb8f : 0xe6e6d6,
        [0.1, 0.91, 0.91],
        [x - 3.57, y - 1.6, z - 3 + j * 1.54],
      );
    }
  }
  return { houses, lights };
}
