import { SeededRng } from '../shared/math';
import { fieldCrowd, ropeOffset } from '../shared/circuit/south-fields';
import type { Track } from '../shared/circuit/track';
import { offset } from './circuit-location';
import type { CircuitReflection } from './circuit-reflection';
import type { MeshBatch, Point } from './mesh-batch';
import type { RoadLayer } from './haruna-mesh';
import type { relief } from './circuit-relief';
import { farmsteads } from './south-farm';

export const villageParts = [
  'Farm',
  'Parlour',
  'Barn',
  'Marshal',
  'Office',
  'LinePost',
  'Bar',
  'Reader',
  'Photographer',
  'Watcher',
  'Paling',
  'Stake',
  'Bales',
  'Brush',
] as const;
type Piece = (typeof villageParts)[number];
export type Load = RoadLayer<Piece>;
type Ground = ReturnType<typeof relief>['ground'];

export function anchor([x, y, z]: Point, angle: number, scale = 1) {
  const rx = Math.cos(angle) * scale,
    rz = -Math.sin(angle) * scale;
  return (u: number, h: number, v: number): Point => [
    x + rx * u - rz * v,
    y + h * scale,
    z + rz * u + rx * v,
  ];
}

function junction(
  track: Track,
  land: Ground,
  props: Load,
  panes: Load,
  yard: MeshBatch,
  reflection?: CircuitReflection,
) {
  for (const [name, x, y, z, angle, k, color] of farmsteads) {
    const local = anchor([x, y - 0.07, z], angle, k);
    props.add(name, local, color);
    if (name === 'Farm') panes.add('Parlour', local);
    const p = { ...track.points[1247]!, x, y, z, rx: Math.cos(angle), rz: -Math.sin(angle) };
    const house = name === 'Farm';
    reflection?.building(
      p,
      0,
      k * 4,
      0,
      k * (house ? 8.7 : 11.2),
      k * 8,
      k * (house ? 11.3 : 15.2),
    );
  }
  const p = track.points[1310]!;
  const [x, , z] = offset(p, -16.4, 0);
  const floor = land(x, z) - 0.09;
  const local = anchor([x, floor, z], Math.atan2(p.rx, p.rz) - 0.62);
  props.add('Marshal', local);
  panes.add('Office', local);
  reflection?.building(p, -16.4, floor - p.y + 1.98 + 16.4 * p.bank, 0, 6.42, 4, 4.71);

  // The lane outside the old access stays closed. Follow the land into
  // the field beyond it, ending well behind the intact contact wall.
  const turn = track.points[1305]!;
  function lane(d: number, width: number): Point {
    const [x, , z] = offset(turn, -d, 0, width - 0.0036 * (d - 9) ** 2);
    return [x, land(x, z) + 0.066, z];
  }
  props.add('Bar', anchor(lane(15.7, 0), Math.atan2(turn.rx, turn.rz)));
  for (let j = 0; j < 44; j++) {
    const start = 11 + j * 1.45,
      end = start + 1.45;
    for (const [from, to, color] of [
      [-2.78, -2.25, 0x807664],
      [-2.25, 2.25, 0x585149],
      [2.25, 2.78, 0x756950],
    ] as const) {
      yard.quad(color, lane(start, from), lane(start, to), lane(end, to), lane(end, from));
    }
  }
}

const onlookers = ['Watcher', 'Reader', 'Photographer'] as const;
function banks({ points }: Track, land: Ground, props: Load, yard: MeshBatch) {
  const rng = new SeededRng(210468);
  for (const [j, i] of fieldCrowd.entries()) {
    const p = points[i]!;
    const yaw = Math.atan2(p.rx, p.rz);
    const foot = (dist: number, h: number, s: number): Point => {
      const [x, , z] = offset(p, dist, 0, s);
      return [x, land(x, z) + h, z];
    };
    for (let n = 0; n < 2; n++) {
      const d = ropeOffset + 1.13;
      const t = n * 4 - 4;
      const u = foot(d, 0, t);
      yard.box(0x614831, [0.085, 1.39, 0.085], [u[0], u[1] + 0.53, u[2]]);
      yard.quad(
        0xe2d2aa,
        foot(d, 0.93, t),
        foot(d, 0.96, t),
        foot(d, 0.96, t + 4),
        foot(d, 0.93, t + 4),
      );
      if (n === 1) {
        const a = foot(d, 0, t + 4);
        yard.box(0x614831, [0.085, 1.39, 0.085], [a[0], a[1] + 0.53, a[2]]);
      }
    }
    for (let row = 0; row < 2; row++) {
      for (let k = 0; k < 8; k++) {
        if ((row && rng.next() < 0.5) || (!row && rng.next() < 0.18)) continue;
        const d = ropeOffset - row * 1.6 + rng.range(-0.27, 0.29);
        const at = foot(d, -0.025, (k - 3.5) * 0.95 + rng.range(-0.16, 0.16));
        const a = yaw + rng.range(-0.72, 0.24);
        const which = onlookers[(j + k * 2 + row) % 3]!;
        const cloth = [0xfaf4f7, 0xf7d6b1, 0x91a7b3, 0xb2a079, 0xa1bb95][(j + k) % 5]!;
        props.add(which, anchor(at, a, rng.range(0.92, 1.063)), cloth, rng.range(0.82, 1.28));
      }
    }
  }
}

// Insulators along the village lane. Keep the sag and all four wires
// clear of the road, including the outside of the right-hand turn.
const poles = [
  [-2078, 1794],
  [-2096, 1751],
  [-2120, 1730],
  [-2151, 1724],
  [-2180, 1706],
  [-2182, 1668],
  [-2167, 1632],
  [-2143, 1592],
  [-2124, 1560],
  [-2091, 1517],
  [-2076, 1481],
] as const;
function wires(land: Ground, props: Load, yard: MeshBatch) {
  let previous: ReturnType<typeof anchor> | undefined;
  for (const [j, [x, z]] of poles.entries()) {
    const a = poles[Math.max(0, j - 1)]!,
      b = poles[Math.min(poles.length - 1, j + 1)]!;
    const yaw = Math.atan2(b[0] - a[0], b[1] - a[1]);
    const curr = anchor([x, land(x, z), z], yaw);
    props.add('LinePost', curr);
    if (previous) {
      for (const span of [-1.074, -0.58, 0.58, 1.074]) {
        const p = previous(span, 8.154, 0),
          q = curr(span, 8.154, 0);
        const sag = (t: number): Point => [
          p[0] + (q[0] - p[0]) * t,
          p[1] + (q[1] - p[1]) * t - 3.03 * t * (1 - t),
          p[2] + (q[2] - p[2]) * t,
        ];
        for (let k = 0; k < 9; k++) {
          const a = sag(k / 9),
            b = sag((k + 1) / 9);
          yard.quad(0x332d25, a, b, [b[0], b[1] + 0.032, b[2]], [a[0], a[1] + 0.032, a[2]]);
        }
      }
    }
    previous = curr;
  }
}

export function hamlet(
  track: Track,
  ground: Ground,
  props: Load,
  panes: Load,
  yard: MeshBatch,
  reflection?: CircuitReflection,
) {
  junction(track, ground, props, panes, yard, reflection);
  banks(track, ground, props, yard);
  wires(ground, props, yard);
}
