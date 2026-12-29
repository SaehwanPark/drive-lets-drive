import * as T from 'three';
import type { Point } from './mesh-batch';

export type Knot = readonly [Point, number, number, number, (number | undefined)?];

// Keep metre UVs along the seam, even when the strip climbs or follows a
// radius. Quads may have independent end colours but share the same edge.
export class StripMesh {
  private readonly p: number[] = [];
  private readonly c: number[] = [];
  private readonly uv: number[] = [];
  private readonly indices: number[] = [];
  private readonly color = new T.Color();

  face(tint: number, ...corners: Knot[]) {
    const first = this.p.length / 3;
    for (const [p, u, v, value, pigment] of corners) {
      this.color.setHex(pigment ?? tint);
      this.p.push(...p);
      this.uv.push(u, v);
      this.c.push(this.color.r * value, this.color.g * value, this.color.b * value);
    }
    for (let i = 2; i < corners.length; i++) this.indices.push(first, first + i - 1, first + i);
  }

  strand(points: Point[], thickness: number, tint: number, n = 6) {
    const u = new T.Vector3(),
      v = new T.Vector3(),
      axis = new T.Vector3();
    let last: Knot[] | undefined;
    let s = 0;
    for (const [i, p] of points.entries()) {
      const before = points[Math.max(i - 1, 0)]!,
        after = points[Math.min(i + 1, points.length - 1)]!;
      axis.set(after[0] - before[0], after[1] - before[1], after[2] - before[2]).normalize();
      s += Math.hypot(p[0] - before[0], p[1] - before[1], p[2] - before[2]);
      if (!i) u.set(Math.abs(axis.y) > 0.9 ? 1 : 0, Math.abs(axis.y) > 0.9 ? 0 : 1, 0);
      v.crossVectors(axis, u).normalize();
      u.crossVectors(v, axis);
      const ring: Knot[] = [];
      for (let j = 0; j <= n; j++) {
        const a = (j * 2 * Math.PI) / n;
        const x = thickness * Math.cos(a),
          y = thickness * Math.sin(a);
        ring.push([
          [p[0] + u.x * x + v.x * y, p[1] + u.y * x + v.y * y, p[2] + u.z * x + v.z * y],
          s,
          j / n,
          0.83 + 0.12 * Math.cos(a),
        ]);
        if (last && j) this.face(tint, last[j - 1]!, last[j]!, ring[j]!, ring[j - 1]!);
      }
      last = ring;
    }
  }
  geometry() {
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(this.p, 3));
    g.setAttribute('color', new T.Float32BufferAttribute(this.c, 3));
    g.setAttribute('uv', new T.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.indices);
    g.computeVertexNormals();
    return g;
  }
}
