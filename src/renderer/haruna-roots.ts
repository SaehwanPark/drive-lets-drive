import * as T from 'three';
import { smoothstep } from '../shared/math';
import type { Disposable } from './mesh-batch';
import type { Hillside } from './haruna-earth';

type Stem = { matrix: T.Matrix4; wood: T.Color };

// Split only triangles touching the buttress. The ring shared with the
// standing part stays at the exact authored vertex and normal. A single
// origin cannot seat a metre-wide flare on a steep cut.
export function seatRoots(
  source: T.BufferGeometry,
  form: number,
  cells: Map<number, Stem[]>,
  hill: Hillside,
  scene: T.Scene,
  bark: T.Material,
  resources: Disposable[],
) {
  const rise = form < 10 ? 0.84 : form < 14 ? 0.34 : 0.071;
  const position = source.getAttribute('position'),
    colors = source.getAttribute('color');
  const normals = source.getAttribute('normal'),
    map = source.getAttribute('uv');
  const original = source.index!;
  const trunk: number[] = [],
    root: number[] = [],
    vertices: number[] = [];
  const index = new Map<number, number>();
  for (let i = 0; i < original.count; i += 3) {
    const a = original.getX(i),
      b = original.getX(i + 1),
      c = original.getX(i + 2);
    if (Math.min(position.getY(a), position.getY(b), position.getY(c)) >= rise) {
      trunk.push(a, b, c);
      continue;
    }
    for (const k of [a, b, c]) {
      if (!index.has(k)) {
        index.set(k, vertices.length);
        vertices.push(k);
      }
      root.push(index.get(k)!);
    }
  }
  const upper = source.clone().setIndex(trunk);
  resources.push(upper);
  const p = new T.Vector3(),
    n = new T.Vector3();
  const normal = new T.Matrix3();
  for (const group of cells.values()) {
    const count = vertices.length * group.length;
    const xyz = new Float32Array(count * 3),
      rgb = new Float32Array(count * 3);
    const axis = new Float32Array(count * 3),
      uv = new Float32Array(count * 2);
    const faces = new Uint32Array(root.length * group.length);
    for (const [i, { matrix, wood }] of group.entries()) {
      const base = vertices.length * i;
      normal.getNormalMatrix(matrix);
      for (const [j, k] of vertices.entries()) {
        const v = base + j;
        const amount = smoothstep(rise, 0, position.getY(k));
        p.fromBufferAttribute(position, k).applyMatrix4(matrix);
        n.fromBufferAttribute(normals, k).applyNormalMatrix(normal);
        if (amount > 0) {
          const ground = hill.ground(p.x, p.z);
          if (Number.isFinite(ground)) {
            p.y += amount * (ground - matrix.elements[13]! - 0.018);
            // Transform the authored normal through the same shear.
            const w = (amount * n.y) / 0.18;
            const dx = hill.ground(p.x + 0.09, p.z) - hill.ground(p.x - 0.09, p.z);
            const dz = hill.ground(p.x, p.z + 0.09) - hill.ground(p.x, p.z - 0.09);
            if (Number.isFinite(dx + dz)) n.set(n.x - w * dx, n.y, n.z - w * dz).normalize();
          }
        }
        p.toArray(xyz, v * 3);
        n.toArray(axis, v * 3);
        const f = 1 - amount * 0.22;
        rgb[v * 3] = f * colors.getX(k) * wood.r;
        rgb[v * 3 + 1] = f * colors.getY(k) * wood.g;
        rgb[v * 3 + 2] = f * colors.getZ(k) * wood.b;
        uv[v * 2] = map.getX(k);
        uv[v * 2 + 1] = map.getY(k);
      }
      for (let j = 0; j < root.length; j++) faces[i * root.length + j] = base + root[j]!;
    }
    const geo = new T.BufferGeometry();
    geo.setAttribute('position', new T.BufferAttribute(xyz, 3));
    geo.setAttribute('color', new T.BufferAttribute(rgb, 3));
    geo.setAttribute('normal', new T.BufferAttribute(axis, 3));
    geo.setAttribute('uv', new T.BufferAttribute(uv, 2));
    geo.setIndex(new T.BufferAttribute(faces, 1));
    const roots = new T.Mesh(geo, bark);
    roots.name = 'Haruna roots ' + form;
    roots.castShadow = roots.receiveShadow = true;
    scene.add(roots);
    resources.push(geo);
  }
  return upper;
}
