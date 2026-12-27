import type { Track } from '../../../src/shared/circuit/track';
import type { Species } from '../../../src/renderer/circuit-grove';
// Very tall dark conifers above the banking. At the valley floor leave a broad
// window between two groups of low broadleaf crowns.
export function ridge(track: Track, kind: Species, x: number, z: number) {
  const north = track.id === 'north';
  const p = track.points[north ? 3757 : 1212]!;
  const distance = Math.hypot(p.x - x, p.z - z);
  const near = distance < 305;
  const dense = Math.cos(0.017 * z + x * 0.061) + Math.sin(z * 0.043);
  const high = kind === 'beech' || kind === 'fir' || kind === 'spruce' || kind === 'birch';
  if (!high || !near) return;
  if (north)
    return {
      kind: 'spruce' as const,
      h: 1.23 + dense * 0.15,
      tint: dense > 0 ? 0x547965 : 0x4b6155,
    };
  if (dense < 0.89 && distance < 155) return { hide: true };
  return { kind: 'beech' as const, h: 0.65, tint: dense > 1 ? 0xd3b263 : 0x9eb451 };
}
