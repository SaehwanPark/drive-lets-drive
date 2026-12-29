import { edge } from './ribbon';
import type { Station, Track } from './track';

// The lower bowl opens out at the hairpin. Keep a shorter, straight stand
// on the approach to the chicane and face the other two banks out of bends.
const banks = [
  // first section, section count, side, setback from the wall, control cabin
  [734, 36, -1, 11, 16],
  [1118, 12, -1, 9, -1],
  [1374, 18, 1, 10, -1],
  [1486, 21, -1, 13, 14],
] as const;

export function wallFoot(p: Station, side: number, depth: number) {
  const r = edge(p, 4 * side);
  return {
    x: p.x + p.rx * (r + side * depth),
    y: p.y + p.bank * r,
    z: p.z + p.rz * (r + side * depth),
    rx: p.rx * side,
    rz: p.rz * side,
  };
}

// The simulated Eifel terrain climbs past the outside of the barrier. Grade
// the gravel fan up to the service road and seat the modules on that level.
export const apronLift = (span: number) => Math.max(0, span - 3.85) * 0.238;

export function setback(index: number, span: number) {
  const distance = Math.abs(index - 772);
  if (distance > 38) return span;
  return span + 5.55 * (1 + Math.cos((Math.PI * distance) / 38));
}

export function* gpBays(track: Track) {
  if (track.id !== 'gp') return;
  for (const [start, count, side, span, box] of banks) {
    const base = (index: number) => {
      const depth = setback(index, span);
      const point = wallFoot(track.points[index]!, side, depth);
      point.y += apronLift(depth);
      return point;
    };
    for (let j = 0; j < count; j++) {
      const index = start + 2 * j;
      const a = base(index),
        b = base(index + 2);
      const width = Math.hypot(b.x - a.x, b.z - a.z);
      // The mesh faces local -X. Reversing the bay also reverses its handedness along the track.
      const at = (depth: number, height: number, z: number): [number, number, number] => {
        const t = 0.5 + (side * z) / 6.4;
        return [
          (1 - t) * (a.x + a.rx * depth) + t * (b.x + b.rx * depth),
          (1 - t) * a.y + t * b.y + height,
          (1 - t) * (a.z + a.rz * depth) + t * (b.z + b.rz * depth),
        ];
      };
      yield {
        index,
        width,
        at,
        side,
        span,
        aisle: j % 4 === 1,
        box: j === box,
        first: j === 0,
        last: j === count - 1,
        turn: Math.atan2(-a.rz - b.rz, a.rx + b.rx),
      };
    }
  }
}
