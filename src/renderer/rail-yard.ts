import * as T from 'three';
import { MeshBasicNodeMaterial } from 'three/webgpu';
import { attribute } from 'three/tsl';
import type { Night } from './shop-glass';
import { MeshBatch, type Point, type Disposable } from './mesh-batch';
import { SeededRng } from '../shared/math';

// The folded northeast corner opens out towards the roof. Each floor
// shares the mullions above and below, including across the sloping face.
function tower(x: number, stone: MeshBatch, lights: MeshBatch) {
  const rng = new SeededRng(3041);
  const ring = (t: number) =>
    [
      [x - 17.5, -87.5],
      [x, -87.5],
      [x, -143 + 22 * t],
      [x - 2 - 15 * t, -147],
      [x - 17.5, -147],
    ] as const;
  const glass = [0x52768d, 0x416b85, 0x82a9b9, 0x315977];
  const bays = [6, 17, 7, 2];
  const y0 = 8.7;
  stone.box(0x514d49, [17.5, y0, 59.5], [x - 8.75, y0 / 2, -117.25]);
  for (let floor = 0; floor < 29; floor++) {
    const low = ring(floor / 29);
    const high = ring((floor + 1) / 29);
    for (const [face, n] of bays.entries()) {
      const at = (s: number, t: number): Point => {
        const [a, b] = low[face]!,
          [c, d] = low[face + 1]!;
        const [e, f] = high[face]!,
          [g, h] = high[face + 1]!;
        const mix = (u: number, v: number, r: number) => u + (v - u) * r;
        return [
          mix(mix(a, c, s), mix(e, g, s), t),
          y0 + (floor + t) * 3.45,
          mix(mix(b, d, s), mix(f, h, s), t),
        ];
      };
      const band = (b: MeshBatch, color: number, s: number, u: number, t: number, v: number) =>
        b.quad(color, at(s, t), at(u, t), at(u, v), at(s, v));
      band(stone, 0x2e4659, 0, 1, 0, 0.086);
      for (let j = 0; j < n; j++) {
        const on = rng.next();
        const s = j / n,
          u = (j + 0.97) / n;
        const ink = on < 0.32 ? 0x385f74 : glass[face]!;
        band(stone, ink, s, u, 0.086, 1);
        if (on > 0.896)
          band(lights, on > 0.96 ? 0xf8cb96 : 0xcee3e4, s + 0.03 / n, u - 0.03 / n, 0.15, 0.78);
        band(stone, 0x384b57, u, (j + 1) / n, 0.086, 1);
      }
    }
  }
}

function garage(x: number, stone: MeshBatch, lights: MeshBatch) {
  for (const [z, length, floors] of [
    [-192, 82, 5],
    [139, 142, 4],
  ] as const) {
    const slab = 3.49;
    const w = length / 9;
    stone.box(0x292e36, [12, floors * slab, length], [x - 8, (floors * slab) / 2, z]);
    for (let i = 0; i <= floors; i++) {
      const y = i * slab;
      stone.box(0xa29e94, [15, 0.875, length], [x - 7.5, y + 0.4375, z]);
      if (i === floors) break;
      for (let j = 0; j < 9; j++) {
        const at = z - length / 2 + (j + 0.5) * w;
        stone.box(0x5d544e, [1.84, 2.9, 1.13], [x - 0.84, y + 2.061, at]);
        lights.box(0xfbdcb6, [0.16, 0.152, 2.34], [x - 1.55, y + 3.18, at + w * 0.26]);
      }
    }
    for (const end of [-1, 1])
      stone.box(
        0x877264,
        [13, slab * floors + 2, 3],
        [x - 6, (slab * floors) / 2 + 1, z + end * (length / 2 - 1.5)],
      );
  }
}

function trestle(x: number, steel: MeshBatch, lights: MeshBatch) {
  const length = 23.7;
  const rust = 0x7e4836,
    beam = 0x363e41;
  for (let i = -23; i <= 14; i++) {
    const z = i * length;
    steel.box(0x9d8d7e, [7.2, 0.96, 1.79], [x, 0.48, z]);
    steel.box(beam, [7.34, 0.611, 1.22], [x, 8.1, z]);
    for (const sign of [-1, 1]) {
      const side = x + sign * 2.91;
      steel.box(beam, [0.72, 7.9, 0.87], [side, 4.55, z]);
      steel.box(0x62574d, [0.905, 0.722, 1.1], [side, 1.14, z]);
      steel.box(rust, [0.325, 1.262, length], [side, 8.93, z + length * 0.5]);
      steel.box(beam, [0.45, 0.182, length], [side, 8.43, z + length * 0.5]);
      steel.box(0x7a7d79, [0.16, 0.201, length], [x + sign * 0.77, 9.59, z + length * 0.5]);
      for (const d of [-1, 1])
        steel.add(
          new T.BoxGeometry(0.32, 5.488, 0.36)
            .rotateX(d * 0.905)
            .translate(side, 6.37, z + d * 2.066),
          beam,
        );
    }
    steel.box(0x6e6961, [6.788, 0.272, length], [x, 9.329, z + length / 2]);
    if (i % 3 === 0) {
      steel.box(0x516059, [0.186, 6.96, 0.163], [x + 2.98, 12.68, z]);
      steel.box(0x737472, [2.1, 0.14, 0.11], [x + 1.97, 16.1, z]);
      lights.box(0xffce76, [0.714, 0.181, 0.42], [x + 1.211, 15.93, z]);
    }
    if (i < -17 || i > -4) continue;
    // A standing string of boxcars. Recess the wheels into the chassis.
    const car = [0x8a3e24, 0x9a9e92, 0xa97640, 0x5a6874, 0x6d7d6d][(i + 20) % 5]!;
    const center = z + length / 2;
    for (const j of [-1, 1]) steel.box(0x212529, [2.4, 0.894, 3.1], [x, 10.053, center + j * 7.8]);
    steel.box(0x3c3634, [3, 0.5, length - 0.673], [x, 10.654, center]);
    steel.box(car, [2.9, 3.15, length - 1.115], [x, 12.41, center]);
    for (let j = -9; j <= 9; j++)
      steel.box(0x67554a, [0.085, 2.98, 0.086], [x + 1.47, 12.41, center + j * 1.195]);
  }
}

export function railYard(edge: number) {
  const solid = new MeshBatch(),
    glow = new MeshBatch();
  tower(-edge - 17, solid, glow);
  garage(-edge - 17, solid, glow);
  trestle(-edge - 12, solid, glow);
  return { structure: solid.build(), lamps: glow.build() };
}

export function lineWest(
  group: T.Group,
  edge: number,
  night: NonNullable<Night>,
  owned: Disposable[],
) {
  const { structure, lamps } = railYard(edge);
  const paint = new T.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.48,
    metalness: 0.12,
  });
  const lit = new MeshBasicNodeMaterial();
  lit.colorNode = attribute('color', 'vec3').mul(night.mul(0.977).add(0.028));
  lit.transparent = true;
  lit.opacityNode = night;
  lit.depthWrite = false;
  lit.polygonOffset = true;
  lit.polygonOffsetFactor = -2;
  lit.polygonOffsetUnits = -2;
  group.add(new T.Mesh(structure, paint), new T.Mesh(lamps, lit));
  owned.push(structure, lamps, paint, lit);
}
