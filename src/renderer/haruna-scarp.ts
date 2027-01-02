import * as T from 'three';
import { clamp, lerp, smoothstep } from '../shared/math';
import { habitat, patch } from './haruna-ecotopes';
import type { Hillside } from './haruna-earth';
import type { Knot } from './haruna-sweep';
import type { Point } from './mesh-batch';

export const scarpStart = 1352;
export const scarpEnd = 1408;

// Selected DEM5A cells [x, z, direction, m²]. D8 ends at the road mask.
// Only the tributary at 411 m enters AND leaves its cell diagonally.
// docs/data/av/haruna-493/reference.md distinguishes the inferred edges.
const catchments = [
  [326.52, -186.45, 'turn', 3372],
  [353.44, -194.11, 'S', 191],
  [364.97, -197.94, 'turn', 191],
  [372.67, -197.94, 'S', 191],
  [376.51, -201.76, 'S', 177],
  [411.12, -209.42, 'SE', 663],
  [414.96, -209.42, 'S', 339],
  [418.81, -209.42, 'S', 515],
  [434.19, -213.25, 'S', 162],
] as const;

export function weathering([x, y, z]: Point) {
  const site = habitat(x, z);
  const pocket = patch(x, y, 1.37) + 0.42 * patch(z, x, 0.54);
  const fissure = patch(x, y, 0.23);
  let wash = 0,
    rim = 0;
  for (const [u, v, direction, area] of catchments) {
    if (Math.abs(x - u) > 6) continue;
    const strength = Math.min(1, Math.sqrt(area / 700));
    const axis = direction === 'S' ? u : u + clamp(z - v, direction === 'SE' ? -3.84 : 0, 3.84);
    const d = Math.abs(x - axis + 0.17 * pocket + 0.044 * fissure);
    const width = 0.16 + 0.36 * strength;
    const core = smoothstep(width, 0.04, d);
    wash = Math.max(wash, strength * core);
    rim = Math.max(rim, strength * (1 - core) * smoothstep(width + 0.91, width, d));
  }
  const hollow = smoothstep(0.05, 0.39, site.runoff);
  const damp = Math.min(1, 0.64 * site.wet + 0.31 * hollow + rim);
  const rib = smoothstep(-0.29, 0.54, 0.47 * site.cliff + site.ridge + pocket - 0.51 * hollow);
  return { wash, damp, rib, pocket, fissure };
}

// Subdivide the four exposed strips between the gravel shelf and the
// buried return. Keep every original boundary segment, including the two
// ends which butt against the ordinary 3 m chords. No change to the DEM.
export const faceSteps = [0.21, 0.52, 0.79, 1] as const;
const across = 100,
  along = 20,
  stride = across + 1;
export const scarpLength = (scarpEnd - scarpStart) * 3;
export const scarpWidth = 5.9;

