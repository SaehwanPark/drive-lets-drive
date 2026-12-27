import type { Track } from '../../shared/circuit/track';
import type { Vec3 } from '../../shared/types';
import { smoothstep } from '../../shared/math';

// Trace the straight sound path through the sequence of transverse sections.
// A point on a different level may be near the listener in plan view.
export function corridor(
  track: Track,
  index: number,
  s: number,
  listener: Readonly<Vec3>,
  end: number,
  x: number,
  y: number,
  z: number,
) {
  if (!Number.isFinite(end + x + y + z) || end < 0 || end > track.length) return 0;
  const delta = end - s;
  if (!delta) return 1;
  const step = delta > 0 ? 1 : -1;
  let visibility = 1;
  for (let j = index + (step > 0 ? 1 : 0); j >= 0 && j < track.points.length; j += step) {
    const p = track.points[j]!;
    const u = (p.s - s) / delta;
    if (!(u < 1)) break;
    if (u <= 0) continue;
    const dx = listener.x + (x - listener.x) * u - p.x,
      dz = listener.z + (z - listener.z) * u - p.z;
    const lateral = p.rx * dx + p.rz * dz;
    const width = lateral < 0 ? p.left : p.right;
    const miss = Math.hypot(dx, dz) - width;
    const rise = Math.abs(listener.y + (y - listener.y) * u - p.y - p.bank * lateral);
    visibility = Math.min(
      visibility,
      1 - smoothstep(1.6, 4.8, miss),
      1 - smoothstep(1.6, 3.9, rise),
    );
    if (visibility === 0) break;
  }
  return visibility;
}
