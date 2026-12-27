import type { Track } from '../../../src/shared/circuit/track';
import { offset } from '../../../src/renderer/circuit-location';
import { edge } from '../../../src/shared/circuit/ribbon';
import type { MeshBatch } from '../../../src/renderer/mesh-batch';
export function scars(t: Track, b: MeshBatch) {
  const n = t.points.length;
  for (let i = -40; i < 244; i++) {
    const p = t.points[(n + i) % n]!,
      q = t.points[(n + i + 1) % n]!;
    const start = i % 18;
    for (const side of [1, -1]) {
      const w = side * 0.88 + Math.sin(i * 0.054) * 2;
      b.quad(
        0x383438,
        offset(p, w, 0.014),
        offset(p, w + 0.23, 0.014),
        offset(q, w + 0.26, 0.014),
        offset(q, w + 0.03, 0.014),
      );
      if (start >= 0 && start < 4) {
        const r = edge(p, side),
          v = edge(q, side);
        b.quad(
          0x736d66,
          offset(p, r * 0.66, 0.016),
          offset(p, r * 0.94, 0.016),
          offset(q, v * 0.94, 0.016),
          offset(q, v * 0.66, 0.016),
        );
      }
      if (i % 9 === 0) {
        const r = side * (p.left + 1.18);
        for (let k = 0; k < 3; k++) {
          const y = 1.55 + 0.48 * k;
          b.quad(
            0xe9801b,
            offset(p, r, y),
            offset(p, r + 0.31, y),
            offset(p, r + 0.31, y + 0.22),
            offset(p, r, y + 0.22),
          );
        }
      }
    }
  }
}
