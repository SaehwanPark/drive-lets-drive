import * as THREE from 'three';
import { lerp } from '../shared/math';
import type { relief } from './circuit-relief';

// Visual patches only. Split every polygon at both the grid edges and
// the shared terrain diagonal before lifting it to the actual triangle.
// This leaves the grass and collision meshes untouched even on steep cuts.
export type Plot = readonly [x: number, z: number];
type Field = ReturnType<typeof relief>;
function clip(points: Plot[], distance: (q: Plot) => number) {
  const inside: Plot[] = [];
  for (let i = 0; i < points.length; i++) {
    const a = points[i]!,
      b = points[(i + 1) % points.length]!;
    const u = distance(a),
      v = distance(b);
    if (u >= 0) inside.push(a);
    if (u * v < 0) {
      const t = u / (u - v);
      inside.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t)]);
    }
  }
  return inside;
}

export function earthwork(field: Field) {
  const position: number[] = [],
    colors: number[] = [],
    uv: number[] = [],
    idx: number[] = [];
  const colour = new THREE.Color();
  const n = field.spacing;
  const append = (poly: Plot[], lift: number) => {
    if (poly.length < 3) return;
    const heights = poly.map(([x, z]) => field.ground(x, z));
    if (!heights.every(Number.isFinite)) return;
    const a = poly[0]!,
      first = position.length / 3;
    for (let i = 1; i < poly.length - 1; i++) {
      const b = poly[i]!,
        c = poly[i + 1]!;
      const area = (b[1] - a[1]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[1] - a[1]);
      if (Math.abs(area) < 1e-5) continue;
      if (area > 0) idx.push(first, first + i, first + i + 1);
      else idx.push(first, first + i + 1, first + i);
    }
    for (const [i, [x, z]] of poly.entries()) {
      const y = heights[i]!;
      position.push(x, y + lift, z);
      colors.push(colour.r, colour.g, colour.b);
      uv.push((x + 0.217 * z) / 6.9, (z - 0.217 * x + 0.35 * y) / 7.6);
    }
  };
  return {
    quad(a: Plot, b: Plot, c: Plot, d: Plot, tint: number, lift = 0.018) {
      colour.setHex(tint);
      const p = [a, b, c, d];
      const xx = p.map((q) => q[0]),
        zz = p.map((q) => q[1]);
      const x0 = Math.floor(Math.min(...xx) / n) * n,
        z0 = Math.floor(Math.min(...zz) / n) * n;
      const x1 = Math.max(...xx),
        z1 = Math.max(...zz);
      for (let x = x0; x < x1; x += n) {
        const column = clip(
          clip(p, (q) => q[0] - x),
          (q) => x + n - q[0],
        );
        if (column.length < 3) continue;
        for (let z = z0; z < z1; z += n) {
          const cell = clip(
            clip(column, (q) => q[1] - z),
            (q) => z + n - q[1],
          );
          if (cell.length < 3) continue;
          const diag = x + z + n;
          append(
            clip(cell, (q) => diag - q[0] - q[1]),
            lift,
          );
          append(
            clip(cell, (q) => q[0] + q[1] - diag),
            lift,
          );
        }
      }
    },
    build() {
      const bed = new THREE.BufferGeometry();
      bed.setAttribute('position', new THREE.Float32BufferAttribute(position, 3));
      bed.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
      bed.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      bed.setIndex(idx);
      bed.computeVertexNormals();
      return bed;
    },
  };
}
export type Earthwork = ReturnType<typeof earthwork>;
