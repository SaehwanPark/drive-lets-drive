import type { Track, Station } from '../shared/circuit/track';
import { visitors, crossings, noiseScreens, watchPosts } from '../shared/circuit/north-sectors';
import { edge } from '../shared/circuit/ribbon';
import { SeededRng, lerp } from '../shared/math';
import { verge } from './eifel';
import { adenau } from './north-ground';
import type { MeshBatch, Point } from './mesh-batch';
import type { RoadLayer } from './haruna-mesh';
import type { CircuitReflection } from './circuit-reflection';

export const parts = [
  'Absorber',
  'Access',
  'Antonius',
  'Attic',
  'Balcony',
  'Caravan',
  'Charger',
  'Gate',
  'Gazebo',
  'Haus',
  'Inn',
  'LineLight',
  'Photographer',
  'Pier',
  'Portal',
  'Post',
  'Postweg',
  'Reader',
  'Screen',
  'Solar',
  'Stone',
  'TaskLight',
  'Timepost',
  'TimingGlass',
  'Watcher',
] as const;
type Piece = (typeof parts)[number];
export type Layer = RoadLayer<Piece>;
export type Works = { casting: Layer; glass: Layer; lights: Layer; cells: Layer };

// The assets have local depth X and length Z. Kiosks, houses and posts
// remain level while the footings span the slope below them.
function fixed([x, y, z]: Point, rx: number, rz: number, k = 1) {
  return (u: number, h: number, v: number): Point => [
    x + k * (rx * u + rz * v),
    y + k * h,
    z + k * (rz * u - rx * v),
  ];
}
function foot(p: Station, sign: number, d: number, h = 0): Point {
  const r = edge(p, 4 * sign);
  return [p.x + p.rx * (r + d * sign), p.y + p.bank * r + h, p.z + p.rz * (r + d * sign)];
}
function between(a: Point, b: Point, t: number): Point {
  return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
}
export function t13(
  { points }: Track,
  { casting, glass, lights, cells }: Works,
  sky?: CircuitReflection,
) {
  for (let k = 0; k < 10; k++) {
    const i = k * 3 - 9,
      a = points.at(i)!,
      b = points.at(i + 3)!;
    // Match the two ends, including the T13 wrap through chainage zero.
    const section = (x: number, h: number, z: number) =>
      between(foot(a, 1, x + 0.18, h), foot(b, 1, x + 0.18, h), z / 9.6 + 0.5);
    casting.add('Pier', section);
    cells.add(k === 9 ? 'Access' : k % 2 ? 'Portal' : 'Solar', section);
    if (k === 4) {
      const booth = fixed(section(19, 8.56, 0), a.rx, a.rz);
      casting.add('Timepost', booth);
      glass.add('TimingGlass', booth);
      lights.add('LineLight', booth);
    }
    if ([0, 2, 6, 8].includes(k))
      casting.add('Charger', fixed(section(6.85, 0.08, 1.4), a.rx, a.rz));
    sky?.building(a, edge(a, 4) + 13.56, 3.65, 4.8, 11, 6.53, 9.6);
  }
}
export function facilities(
  { points }: Track,
  { casting, glass, lights }: Works,
  sky?: CircuitReflection,
) {
  for (const [i, name, half] of crossings) {
    const p = points[i]!;
    casting.add(name, fixed([p.x, p.y + 0.65, p.z], p.rx, p.rz));
    sky?.building(p, 0, 7.17, 0, 30, 1.45, half * 2);
  }
  for (const i of watchPosts) {
    const p = points[i]!;
    const mount = fixed(foot(p, 1, 2.75, 0.46), p.rx, p.rz);
    casting.add('Post', mount);
    glass.add('Screen', mount);
    lights.add('TaskLight', mount);
    sky?.building(p, edge(p, 4) + 2.75, 1.65, 0, 3.2, 3.3, 4.8);
  }
  for (const [i, side, part] of [
    [923, 1, 'Stone'],
    [3688, -1, 'Gate'],
    [5354, 1, 'Gate'],
  ] as const) {
    const p = points[i]!;
    casting.add(
      part,
      fixed(foot(p, side, part === 'Stone' ? 2.4 : 1.64), side * p.rx, side * p.rz),
    );
  }
  for (const [first, last, side] of noiseScreens) {
    for (let i = first; i < last; i++) {
      const at = verge(points[i]!, points[i + 1]!, side);
      casting.add(
        'Absorber',
        (x, h, z) => at(x + 0.74, h, z),
        i % 12 < 4 ? 0xb8ccc7 : 0xe0e3ee,
        1.1,
      );
    }
  }
  for (const [name, x, y, z, angle, size, tint] of adenau) {
    const rx = Math.cos(angle),
      rz = -Math.sin(angle);
    const put = fixed([x, y, z], rx, rz, size);
    const inn = name === 'Inn';
    casting.add(name, put, tint);
    lights.add(inn ? 'Balcony' : 'Attic', put);
    sky?.building(
      { ...points[2493]!, x, y, z, rx, rz },
      0,
      size * 4,
      0,
      size * (inn ? 11 : 8.3),
      size * 8,
      size * (inn ? 21 : 11.6),
    );
  }
}
const outfits = [0xffe8dd, 0xd88263, 0x96aebf, 0xbecbb7, 0xdebc5d, 0x838e9e];
const pose = ['Reader', 'Watcher', 'Photographer'] as const;
export function spectatorBanks(track: Track, casting: Layer, earth: MeshBatch) {
  const rng = new SeededRng(8419);
  for (const [j, { i, p, side, camp }] of Array.from(visitors(track)).entries()) {
    const ends = [i - 2, i + 1].map(
      (k) => (x: number, h: number) =>
        between(foot(track.points[k]!, side, x, h), foot(track.points[k + 1]!, side, x, h), 0.5),
    );
    const pos = (x: number, h: number, t: number) => between(ends[0]!(x, h), ends[1]!(x, h), t);
    const surface = (x: number, h: number, u: number, v: number, tint: number) => {
      const a = pos(x, h, 0),
        b = pos(u, v, 0),
        c = pos(u, v, 1),
        d = pos(x, h, 1);
      if (side > 0) earth.quad(tint, a, b, c, d);
      else earth.quad(tint, d, c, b, a);
    };
    const height = camp ? 2.76 : 1.97;
    const length = camp ? 20 : 12;
    surface(1.21, -2.49, 6.86, height, 0x717c42);
    surface(6.86, height, 10.84, height + 0.24, 0x9b9265);
    surface(10.84, height + 0.24, length, height + 0.95, 0x828a51);
    surface(length, height + 0.95, length + 5, -5, 0x758348);
    for (const t of [0, 1]) {
      earth.quad(
        0x6d7546,
        pos(6.86, height, t),
        pos(length, height + 0.95, t),
        pos(length, -4, t),
        pos(6.86, -4, t),
      );
    }
    for (const level of [0.53, 1.07])
      surface(7.15, height + level, 7.15, height + level + 0.069, 0xc9ccc3);
    for (const t of [0, 0.33, 0.67]) {
      const [x, y, z] = pos(7.15, height, t);
      earth.box(0x7e8787, [0.08, 1.3, 0.08], [x, y + 0.55, z]);
    }
    const yaw = Math.atan2(p.rx * side, p.rz * side);
    for (let k = 0; k < 9; k++) {
      if (rng.next() < (camp ? 0.12 : 0.32)) continue;
      const d = rng.range(7.76, 8.66);
      const at = pos(d, height + (d - 6.86) * 0.06 - 0.03, (k + rng.range(0.24, 0.79)) / 9);
      const a = yaw + rng.range(-0.63, 0.28);
      casting.add(
        pose[(k + 2 * j) % 3]!,
        fixed(at, Math.cos(a), -Math.sin(a), rng.range(0.89, 1.08)),
        outfits[(j + 3 * k) % outfits.length]!,
        rng.range(0.81, 1.21),
      );
    }
    if (camp && j % 3 !== 1) {
      const unit = j % 2 ? 'Gazebo' : 'Caravan';
      // Follow the measured descent of the terrace along the trailer axle.
      const a = pos(15.64, height + 0.61, 0.5);
      const fit = fixed(a, p.rx, p.rz);
      casting.add(
        unit,
        (x, h, z) => fit(x, h + z * p.grade + x * side * 0.077, z),
        j % 5 ? 0xfaf7f1 : 0xcad8e9,
      );
    }
  }
}
