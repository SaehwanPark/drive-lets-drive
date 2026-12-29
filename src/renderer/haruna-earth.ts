import * as T from 'three';
import { smoothstep, lerp } from '../shared/math';
import type { Track } from '../shared/circuit/track';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';
import {
  cutGrade,
  containsBend,
  surveyBend,
  surveyOpening,
  containsOpening,
} from './haruna-contours';

const scale = 2;
const key = (x: number, z: number) => x * 65536 + z;
export function soilCoordinates(x: number, y: number, z: number): [number, number] {
  return [(x + z * 0.27) / 4.86, (z - x * 0.27 + y * 0.29) / 4.86];
}
type Ground = (x: number, z: number) => number;
export type Hillside = ReturnType<typeof fitHillside>;

// Refine only complete cells, after the legacy stand has consumed its
// seed. The perimeter vertices lie on the original faces and diagonals.
export function fitHillside(track: Track, field: ReturnType<typeof relief>, east: Ground) {
  const survey = surveyBend(track);
  const opening = surveyOpening(track);
  const grid = field.geometry;
  const coarse = field.spacing;
  const vertices = grid.getAttribute('position');
  const keep: number[] = [],
    faces: number[] = [],
    points: number[] = [],
    colors: number[] = [],
    uv: number[] = [];
  const lookup = new Map<number, number>();
  const tint = new T.Color();
  const fir = new T.Color(0x616335),
    earth = new T.Color(0x70583f);
  const grass = new T.Color(0x6b763a),
    rock = new T.Color(0x66605b);

  function sample(u: number, v: number) {
    const k = key(u, v);
    const cached = lookup.get(k);
    if (cached !== undefined) return cached;
    const x = u / scale,
      z = v / scale;
    const cross = containsBend(x, z) ? survey(x, z) : undefined;
    const next = opening(x, z);
    const gap = Math.min(cross?.gap ?? Infinity, next?.gap ?? Infinity);
    const reach = Math.max(cross?.reach ?? 0, next?.reach ?? 0);
    const old = field.ground(x, z);
    // The distant spur has a separate return skirt. Meet its upper surface
    // before the new triangles disappear below the two original meshes.
    const base = x > 744 ? Math.max(east(x, z), old) : old;
    let y = lerp(old, base, smoothstep(0, 0.17, reach));
    if (cross && cross.reach > 0) y = lerp(y, cutGrade(x, z, cross), cross.reach);
    if (next && next.reach > 0) y = lerp(y, cutGrade(x, z, next, true), next.reach);
    const i = points.length / 3;
    points.push(x, y, z);
    uv.push(...soilCoordinates(x, y, z));
    const humus =
      0.44 * Math.sin(x * 0.74 + z * 0.29) +
      0.32 * Math.sin(z * 1.62 - x * 0.53) +
      0.27 * Math.sin(z * 4.17 + x * 3.56);
    const moss = Math.sin(z * 0.23 + x * 0.35) + Math.sin(x * 0.076 - z * 0.21) + humus;
    const low = smoothstep(2, 9, gap);
    tint
      .copy(earth)
      .lerp(fir, smoothstep(-1.1, 1.4, moss))
      .lerp(rock, smoothstep(0.93, 1.63, humus + Math.sin(y * 0.84 + x * 0.45)))
      .lerp(grass, 1 - reach);
    tint.multiplyScalar(
      (0.84 - 0.39 * low + 0.21 * humus) * (0.64 + 0.36 * smoothstep(0.1, 1.4, gap)),
    );
    colors.push(tint.r, tint.g, tint.b);
    lookup.set(k, i);
    return i;
  }

  function refine(x: number, z: number) {
    for (let u = x * scale; u < (x + coarse) * scale; u++) {
      for (let v = z * scale; v < (z + coarse) * scale; v++) {
        const a = sample(u, v),
          b = sample(u, v + 1),
          c = sample(u + 1, v),
          d = sample(u + 1, v + 1);
        faces.push(a, b, c, c, b, d);
      }
    }
  }
  const cells = new Set<number>();
  const source = grid.index!;
  for (let j = 0; j < source.count; j += 3) {
    const a = source.getX(j),
      b = source.getX(j + 1),
      c = source.getX(j + 2);
    const x = Math.min(vertices.getX(a), vertices.getX(b), vertices.getX(c));
    const z = Math.min(vertices.getZ(a), vertices.getZ(b), vertices.getZ(c));
    const cx = x + coarse / 2,
      cz = z + coarse / 2;
    if (containsBend(cx, cz) || containsOpening(cx, cz)) {
      const k = key(x, z);
      if (cells.has(k)) continue;
      const bend = containsBend(cx, cz) ? survey(cx, cz) : undefined;
      const next = opening(cx, cz);
      if (
        (bend && bend.gap < 76 && (bend.outskirts > 5 || bend.gap < 14)) ||
        (next && next.gap < 66 && (next.outskirts > 4 || next.gap < 14))
      ) {
        refine(x, z);
        cells.add(k);
        continue;
      }
    }
    keep.push(a, b, c);
  }
  grid.setIndex(keep);
  const surface = new T.BufferGeometry();
  surface.setAttribute('position', new T.Float32BufferAttribute(points, 3));
  surface.setAttribute('color', new T.Float32BufferAttribute(colors, 3));
  surface.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
  surface.setIndex(faces);
  surface.computeVertexNormals();

  // Root and footing heights use the triangle under the point, including
  // the sub-grid detail. A second evaluation of the DEM would float.
  const terrain = surface.getAttribute('position');
  function ground(x: number, z: number) {
    const u = Math.floor(x * scale),
      v = Math.floor(z * scale);
    const a = lookup.get(key(u, v)),
      b = lookup.get(key(u, v + 1)),
      c = lookup.get(key(u + 1, v)),
      d = lookup.get(key(u + 1, v + 1));
    if (a === undefined || b === undefined || c === undefined || d === undefined)
      return field.ground(x, z);
    const s = x * scale - u,
      t = z * scale - v;
    return s + t <= 1
      ? terrain.getY(a) * (1 - s - t) + terrain.getY(b) * t + terrain.getY(c) * s
      : terrain.getY(d) * (s + t - 1) + terrain.getY(b) * (1 - s) + terrain.getY(c) * (1 - t);
  }
  // Where the bank behind a slab runs into the grid, meet its exact
  // interpolated colour and normal as well as the UV and height. The
  // same blend is used along the upper edge of either side of the road.
  function bedIn(bank: T.BufferGeometry) {
    const p = bank.getAttribute('position'),
      color = bank.getAttribute('color'),
      n = bank.getAttribute('normal');
    const faceColor = surface.getAttribute('color'),
      faceNormal = surface.getAttribute('normal');
    const avg = new T.Vector3(),
      other = new T.Vector3(),
      start = new T.Vector3();
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i),
        z = p.getZ(i);
      const t = smoothstep(0.25, 0.019, p.getY(i) - ground(x, z));
      if (t <= 0) continue;
      const u = Math.floor(x * scale),
        v = Math.floor(z * scale);
      const s = x * scale - u,
        w = z * scale - v;
      const near = s + w <= 1;
      const a = lookup.get(key(u + (near ? 0 : 1), v + (near ? 0 : 1)))!;
      const b = lookup.get(key(u, v + 1))!,
        c = lookup.get(key(u + 1, v))!;
      function receive(attr: typeof color, base: typeof color, flip = false) {
        avg
          .fromBufferAttribute(base, a)
          .multiplyScalar(Math.abs(1 - s - w))
          .addScaledVector(other.fromBufferAttribute(base, b), near ? w : 1 - s)
          .addScaledVector(other.fromBufferAttribute(base, c), near ? s : 1 - w);
        if (flip) avg.negate();
        start.fromBufferAttribute(attr, i).lerp(avg, t);
        if (attr === n) start.normalize();
        attr.setXYZ(i, start.x, start.y, start.z);
      }
      receive(color, faceColor);
      receive(n, faceNormal, n.getY(i) < 0);
    }
    return bank;
  }

  // Darken the contact patch directly on the same ground triangles.
  // This also keeps the roots grounded out of reach of the sun shadow.
  function foot(x: number, z: number, r: number) {
    const color = surface.getAttribute('color');
    for (let i = Math.floor((x - r) * scale); i <= (x + r) * scale; i++)
      for (let j = Math.floor((z - r) * scale); j <= (z + r) * scale; j++) {
        const index = lookup.get(key(i, j));
        if (index === undefined) continue;
        const d = ((i / scale - x) ** 2 + (j / scale - z) ** 2) / (r * r);
        const w = 1 - 0.46 * smoothstep(1, 0, d) ** 3;
        color.setXYZ(index, w * color.getX(index), w * color.getY(index), w * color.getZ(index));
      }
  }
  return { surface, ground, survey, opening, foot, bedIn };
}

export function clearBend(hill: Hillside, stands: ReturnType<typeof grove>) {
  for (const row of Object.values(stands)) {
    const kept = row.filter(({ center: [x, , z] }) => {
      const next = hill.opening(x, z);
      if (next && (next.reach > 0.002 || (next.gap <= 15 && next.outskirts >= 5))) return false;
      if (!containsBend(x, z)) return true;
      const { reach, gap, outskirts } = hill.survey(x, z);
      return reach <= 0.002 && (gap > 15 || outskirts < 5);
    });
    row.splice(0, row.length);
    for (const p of kept) row.push(p);
  }
}
