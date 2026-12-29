import * as THREE from 'three';
import type { MeshBatch, Point } from './mesh-batch';

// Old turning circles and pull-offs outside the scored lane. These marks
// stay flat so free practice can cross the whole apron.
export function exerciseMarks(b: MeshBatch) {
  const ivory = 0xcec7af,
    old = 0x8d8c7e,
    amber = 0xe29f38;
  function patch(
    x: number,
    z: number,
    width: number,
    length: number,
    tint = ivory,
    yaw = 0,
    height = 0.009,
  ) {
    b.add(
      new THREE.PlaneGeometry(width, length)
        .rotateX(-Math.PI / 2)
        .rotateY(yaw)
        .translate(x, height, z),
      tint,
    );
  }
  function arc(
    x: number,
    z: number,
    r: number,
    start: number,
    end: number,
    width: number,
    tint: number,
    dashed = false,
  ) {
    const count = Math.ceil((Math.abs(end - start) * r) / 1.42);
    const at = (i: number, d: number): Point => {
      const a = start + ((end - start) * i) / count;
      return [x + Math.cos(a) * d, 0.007, z + Math.sin(a) * d];
    };
    for (let i = 0; i < count; i++) {
      if (dashed && i % 4 === 2) continue;
      b.quad(tint, at(i, r), at(i + 1, r), at(i + 1, r + width), at(i, r + width));
    }
  }
  // Set-out grid, clear of the first pair of cones.
  for (const side of [-1, 1]) {
    patch(210 + side * 2.04, 290, 0.18, 6.6);
    patch(210 + side * 1.45, 286.7, 1.34, 0.27);
    patch(210 + side * 3.72, 282.4, 1.26, 0.16);
    for (let row = 0; row < 7; row++) {
      const z = 266 - row * 9.5;
      patch(210 + side * 11.8, z, 5.8, 0.12, old);
      patch(210 + side * 8.95, z + 1, 0.12, 2, old);
    }
    for (let j = 0; j < 5; j++) {
      const z = 91 - j * 36.5,
        x = 210 + side * 31;
      arc(x, z, 14.6, -Math.PI, Math.PI, 0.14, old, true);
      arc(x, z, 9.4, -Math.PI, Math.PI, 0.105, old);
      patch(x, z, 3.6, 0.117, old);
      patch(x, z, 0.117, 3.6, old);
    }
  }
  // Inside the two 24 m radius turns, paired arc and radial paint.
  for (const [x, z, start] of [
    [186, -116, -Math.PI / 2],
    [114, -164, Math.PI / 2],
    [66, -307, -Math.PI / 2],
  ] as const) {
    arc(x, z, 10.94, start, start + Math.PI / 2, 0.16, ivory);
    arc(x, z, 14.26, start, start + Math.PI / 2, 0.13, amber);
    for (let i = 0; i < 10; i++) {
      const a = start + (Math.PI * (i + 0.5)) / 20;
      patch(x + 12.61 * Math.cos(a), z + 12.61 * Math.sin(a), 2.88, 0.235, ivory, -a);
    }
  }
  // Outer circle of the S and the tangent at the western pickup point.
  for (const r of [26.2, 30.2, 34.2])
    arc(101, -247, r, Math.PI * 0.73, Math.PI * 1.27, 0.159, r === 30.2 ? ivory : old, true);
  for (const side of [-1, 1]) {
    for (let j = 0; j < 9; j++) {
      const x = -216 - j * 9.6;
      patch(x, -331 + side * 14.6, 0.124, 6.7);
      patch(x - 4.8, -331 + side * 17.9, 9.54, 0.12, old);
      patch(x, -331 + side * 11.24, 1.66, 0.14);
    }
    for (let j = 0; j < 6; j++)
      patch(-284.9 - j * 1.7, -331 + side * 4.45, 0.24, 2.66, amber, side * 0.66);
    patch(-295.5, -331 + side * 4.49, 0.26, 3.07);
  }
  patch(-285.11, -331, 0.36, 6.05);
}
