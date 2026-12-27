import type { Track } from '../../../src/shared/circuit/track';
import { offset } from '../../../src/renderer/circuit-location';
import type { MeshBatch } from '../../../src/renderer/mesh-batch';
export function gallery(t: Track, b: MeshBatch) {
  for (let j = -20; j < 47; j++) {
    const p = t.points[(t.points.length + j * 2) % t.points.length]!;
    const at = (x: number, h: number, z: number) => offset(p, x, h, z);
    const c = (j + 20) % 9 < 3 ? 0xee5836 : 0x3aaabd;
    for (const z of [-2.72, 2.72]) {
      b.quad(0x91b0bc, at(20, 13.85, z), at(30, 11.7, z), at(30, 12.26, z), at(20, 14.19, z));
      b.quad(0x6e899d, at(-31, 10.25, z), at(-31, 2.2, z), at(-27.5, 6.4, z), at(-27.5, 11, z));
    }
    b.quad(
      c,
      at(-27.49, 5.85, -3.22),
      at(-27.49, 6.67, -3.22),
      at(-27.49, 6.67, 3.22),
      at(-27.49, 5.85, 3.22),
    );
    b.quad(
      c,
      at(19.7, 13.33, -3.22),
      at(19.7, 14.52, -3.22),
      at(19.7, 14.52, 3.22),
      at(19.7, 13.33, 3.22),
    );
    if (j % 2 === 0)
      b.quad(
        0xefe4c5,
        at(19.5, 2.15, -2.4),
        at(19.5, 3.75, -2.4),
        at(19.5, 3.75, 2.4),
        at(19.5, 2.15, 2.4),
      );
  }
}
