import * as T from 'three';
import { lerp, smoothstep } from '../shared/math';
import { readMedia } from '../shared/vehicle-media';
import { ahrRidge } from '../shared/venue-media.json';
import type { Survey } from './eifel-grid';
import { valleyBounds } from './wehrseifen';
import type { Venue } from './venue-kit';

type Height = (x: number, z: number) => number | undefined;
export type SurveyLayer = {
  readonly attribute: 'ridgeSample' | 'wehrSample';
  readonly shifts: ReadonlyMap<number, number>;
  readonly ridge: Height;
};

// Pixel centres, not tile corners. Same local scaled ETRS89/DHHN2016
// transform as the existing 8 m ground. No extrapolation across a void.
export async function ridgeHeights(data: ArrayBuffer): Promise<Height> {
  const meta = new DataView(data);
  if (meta.getUint32(0) !== 0x41485231) throw Error('Unknown Ahr survey');
  const x0 = meta.getInt16(4, true),
    z0 = meta.getInt16(6, true),
    w = meta.getUint16(8, true),
    h = meta.getUint16(10, true),
    scale = meta.getFloat32(12, true),
    datum = meta.getFloat32(16, true);
  const stream = new Blob([data.slice(20)])
    .stream()
    .pipeThrough(new DecompressionStream('deflate'));
  const heights = new DataView(await new Response(stream).arrayBuffer());
  if (heights.byteLength !== 2 * w * h) throw Error('Incomplete Ahr survey');
  return (x, z) => {
    const u = (x / scale - x0) / 40,
      v = (z / scale - z0) / 40,
      i = Math.floor(u),
      j = Math.floor(v);
    if (i < 0 || j < 0 || i + 1 >= w || j + 1 >= h) return;
    const k = 2 * (j * w + i),
      a = heights.getUint16(k, true),
      b = heights.getUint16(k + 2, true),
      c = heights.getUint16(k + w * 2, true),
      d = heights.getUint16(k + w * 2 + 2, true);
    if (!a || !b || !c || !d) return;
    return (0.1 * lerp(lerp(a, b, u - i), lerp(c, d, u - i), v - j) - datum) * scale;
  };
}

export const loadRidge = async () =>
  ridgeHeights(await readMedia(ahrRidge, AbortSignal.timeout(5500)));

const key = (x: number, z: number) => x * 65536 + z;
const step = 32; // circuit-relief outer cell. Resampling does not add survey detail.

// Record a visual correction only where the old 8 m surface was being
// rolled back up into the synthetic uplands. Never move a planted root,
// the field used for road placement or the inactive scene.
export function outerSurvey(base: NonNullable<Venue['contour']>, survey: Survey, ridge?: Height) {
  const shifts = new Map<number, number>();
  const eastShifts = new Map<number, number>();
  const eastHeight: Height = (x, z) => survey.sample(x, z)?.y;
  const contour: typeof base = (x, z, y, d) => {
    const original = base(x, z, y, d);
    if (d <= 671) return original;
    const fine = eastHeight(x, z);
    if (fine !== undefined && inValley(x, z)) eastShifts.set(key(x, z), fine - original);
    const wide = ridge?.(x, z);
    if (wide === undefined) return original;
    const measured = fine === undefined ? wide : lerp(fine, wide, smoothstep(710, 820, d));
    shifts.set(key(x, z), measured - original);
    return original;
  };
  const north: SurveyLayer | undefined = ridge && { attribute: 'ridgeSample', shifts, ridge };
  const east: SurveyLayer = { attribute: 'wehrSample', shifts: eastShifts, ridge: eastHeight };
  return { contour, survey, north, east };
}

function inValley(x: number, z: number) {
  const { west, east, north, south } = valleyBounds;
  return x >= west && x <= east && z >= north && z <= south;
}

const northBounds = {
  west: -1600 - 10048,
  east: -1600 + 10048,
  north: -2016 - 10048,
  south: -2016 + 10048,
};

