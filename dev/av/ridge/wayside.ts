import type { Track } from '../../../src/shared/circuit/track';
import { offset } from '../../../src/renderer/circuit-location';
import { edge } from '../../../src/shared/circuit/ribbon';
import type { MeshBatch } from '../../../src/renderer/mesh-batch';
export function markers({ points }: Track, i: number, b: MeshBatch) {
  for (let j = -5; j < 56; j++)
    for (const side of [-1, 1]) {
      const p = points[i + j]!,
        q = points[i + j + 1]!;
      const mark = edge(p, side * 4) + side * 1.12;
      const at = (h: number, x = 0, z = 0) => offset(p, mark + side * x, h, z);
      if (i < 400 || i > 2400) {
        for (const h of [0.57, 1.09])
          b.quad(
            0x855533,
            at(h),
            at(h + 0.128),
            offset(q, edge(q, side * 4) + side * 1.12, h + 0.128),
            offset(q, edge(q, side * 4) + side * 1.12, h),
          );
        b.box(0x573929, [0.174, 1.65, 0.174], at(0.5));
      }
      if (j % 9 === 3) {
        const tall = i > 2400;
        b.box(0x5c4940, [0.127, 4.9, 0.127], at(1.91, 0.4));
        b.box(tall ? 0xa72518 : 0xfad092, [0.7, 1.81, 0.59], at(3.22, 0.4));
        for (const t of [0, 1, 2, 3])
          b.box(tall ? 0x372e2a : 0xa7462b, [0.754, 0.116, 0.652], at(2.32 + 0.575 * t, 0.4));
      }
      if ((i === 503 && side > 0) || (i === 1280 && side < 0)) {
        b.box(0x645d51, [0.54, 3, 0.55], at(1));
        b.quad(
          0x796f61,
          at(-1, 0.3),
          at(2, 0.3),
          offset(q, mark + side * 0.3, 2),
          offset(q, mark + side * 0.3, -1),
        );
      }
    }
}
