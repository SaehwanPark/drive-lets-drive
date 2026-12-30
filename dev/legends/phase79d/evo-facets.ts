// Archive only. Keep all four surveyed vertices and the same frozen ray.
// Compare the actual triangle hit with the bilinear patch across that quad.
import assert from 'node:assert/strict';
import { Matrix3, type Ray, Vector3 } from 'three';

export function bilinearDistance(ray: Ray, points: Vector3[], k: number, t: number) {
  // The ribbon indices are A B C, A C D. S = A + u AB + v AD + uv (BC-AD).
  const a = points[k]!,
    b = points[k + 1]!,
    ab = b.clone().sub(a),
    ad = points[k + 5]!.clone().sub(a),
    twist = points[k + 2]!.clone().sub(b).sub(ad);
  const residual = (u: number, v: number) =>
    ray
      .at(t, new Vector3())
      .sub(a)
      .addScaledVector(ab, -u)
      .addScaledVector(ad, -v)
      .addScaledVector(twist, -u * v);
  let u = 0.5,
    v = 0.5;
  for (let j = 0; j < 5; j++) {
    const x = ab.clone().addScaledVector(twist, v);
    const y = ad.clone().addScaledVector(twist, u);
    const z = ray.direction;
    const m = new Matrix3().set(x.x, y.x, -z.x, x.y, y.y, -z.y, x.z, y.z, -z.z);
    const delta = residual(u, v).applyMatrix3(m.invert());
    u += delta.x;
    v += delta.y;
    t += delta.z;
  }
  assert(u >= 0 && v >= 0 && u <= 1 && v <= 1 && residual(u, v).length() < 1e-9);
  return t;
}

type Pair = [number, number];
const add = (x: Pair, v: Pair, h: number): Pair => [x[0] + v[0] * h, x[1] + v[1] * h];

// Diagnostic only. Integrate a continuous massless rear strut against the
// sampled travel, without feeding forces back into the chassis or the road.
export function rebound(rows: ((key: string) => number)[], geometryOnly: boolean) {
  let x: Pair = [rows[0]!('rlStroke'), rows[0]!('rrStroke')];
  const travel = (v: (typeof rows)[number]): Pair => {
    const d = (w: string) => (geometryOnly ? 0.159 - v(w + 'Length') : v(w + 'Travel'));
    assert(v('rlHit') && v('rrHit'));
    return [d('rl'), d('rr')];
  };
  let prev = travel(rows[0]!);
  let maxErrorMm = 0,
    free = 0,
    overlap = 0,
    withoutBoost = 0;
  for (const row of rows.slice(1)) {
    const next = travel(row);
    const slope = (at: Pair, t: number): Pair => {
      function side(i: 0 | 1) {
        const d = prev[i] * (1 - t) + next[i] * t;
        const n = 320000 * Math.max(0, d - at[i]) - 248000 * at[i] + 21000 * (at[1 - i]! - at[i]);
        return n / (n >= 0 ? 7350 : 8960);
      }
      return [side(0), side(1)];
    };
    // Piecewise linear interpolation and four RK4 substeps per 120 Hz sample.
    const h = 1 / 480;
    for (let j = 0; j < 4; j++) {
      const k1 = slope(x, j / 4),
        k2 = slope(add(x, k1, h / 2), (j + 0.5) / 4),
        k3 = slope(add(x, k2, h / 2), (j + 0.5) / 4),
        k4 = slope(add(x, k3, h), (j + 1) / 4);
      const mean = (i: 0 | 1) => (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) / 6;
      x = add(x, [mean(0), mean(1)], h);
    }
    prev = next;
    maxErrorMm = Math.max(maxErrorMm, Math.abs(x[1] - row('rrStroke')) * 1000);
    if (x[1] >= next[1]) {
      free++;
      if (!row('rrLoad')) overlap++;
      if (!row('boostRequest')) withoutBoost++;
    }
  }
  return { geometryOnly, free, overlap, withoutBoost, maxErrorMm };
}