// The coarse edges of relief() are a subset of this lattice. Reuse the
// same vertices at the perimeter and only add cells not already present.
// Keep all existing fine triangles for the far pass across other valleys.
export function joinTerrain(
  field: T.BufferGeometry,
  { attribute: name, shifts, ridge }: SurveyLayer,
) {
  const valley = name === 'wehrSample';
  const bounds = valley ? valleyBounds : northBounds;
  const p = field.getAttribute('position');
  const vertices = new Map<number, number>();
  const positions: number[] = [];
  const change: number[] = [];
  function add(x: number, y: number, z: number, delta: number) {
    const index = change.length;
    vertices.set(key(x, z), index);
    positions.push(x, y + delta, z);
    change.push(delta);
    return index;
  }
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      z = p.getZ(i);
    add(x, p.getY(i), z, shifts.get(key(x, z)) ?? 0);
  }
  const vertex = (x: number, z: number) => {
    const found = vertices.get(key(x, z));
    if (found !== undefined) return found;
    const y = ridge(x, z);
    if (y !== undefined) return add(x, y, z, 0);
    return;
  };
  // Cut only along existing cell edges. A steep off-axis ray can cross the
  // 960 m depth plane inside the field or outside its ragged perimeter.
  const inside = (i: number) => inValley(p.getX(i), p.getZ(i));
  const base = field.index!.array;
  const indices: number[] = [];
  for (let i = 0; i < base.length; i += 3) {
    const a = base[i]!,
      b = base[i + 1]!,
      c = base[i + 2]!;
    if (valley && (!inside(a) || !inside(b) || !inside(c))) continue;
    indices.push(a, b, c);
  }
  const start = indices.length;
  for (let x = bounds.west; x < bounds.east; x += step) {
    for (let z = bounds.north; z < bounds.south; z += step) {
      const east = x + 1600,
        north = -z - 2000;
      if (
        !valley &&
        (east * east + north * north > 10048 ** 2 ||
          Math.min(north - 0.32 * east, north - 0.84 * east) < -880)
      )
        continue;
      const a = vertex(x, z),
        b = vertex(x, z + step),
        c = vertex(x + step, z),
        d = vertex(x + step, z + step);
      if (a === undefined || b === undefined || c === undefined || d === undefined) continue;
      if (Math.max(a, b, c, d) < p.count) continue;
      indices.push(a, b, c, c, b, d);
    }
  }
  const all = new T.BufferGeometry();
  const position = new T.Float32BufferAttribute(positions, 3);
  all.setAttribute('position', position);
  all.setIndex(indices);
  all.computeVertexNormals();
  const normal = all.getAttribute('normal');
  const patch = new T.BufferAttribute(new Float32Array(change.length * 4), 4);
  for (let i = 0; i < change.length; i++) {
    if (valley && !normal.getY(i)) patch.setXYZW(i, 0, 1, 0, 0);
    else patch.setXYZW(i, normal.getX(i), normal.getY(i), normal.getZ(i), change[i]!);
    if (i < p.count) position.setY(i, p.getY(i));
  }
  all.setAttribute(name, patch);
  const outer = new T.BufferGeometry();
  outer.setAttribute('position', position);
  outer.setAttribute('normal', normal);
  outer.setAttribute(name, patch);
  outer.setIndex(indices.slice(start));
  // terrainPlanes changes vertex order. Match by lattice location instead.
  function register(ground: T.BufferGeometry) {
    const q = ground.getAttribute('position');
    const out = new T.BufferAttribute(new Float32Array(q.count * 4), 4);
    for (let i = 0; i < q.count; i++) {
      const index = vertices.get(key(q.getX(i), q.getZ(i)));
      if (index === undefined) out.setXYZW(i, 0, 1, 0, 0);
      else out.copyAt(i, patch, index);
    }
    ground.setAttribute(name, out);
  }
  return { all, outer, register };
}
