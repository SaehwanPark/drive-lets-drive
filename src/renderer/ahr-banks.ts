import { visitors } from '../shared/circuit/north-sectors';
import { edge } from '../shared/circuit/ribbon';
import type { Track, Station } from '../shared/circuit/track';
import { lerp } from '../shared/math';
import type { MeshBatch, Point } from './mesh-batch';
import type { Local } from './ahr-paths';

type Bank = (depth: number, rise: number, t: number) => Point;
type Put = (
  piece: 'AtRail' | 'FieldSeat' | 'Flysheet' | 'CampLantern' | 'Reed',
  place: Local,
  tint?: number,
  shade?: number,
) => void;

// Adjacent sections use the same two stations at a join. The old bank,
// the guests and both sets of wheel ruts all use these coordinates.
export function walk(track: Track, i: number, side: number): Bank {
  const foot = (p: Station, x: number, h: number): Point => {
    const r = edge(p, side * 4);
    return [p.x + p.rx * (r + x * side), p.y + p.bank * r + h, p.z + p.rz * (r + x * side)];
  };
  const mid = (a: Point, b: Point, t: number): Point => [
    lerp(a[0], b[0], t),
    lerp(a[1], b[1], t),
    lerp(a[2], b[2], t),
  ];
  const ends = [i - 2, i + 1].map(
    (k) => (x: number, h: number) =>
      mid(foot(track.points[k]!, x, h), foot(track.points[k + 1]!, x, h), 0.5),
  );
  return (x, h, t) => mid(ends[0]!(x, h), ends[1]!(x, h), t);
}

const slope = (d: number, camp: boolean) =>
  d < 10.84 ? ((d - 6.86) * 0.24) / 3.98 : 0.24 + ((d - 10.84) * 0.71) / (camp ? 9.16 : 1.16);
export function tracks(
  earth: MeshBatch,
  at: Bank,
  height: number,
  camp: boolean,
  side: number,
  index: number,
) {
  const bands = [
    [6.86, 0x757c46],
    [7.38, 0x938558],
    [7.78, 0xb8a176],
    [8.91, 0xa99462],
    [9.33, 0x949053],
    [10.84, 0x818746],
    ...(camp
      ? [
          [13.17, 0x918756],
          [14.56, 0xab9a79],
          [14.91, 0x948d60],
          [16.29, 0xa59872],
          [16.66, 0x84874b],
          [18.3, 0x757f42],
          [20, 0],
        ]
      : [[12, 0]]),
  ];
  const ridge = (j: number, t: number) => {
    const x = bands[j]![0]!;
    const wobble =
      x === 6.86 || x === 10.84 || x === 12 || x === 20 ? 0 : x < 10.84 ? 0.126 : 0.071;
    const d = x + wobble * Math.sin((index + 3 * t) * 2.08 + j * 0.269);
    return at(d, height + slope(d, camp), t);
  };
  for (let j = 0; j < bands.length - 1; j++)
    for (let k = 0; k < 5; k++) {
      const a = ridge(j, k / 5),
        b = ridge(j + 1, k / 5),
        c = ridge(j + 1, (k + 1) / 5),
        d = ridge(j, (k + 1) / 5);
      const shade = bands[j]![1]! + (Math.cos(index + k) > 0.41 ? 0x040405 : 0);
      if (side > 0) earth.quad(shade, a, b, c, d);
      else earth.quad(shade, d, c, b, a);
    }
}

export const railSlot = (bay: number) => 1 + ((7 * bay) % 6);
export function crowd(track: Track, add: Put) {
  for (const [j, { i, side, camp }] of [...visitors(track)].entries()) {
    const pos = walk(track, i, side);
    const height = camp ? 2.76 : 1.97;
    const frame =
      (d: number, t: number): Local =>
      (x, y, z) =>
        pos(x + d, height + slope(d + x, camp) + y, t + (side * z) / 9.62);
    if (j % 4 !== 1)
      add(
        'AtRail',
        frame(7.732, (railSlot(j) + 0.5) / 9),
        [0xa7ceec, 0xf1d794, 0xeb9473, 0xc9d3a0, 0xffffff][j % 5],
      );
    if (!camp) continue;
    if (j % 3 !== 2) {
      add('FieldSeat', frame(11.784, 0.27), j % 2 ? 0xddcfac : 0xde9966);
      if (j % 2) add('FieldSeat', frame(11.69, 0.36), 0xafcacf);
    }
    if (j % 3 === 1) {
      const sit = frame(15.64, 0.493);
      add('Flysheet', sit, j % 2 ? 0xd9e5f2 : 0xf2d3bd);
      add('CampLantern', sit, 0xffffff, j % 2 ? 0.69 : 0.47);
    }
    for (const t of [0.122, 0.51, 0.652, 0.91])
      if (Math.sin(i + 14 * t) > 0.02) add('Reed', frame(18.52, t));
  }
}
