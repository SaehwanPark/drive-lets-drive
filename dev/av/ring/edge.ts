import type { Track } from '../../../src/shared/circuit/track';
import { offset } from '../../../src/renderer/circuit-location';
import { edge } from '../../../src/shared/circuit/ribbon';
import { MeshBatch } from '../../../src/renderer/mesh-batch';
// Edge-led sketch, before machining individual posts or trowelling the material.
export function roadside(track: Track) {
  const b = new MeshBatch(),
    north = track.id === 'north';
  for (const [i, p] of track.points.entries()) {
    if (north ? p.s < 11660 || p.s > 12380 : p.s < 3520 || p.s > 4290) continue;
    const q = track.points[i + 1]!;
    for (const side of [-1, 1]) {
      const a = edge(p, 4 * side) + 0.34 * side,
        end = edge(q, 4 * side) + 0.34 * side;
      const high = north ? 2.41 : 1.18;
      b.box(north ? 0xa9bac2 : 0x734422, [0.18, high, 0.18], offset(p, a, high * 0.49));
      b.quad(
        north ? 0x959a9a : 0xc8a374,
        offset(p, a, high - 0.14),
        offset(p, a, high),
        offset(q, end, high),
        offset(q, end, high - 0.14),
      );
      if (north) {
        for (let j = 0; j < 4; j++) {
          const x = offset(p, a, 1.08, j * 0.78),
            y = offset(p, a, 2.32, j * 0.78);
          b.quad(
            0x635952,
            x,
            y,
            offset(p, a, 2.32, j * 0.78 + 0.032),
            offset(p, a, 1.08, j * 0.78 + 0.032),
          );
        }
      } else {
        for (let j = 0; j < 14; j++) {
          const u = 0.2 * j - 1.32;
          const r = a - side * (0.61 + ((i * j) % 7) * 0.113);
          b.quad(
            j % 5 ? 0xb2a14d : 0xebda96,
            offset(p, r, -0.15, u),
            offset(p, r + 0.09, 0.46 + 0.12 * Math.sin(i * j), u),
            offset(p, r + 0.11, 0.34, u + 0.05),
            offset(p, r, -0.14, u + 0.16),
          );
        }
      }
    }
  }
  return b.build();
}
