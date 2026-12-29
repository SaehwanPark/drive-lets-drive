import { shoulderAt } from '../shared/circuit/fox-valley';
import { clamp, smoothstep, lerp } from '../shared/math';
import { edge } from '../shared/circuit/ribbon';
import type { Track } from '../shared/circuit/track';

export const rolled = (i: number) => i >= 1198 && i < 1540;
export function wire(i: number, sign: number) {
  if (!rolled(i)) return true;
  return sign < 0 ? i < 1262 || i >= 1428 : i < 1224 || (i >= 1338 && i < 1384) || i >= 1492;
}

export function foxProfile({ points }: Track) {
  // Include the next and preceding approaches in the nearest-point search
  // so that the hillside blends back before either turn doubles around.
  const spine = points.slice(1130, 1620);
  function project(x: number, z: number) {
    if (x < -2190 || x > -1000 || z < -3350 || z > -2240) return;
    let best = 172 * 172,
      origin;
    for (const p of spine) {
      const dx = x - p.x,
        dz = z - p.z,
        gap = dx * dx + dz * dz;
      if (gap >= best) continue;
      best = gap;
      origin = p;
    }
    if (!origin) return;
    const p = origin;
    const along = clamp((x - p.x) * p.rz - (z - p.z) * p.rx, -1.61, 1.61);
    const s = p.s + along;
    const reach = smoothstep(3790, 3930, s) * (1 - smoothstep(4870, 5020, s));
    if (!reach) return;
    const sign = (x - p.x) * p.rx + (z - p.z) * p.rz < 0 ? -1 : 1;
    const side = edge(p, sign * 4),
      d = Math.sqrt(best) - Math.abs(side);
    return { s, d, sign, reach, y: p.y + p.bank * side + p.grade * along, ...shoulderAt(s, sign) };
  }

  function contour(x: number, z: number, y: number, clearance: number) {
    if (clearance < 5.8) return y;
    const a = project(x, z);
    if (!a) return y;
    const w = a.reach * smoothstep(5.8, 13, clearance) * (1 - smoothstep(84, 154, a.d));
    const steep = smoothstep(0, 29, a.d);
    const crest = smoothstep(23, 87, a.d);
    const undulation = Math.sin(a.s * 0.034) * 0.56 + Math.cos(x * 0.151 + z * 0.13) * 0.36;
    const hillside =
      a.y -
      0.84 +
      (a.height + undulation) * steep +
      crest * (a.height * 0.74 + 5.5 + 3.2 * Math.cos(0.007 * a.s));
    return lerp(y, hillside, w);
  }
  return { contour, project };
}
