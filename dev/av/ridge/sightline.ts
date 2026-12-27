import * as THREE from 'three';
import type { Track } from '../../../src/shared/circuit/track';
import { offset } from '../../../src/renderer/circuit-location';
import { edge } from '../../../src/shared/circuit/ribbon';
import type { MeshBatch } from '../../../src/renderer/mesh-batch';
import { SeededRng } from '../../../src/shared/math';
export function masses({ points }: Track, i: number, b: MeshBatch) {
  const rng = new SeededRng(713);
  for (let j = -5; j < 63; j++)
    for (const side of [-1, 1]) {
      const p = points[i + j]!;
      const at = (x: number, y: number, z = 0) => offset(p, edge(p, side * 4) + side * x, y, z);
      if (i < 400) {
        if (j % 12 === 0)
          b.add(
            new THREE.IcosahedronGeometry(1, 1)
              .scale(104, 54 + rng.next() * 54, 121)
              .translate(...at(145, -12)),
            0x385769,
          );
        for (let n = 0; n < 38; n++) {
          const z = rng.range(-1.6, 1.61),
            x = rng.range(0.6, 8),
            h = rng.range(0.76, 1.67);
          b.quad(
            n % 2 ? 0xdcb461 : 0xedce8c,
            at(x, -0.5, z),
            at(x + 0.38, h, z + 0.1),
            at(x + 0.4, h, z + 0.21),
            at(x, -0.5, z + 0.25),
          );
        }
      } else if (i > 2400 && j % 6 === 0) {
        const h = rng.range(4.7, 11);
        b.box(0xd2ab7f, [7, h + 3, 7], at(7, h / 2 - 1.5));
        b.add(
          new THREE.ConeGeometry(7.8, 2, 4).rotateY(0.3).translate(...at(7, h + 0.8)),
          0x40383b,
        );
        b.box(0x3f3b3c, [8, 0.6, 8], at(7, h));
      } else if (i < 2000 && rng.next() < (j % 21 < 12 ? 0.8 : 0.12)) {
        const height = rng.range(6, 13);
        b.box(0x503929, [0.3, height + 1, 0.3], at(2.4, height / 2 - 0.5));
        for (let k = 0; k < 4; k++)
          b.add(
            new THREE.DodecahedronGeometry(1)
              .scale(2.8, 1.7, 2.9)
              .translate(...at(rng.range(0.5, 4.2), height + rng.range(-1, 2.5), rng.range(-2, 2))),
            [0xb34414, 0xc69723, 0x97412c, 0x626b2e][k]!,
          );
      }
    }
}
