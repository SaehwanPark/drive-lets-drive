import * as T from 'three';
import { SeededRng, smoothstep } from '../shared/math';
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
