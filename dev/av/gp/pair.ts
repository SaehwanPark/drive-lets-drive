import type { Station, Track } from '../../../src/shared/circuit/track';
import { edge } from '../../../src/shared/circuit/ribbon';
export function mounts(track: Track, p: Station, side: number, h: number) {
  const poles = track.id === 'gp' && p === track.points[214] ? [side, -side] : [side];
  return poles.map((s) => ({
    x: edge(p, s * 4) + s * 1.14,
    post: edge(p, s * 4) + s * 0.46,
    h,
    arm: 0,
  }));
}