export function scarpSurface(
  section: (i: number) => readonly Knot[],
  hill: Pick<Hillside, 'ground'>,
) {
  const rows = (scarpEnd - scarpStart) * along;
  const count = (rows + 1) * stride;
  const xyz = new T.BufferAttribute(new Float32Array(count * 3), 3);
  const colors = new T.BufferAttribute(new Float32Array(count * 3), 3);
  const uv = new T.BufferAttribute(new Float32Array(count * 2), 2);
  const indices = new Uint32Array(rows * across * 6);
  const soil = new T.Color(0x84694c),
    stone = new T.Color(0x72695a);
  const moss = new T.Color(0x566432),
    stain = new T.Color(0x433d34);
  const tint = new T.Color(),
    blend = new T.Color();
  const columns = Array.from({ length: stride }, (_, j) => {
    const v = j / across;
    const step = faceSteps.findIndex((s) => s >= v);
    const start = faceSteps[step - 1] ?? 0;
    return { j, v, l: step + 3, t: (v - start) / (faceSteps[step]! - start) };
  });
  let cursor = 0;
  for (let i = 0; i <= rows; i++) {
    const k = Math.min(scarpEnd - 1, scarpStart + Math.floor(i / along));
    const a = section(k),
      b = section(k + 1);
    const u = i / along - (k - scarpStart);
    const reach = smoothstep(0, 2 * along, Math.min(i, rows - i));
    for (const { j, v, l, t } of columns) {
      const at = (get: (knot: Knot) => number) =>
        lerp(lerp(get(a[l]!), get(a[l + 1]!), t), lerp(get(b[l]!), get(b[l + 1]!), t), u);
      const x = at((p) => p[0][0]),
        y = at((p) => p[0][1]),
        z = at((p) => p[0][2]);
      const { wash, damp, rib, pocket, fissure } = weathering([x, y, z]);
      const fade = reach * smoothstep(0, 0.065, v) * smoothstep(1, 0.85, v);
      const toe = smoothstep(0.28, 0.04, v);
      const seam = patch(x * 0.48, y + 0.19 * x + 0.12 * pocket, 0.34);
      // Exposed rock/soil on the approach to the next bend shares the
      // cut's existing triangles. The bands follow interrupted fractures
      // and the weathered ribs, not a row of detached polygonal stones.
      const exit =
        smoothstep(1388, 1396, scarpStart + i / along) *
        smoothstep(scarpEnd, 1403, scarpStart + i / along);
      const strata = patch(x * 0.32, y + 0.13 * x + 0.3 * pocket, 0.21);
      const exposed =
        exit *
        smoothstep(0.32, 0.76, rib) *
        smoothstep(-0.16, 0.38, strata) *
        (1 - wash) *
        (1 - 0.55 * damp);
      const rise =
        fade *
        (0.095 * pocket +
          0.044 * fissure +
          0.086 * rib * seam +
          toe * (0.085 + 0.092 * damp) -
          wash * (0.24 - toe * 0.12) +
          0.055 * exposed);
      const m = i * stride + j;
      xyz.setXYZ(m, x, y + rise, z);
      uv.setXY(
        m,
        at((p) => p[1]),
        at((p) => p[2]) + rise * 0.17,
      );
      tint
        .copy(soil)
        .lerp(stone, rib)
        .lerp(moss, smoothstep(0.23, 0.91, damp + 0.24 * pocket + 0.21 * fissure))
        .lerp(stain, Math.min(1, wash + 0.21 * damp))
        .lerp(blend.setHex(0x827d6b), 0.67 * exposed);
      tint.multiplyScalar(
        Math.max(0.31, 0.93 + 0.23 * pocket + 0.19 * seam + 0.15 * fissure - 0.22 * damp),
      );
      if (fade < 1) {
        const pigment = (channel: 'r' | 'g' | 'b') =>
          at((p) => blend.setHex(p[4] ?? 0x685939)[channel] * p[3]);
        tint.lerp(blend.setRGB(pigment('r'), pigment('g'), pigment('b')), 1 - fade);
      }
      colors.setXYZ(m, tint.r, tint.g, tint.b);
      if (i === rows || j === across) continue;
      indices.set([m, m + stride, m + stride + 1, m, m + stride + 1, m + 1], cursor);
      cursor += 6;
    }
  }
  const geometry = new T.BufferGeometry();
  geometry.setAttribute('position', xyz);
  geometry.setAttribute('color', colors);
  geometry.setAttribute('uv', uv);
  geometry.setIndex(new T.BufferAttribute(indices, 1));
  geometry.computeVertexNormals();

  // Coordinates are metres along the cut and nominal metres up its
  // horizontal run. Sample the actual emitted diagonal on each side.
  function seat(s: number, r: number): Point {
    const u = clamp((s * along) / 3, 0, rows),
      v = clamp((r * across) / scarpWidth, 0, across);
    const i = Math.min(rows - 1, Math.floor(u)),
      j = Math.min(across - 1, Math.floor(v));
    const du = u - i,
      dv = v - j,
      a = i * stride + j;
    const b = a + (du > dv ? stride : 1),
      c = a + stride + 1;
    const mix = (k: number) =>
      xyz.getComponent(a, k) * (1 - Math.max(du, dv)) +
      xyz.getComponent(b, k) * Math.abs(du - dv) +
      xyz.getComponent(c, k) * Math.min(du, dv);
    const x = mix(0),
      z = mix(2);
    return [x, Math.max(mix(1), hill.ground(x, z)), z];
  }
  // Use the strongest contact only. Overlapping leaves share one shadow.
  const shadow = new Float32Array(count);
  function contact(s: number, r: number, radius: number, depth: number) {
    const u = (s * along) / 3,
      v = (r * across) / scarpWidth;
    const du = (radius * along) / 3,
      dv = (depth * across) / scarpWidth;
    for (let i = Math.max(1, Math.ceil(u - du)); i <= Math.min(rows - 1, u + du); i++)
      for (let j = Math.max(1, Math.ceil(v - dv)); j <= Math.min(across - 1, v + dv); j++) {
        const a = i * stride + j;
        const d = ((i - u) / du) ** 2 + ((j - v) / dv) ** 2;
        const shade = 0.58 * smoothstep(1, 0, d);
        if (shade <= shadow[a]!) continue;
        const f = (1 - shade) / (1 - shadow[a]!);
        shadow[a] = shade;
        colors.setXYZ(a, colors.getX(a) * f, colors.getY(a) * f, colors.getZ(a) * f);
      }
  }
  return { geometry, seat, contact };
}
export type Scarp = ReturnType<typeof scarpSurface>;
