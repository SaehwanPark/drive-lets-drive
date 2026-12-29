import * as THREE from 'three';
import {
  frontagePalette,
  shopHeight,
  storeys,
  windowCount,
  type BlockDesign,
} from './block-design';
import type { MeshBatch } from './mesh-batch';
import type { Placement } from './nearby-instances';
import type { Front } from './shop-glass';

// All projections start above the shop fascia. The existing glass plane
// continues down to the pavement, including on the two corner returns.
export function stoneFront(
  b: BlockDesign,
  length: number,
  yaw: number,
  at: Front,
  trim: Placement[],
  carving?: MeshBatch,
) {
  const finish = b.frontage!;
  const { field, edge, trim: cap, shadow, stride } = frontagePalette[finish];
  const bays = windowCount(b, length);
  const floors = storeys(b, shopHeight);
  const pitch = length / bays;
  const top = b.heightM;
  const rise = (top - shopHeight) / floors;
  const course = (floor: number) => shopHeight + floor * rise;
  const axis = (index: number) => index * pitch - length / 2;
  function band(
    x: number,
    y: number,
    width: number,
    height: number,
    projection: number,
    color: number,
  ) {
    trim.push({
      center: at(x, y, projection / 2 - 0.013),
      size: [width, height, projection + 0.026],
      yaw,
      color,
    });
  }
  function ledge(y: number, height: number, depth: number) {
    band(0, y - height * 0.62, length + depth * 1.42, height * 0.44, depth * 0.72, shadow);
    band(0, y, length + depth * 1.87, height * 0.89, depth, edge);
    band(0, y + height * 0.39, length + depth * 1.96, height * 0.245, depth + 0.054, cap);
  }
  function pier(x: number, from: number, to: number, width: number, depth: number, color: number) {
    band(x, (from + to) / 2, width, to - from, depth, color);
    for (const s of [-1, 1])
      band(x + s * width * 0.36, (from + to) / 2, 0.081, to - from, depth + 0.041, cap);
  }
  function radialMoulding(x: number, y: number, radius: number, stop: number) {
    if (!carving) return;
    const ring = (inner: number, outer: number, z: number, tint: number, a: number, span: number) =>
      carving.add(
        new THREE.RingGeometry(inner, outer, Math.max(3, Math.ceil(span * 8)), 1, a, span)
          .rotateY(yaw)
          .translate(...at(x, y, z)),
        tint,
      );
    const a = Math.PI / 2 - stop;
    // Return both rims to the wall. Only the last few centimetres of
    // the raised key blocks extend beyond this stone bed.
    for (let j = 0; j < 18; j++) {
      const u = a + (2 * stop * j) / 18;
      const v = a + (2 * stop * (j + 1)) / 18;
      const p = (angle: number, r: number, z: number) =>
        at(x + r * Math.cos(angle), y + r * Math.sin(angle), z);
      const outer = radius + 0.312,
        inner = radius - 0.09;
      carving.quad(edge, p(u, outer, 0), p(v, outer, 0), p(v, outer, 0.119), p(u, outer, 0.119));
      carving.quad(shadow, p(v, inner, 0), p(u, inner, 0), p(u, inner, 0.119), p(v, inner, 0.119));
    }
    ring(radius - 0.09, radius + 0.312, 0.119, shadow, a, 2 * stop);
    for (let i = 0; i < 9; i++)
      ring(
        radius,
        radius + 0.261,
        0.179,
        i % 2 ? edge : cap,
        a + (i * 2 * stop) / 9,
        (2 * stop) / 9 - 0.012,
      );
    ring(radius + 0.26, radius + 0.32, 0.231, cap, a, 2 * stop);
    band(x, y + radius + 0.123, 0.362, 0.538, 0.413, cap);
  }
  // A two-storey arcade with paired shafts at the west corner. The
  // curved stone frames the second row of lights above the shop windows.
  function arcade() {
    const spring = course(1.547);
    ledge(course(2.066), 0.442, 0.793);
    for (let i = 0; i <= bays; i++) {
      const x = axis(i);
      const grouped = i % stride === 0 || i === bays;
      const width = grouped ? 0.86 : 0.444;
      pier(x, course(0.07), spring, width, grouped ? 0.567 : 0.321, edge);
      for (const y of [course(0.113), spring - 0.069]) {
        band(x, y, width + 0.232, 0.33, 0.676, cap);
        band(x, y - 0.196, width + 0.124, 0.088, 0.59, shadow);
      }
      if (i === bays) break;
      const cx = axis(i + 0.5);
      radialMoulding(cx, spring, pitch * 0.372, Math.PI / 2);
      band(cx, course(1), pitch - 0.4, 0.364, 0.314, shadow);
      band(cx, course(1.034), pitch - 0.32, 0.162, 0.456, cap);
      for (let j = 2; j < floors - 1; j++) {
        band(cx, course(j + 0.131), pitch * 0.795, 0.188, 0.29, edge);
        if (j === 2 || j === floors - 2) {
          band(cx, course(j + 0.886), pitch * 0.788, 0.196, 0.343, cap);
          for (const s of [-1, 1])
            band(cx + s * pitch * 0.302, course(j + 0.817), 0.211, 0.407, 0.276, edge);
        }
      }
      if (grouped) pier(x, course(2.16), course(floors - 1), 0.69, 0.45, edge);
    }
    ledge(course(floors - 1), 0.26, 0.51);
  }
  function bronze() {
    ledge(course(1.048), 0.234, 0.901);
    for (let i = 0; i <= bays; i++) {
      const x = axis(i);
      const main = i % stride === 0 || i === bays;
      const depth = main ? 0.872 : 0.455;
      band(x, (top + shopHeight) / 2, main ? 0.337 : 0.111, top - shopHeight, depth, shadow);
      band(
        x,
        (top + shopHeight) / 2,
        main ? 0.164 : 0.068,
        top - shopHeight,
        depth + 0.047,
        main ? cap : edge,
      );
      if (i === bays || !main) continue;
      const w = Math.min(stride, bays - i) * pitch;
      for (let j = 2; j < floors; j++) {
        band(x + w / 2, course(j), w - 0.264, 0.407, 0.202, shadow);
        band(x + w / 2, course(j + 0.051), w - 0.329, 0.081, 0.319, edge);
      }
    }
  }
  function granite() {
    ledge(course(2), 0.398, 0.754);
    ledge(course(floors - 2), 0.31, 0.581);
    for (let i = 0; i <= bays; i++) {
      const x = axis(i);
      if (i % stride === 0 || i === bays) {
        pier(x, course(0.04), top - 0.52, 0.756, 0.467, edge);
        for (const s of [-1, 0, 1]) {
          const h = s === 0 ? 0.48 : 0.899;
          band(x + s * 0.211, top - h - 1.08, 0.129, 2.159, 0.616, cap);
          band(x + s * 0.211, course(1.08), 0.095, 5.938, 0.531, shadow);
        }
      }
      if (i === bays) break;
      for (let j = 1; j < floors; j++) {
        band(axis(i + 0.5), course(j), pitch * 0.726, 0.744, 0.083, shadow);
        band(axis(i + 0.5), course(j + 0.084), pitch * 0.818, 0.126, 0.337, cap);
      }
    }
  }
  function brownstone() {
    ledge(course(1.1), 0.269, 0.477);
    for (let i = 0; i < bays; i++) {
      const x = axis(i + 0.5);
      if (i % stride === 0) {
        pier(axis(i), course(0.08), top - 0.35, 0.524, 0.356, field);
        for (let j = 0; j < floors; j++) band(axis(i), course(j + 0.49), 0.637, 0.419, 0.432, edge);
      }
      for (let j = 0; j < floors; j++) {
        band(x, course(j + 0.131), pitch * 0.729, 0.166, 0.31, cap);
        if (j < 3 || j === floors - 1) radialMoulding(x, course(j + 0.543), pitch * 0.401, 0.989);
        else band(x, course(j + 0.881), pitch * 0.764, 0.146, 0.241, edge);
      }
    }
  }
  ({ arcade, bronze, granite, brownstone })[finish]();
  ledge(top - 0.311, 0.404, 0.722);
  for (let i = 0; i < bays; i++) band(axis(i + 0.5), top - 0.68, pitch * 0.35, 0.395, 0.472, edge);
}
