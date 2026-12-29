import * as T from 'three';
import { SeededRng, smoothstep } from '../shared/math';
import type { Knot, StripMesh } from './haruna-sweep';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';

// The inn kit has different bay widths, stone sizes and roof pitches.
// Use the actual face of each panel for metre-scale rain tracks. Recesses
// darken under the first ledge and the granite beds collect splashback.
export function rain(geo: T.BufferGeometry) {
  const pos = geo.getAttribute('position'),
    normal = geo.getAttribute('normal');
  const colors = geo.getAttribute('color');
  const uv = new Float32Array(pos.count * 2);
  for (let j = 0; j < pos.count; j++) {
    const x = pos.getX(j),
      y = pos.getY(j),
      z = pos.getZ(j);
    const vertical = Math.abs(normal.getY(j)) < 0.63;
    const end = vertical && Math.abs(normal.getX(j)) > 0.67;
    uv[j * 2] = (end ? z : x) / 2.34;
    uv[j * 2 + 1] = (vertical ? y : z) / 2.71;
    const base = smoothstep(-0.91, 1.39, y);
    const under = vertical && y > 0 && x > -0.49 && x < 0.12 ? 0.89 : 1;
    const value = (0.83 + 0.39 * base) * under;
    colors.setXYZ(
      j,
      Math.min(1, colors.getX(j) * value),
      Math.min(1, colors.getY(j) * value),
      Math.min(1, colors.getZ(j) * value),
    );
  }
  geo.setAttribute('uv', new T.BufferAttribute(uv, 2));
}

// Local positions follow the two granite beds in tools/av/haruna/garden.py.
// Keep the lantern and sill visible around the front corners of each house.
export function azaleas(
  matrix: T.Matrix4,
  stands: ReturnType<typeof grove>,
  field: ReturnType<typeof relief>,
) {
  const p = new T.Vector3(),
    size = new T.Vector3().setFromMatrixScale(matrix);
  const rng = new SeededRng(39304 + Math.floor(Math.abs(matrix.elements[12]!) * 319));
  for (const side of [-1, 1]) {
    for (let i = 0; i < 12; i++) {
      const r = -0.41 + i * 0.715 + rng.range(-0.18, 0.18);
      p.set(r, 0.99, side * rng.range(6.36, 6.57)).applyMatrix4(matrix);
      const w = rng.range(1.23, 1.92) * size.x;
      if (field.closest(p.x, p.z).d < w * 0.5 + 0.65) continue;
      const coral = Math.cos(1.74 * r + side * 2.31) + rng.range(-0.49, 0.49);
      const tone =
        coral > 0.93 ? 0xb55f36 : coral > 0.31 ? 0x969337 : coral > -0.24 ? 0x648334 : 0x556733;
      stands.hazel.push({
        center: [p.x, p.y, p.z],
        yaw: rng.range(0, 6.28),
        size: [w, size.y * rng.range(0.85, 1.38), w],
        color: tone,
      });
    }
  }
}

// The granite boxes finish at -1.49 m in the house frame. A downhill
// garden can project beyond the masonry under the main rooms. Extend
// each bed to the lowest sampled point along its own outside corners.
export function courses(matrix: T.Matrix4, field: ReturnType<typeof relief>, side: number) {
  const point = new T.Vector3(),
    scale = new T.Vector3().setFromMatrixScale(matrix);
  let drop = 0,
    clearance = Infinity;
  for (let i = 0; i <= 27; i++)
    for (const z of [5.73, 6.77]) {
      point.set(-1.05 + (i * 9.2) / 27, -1.49, z * side).applyMatrix4(matrix);
      const ground = field.ground(point.x, point.z);
      if (!Number.isFinite(ground)) continue;
      drop = Math.max(drop, point.y - ground);
      clearance = Math.min(clearance, field.closest(point.x, point.z).d);
    }
  return { count: Math.ceil((drop + 0.39) / (0.43 * scale.y)), drop, clearance };
}

export function footing(rock: StripMesh, matrix: T.Matrix4, field: ReturnType<typeof relief>) {
  const q = new T.Vector3();
  for (const side of [-1, 1]) {
    const { count } = courses(matrix, field, side);
    for (let j = 0; j < count; j++) {
      const y = -1.45 - 0.43 * j;
      // Return both corners and offset every other course. The dark grout
      // sits behind the face so that the slope cannot show through.
      function wall(start: number, end: number, fixed: number, cap: boolean) {
        const at = (u: number, h: number, depth: number, light: number): Knot => {
          q.set(cap ? fixed + depth : u, h, side * (cap ? u : fixed + depth)).applyMatrix4(matrix);
          return [[q.x, q.y, q.z], u * 0.47, h * 0.51, light];
        };
        const block = (
          a: number,
          b: number,
          height: number,
          tint: number,
          relief: number,
          light: number,
        ) => {
          rock.face(
            tint,
            at(a, y, relief, light),
            at(b, y, relief, light),
            at(b, y - height, relief, light * 0.77),
            at(a, y - height, relief, light * 0.77),
          );
        };
        const sign = cap && fixed < 0 ? -1 : 1;
        block(start, end, 0.433, 0x423b35, -0.024 * sign, 0.83);
        for (let a = start - (j % 2) * 0.51; a < end; a += 1.03) {
          const q = Math.sin(j * 3.8 + a * 5.1 + side * 2.21);
          block(
            Math.max(start, a + 0.009),
            Math.min(end, a + 1.02),
            0.414,
            q > 0.1 ? 0x7b7368 : 0x675f56,
            sign * (0.018 + 0.011 * q),
            0.98 + 0.135 * q,
          );
        }
      }
      wall(-1.05, 8.15, 6.77, false);
      for (const x of [-1.05, 8.15]) wall(5.73, 6.79, x, true);
    }
  }
}
