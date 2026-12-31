import * as THREE from 'three';
import type { landmarkParts } from '../shared/landmark-parts';
import type { MeshBatch, Point } from './mesh-batch';

type House = ReturnType<typeof landmarkParts>[number];
const wood = 0x49332a;
const cream = 0xdbc6a0;
const slate = 0x374754;

// The drive faces +X. Keep the river wall and both returns on their original
// planes. The gallery and bay sit behind the edge of the old balcony.
export function recess(i: number) {
  return i === 2 ? 2.15 : i === 3 ? 1.46 : i === 4 ? 0.36 : 0;
}

const deck = (h: House) => (h.height * (464 - 228)) / 416;
const opening = (h: House, i: number) => ({
  offset: (h.length * 286) / 960,
  half: (h.length * (i === 4 ? 94 : 86)) / 960,
  top: (h.height * 140) / 416,
});

// These faces use the same atlas as the unaltered houses. Leave rectangular
// holes below two fanlights for the flush street windows, never the centre door.
export function clubShell(wall: MeshBatch, h: House, i: number) {
  const { width, height: b, length, z } = h;
  const depth = recess(i);
  if (!depth) {
    wall.box(0xffffff, [width, b, length], [0, b / 2, z]);
    return;
  }
  const x = width / 2,
    l = z - length / 2,
    r = z + length / 2;
  const y = deck(h);
  const face = (a: number, d: number, bottom: number, top: number, u = x, tint = 0xffffff) =>
    wall.quad(tint, [u, bottom, a], [u, top, a], [u, top, d], [u, bottom, d]);
  face(r, l, 0, b, -x);
  wall.quad(0xffffff, [-x, 0, l], [-x, b, l], [x, b, l], [x, 0, l]);
  wall.quad(0xffffff, [x, 0, r], [x, b, r], [-x, b, r], [-x, 0, r]);
  wall.quad(0xffffff, [-x, b, l], [-x, b, r], [x, b, r], [x, b, l]);
  if (i === 2) face(l, r, 0, y);
  else {
    const { offset, half, top } = opening(h, i);
    face(l, z - offset - half, 0, top);
    face(z - offset + half, z + offset - half, 0, top);
    face(z + offset + half, r, 0, top);
    face(l, r, top, y);
  }
  // Indirect light under the eaves falls off with the depth of the recess.
  if (i !== 4) face(l, r, y, b, x - depth, i === 2 ? 0xb0b6bd : 0xd2d3d4);
}

// Stone plinth, sill and divided lights all tile the contact plane. No
// projecting ledge near the car and no second copy of a river loading door.
function streetWindows(wall: MeshBatch, h: House, i: number) {
  const x = h.width / 2;
  const { offset, half, top } = opening(h, i);
  for (const side of [-1, 1]) {
    const z = h.z + side * offset;
    const panel = (a: number, b: number, y: number, end: number, tint: number) =>
      wall.quad(tint, [x, y, z + a], [x, end, z + a], [x, end, z + b], [x, y, z + b]);
    const trim = i === 3 ? 0xc6b79c : 0x512e26;
    panel(-half, half, 0, 0.28, 0x4b4641);
    panel(-half, half, 0.28, 0.86, i === 3 ? 0x84796a : 0x733930);
    panel(-half, half, 0.86, 1.02, cream);
    const count = i === 3 ? 3 : 4;
    for (let k = 0; k < count; k++) {
      const a = -half + (2 * half * k) / count,
        b = a + (2 * half) / count;
      panel(a, a + 0.12, 1.02, top, trim);
      panel(a + 0.12, b - 0.06, 1.02, top - 0.63, 0x202d36);
      panel(a + 0.12, b - 0.06, top - 0.63, top - 0.54, trim);
      panel(a + 0.12, b - 0.06, top - 0.54, top, 0x455460);
      panel(b - 0.06, b, 1.02, top, trim);
    }
  }
}

function rake(
  wall: MeshBatch,
  x: number,
  y: number,
  z: number,
  dz: number,
  dy: number,
  tint: number,
) {
  wall.add(
    new THREE.BoxGeometry(0.16, 0.18, Math.hypot(dz, dy))
      .rotateX(-Math.atan2(dy, dz))
      .translate(x, y + dy / 2, z + dz / 2),
    tint,
  );
}

// Behind the two gables, the existing back wall and lit sashes now look
// out through a shaded gallery. The posts bear on the deck, not the walk.
function gallery(wall: MeshBatch, h: House, x: number, y: number) {
  const half = h.length / 2,
    clear = h.height - y;
  for (const k of [-2, -1, 0, 1, 2]) {
    const z = h.z + (k * (half - 0.34)) / 2;
    wall.box(cream, [0.32, clear, 0.32], [x, y + clear / 2, z]);
    wall.box(0x998367, [0.44, 0.33, 0.46], [x, y + 0.21, z]);
    for (const s of [-1, 1])
      if (Math.abs(k + s) <= 2) rake(wall, x, h.height - 1.15, z, s * 1.14, 1.02, cream);
  }
  for (const height of [0.22, 1.06])
    wall.box(0x514438, [0.18, 0.13, h.length - 0.5], [x, y + height, h.z]);
  for (let k = -23; k <= 23; k++)
    wall.box(0x958064, [0.065, 0.78, 0.065], [x, y + 0.63, h.z + k * 0.44]);
  wall.box(0x514438, [0.48, 0.25, h.length], [x, h.height - 0.16, h.z]);
}

function oriel(wall: MeshBatch, h: House, x: number, y: number) {
  const z = h.z,
    b = h.height,
    height = b - y,
    back = x - recess(3);
  const corners: Point[] = [
    [back, y, z - 3.06],
    [x + 0.36, y, z - 1.94],
    [x + 0.36, y, z + 1.94],
    [back, y, z + 3.06],
  ];
  for (let k = 0; k < 3; k++) {
    const [xa, , za] = corners[k]!,
      [xb, , zb] = corners[k + 1]!;
    const w = Math.hypot(xb - xa, zb - za),
      yaw = Math.atan2(xb - xa, zb - za);
    const band = (color: number, dy: number, tall: number, depth: number, offset = 0, width = w) =>
      wall.add(
        new THREE.BoxGeometry(depth, tall, width)
          .translate(0, 0, offset)
          .rotateY(yaw)
          .translate((xa + xb) / 2, y + dy, (za + zb) / 2),
        color,
      );
    band(0x81715d, height / 2, height, 0.11);
    band(0x1e303e, height / 2 + 0.21, height - 1.05, 0.14);
    band(0x506373, height - 0.72, 0.66, 0.15);
    for (const dy of [0.12, 0.75, height - 1.08, height - 0.26]) band(cream, dy, 0.15, 0.24);
    const count = k === 1 ? 4 : 2;
    for (let s = 0; s <= count; s++)
      band(
        cream,
        height / 2 + 0.21,
        height - 0.84,
        0.23,
        w * (s / count - 0.5),
        s % count ? 0.075 : 0.19,
      );
  }
  wall.box(slate, [2.1, 0.24, 6.32], [x - 0.54, b - 0.04, z]);
  wall.quad(
    0x594437,
    [x + 0.4, b, z - 3.12],
    [x + 0.4, b + 2.14, z - 0.03],
    [x + 0.4, b + 2.14, z + 0.03],
    [x + 0.4, b, z + 3.12],
  );
  for (const s of [-1, 1]) {
    wall.add(
      new THREE.BoxGeometry(5.4, 0.21, 3.9)
        .rotateX(s * 0.61)
        .translate(x - 2.15, b + 1.08, z + s * 1.56),
      slate,
    );
    rake(wall, x + 0.54, b + 2.16, z, s * 3.17, -2.21, cream);
  }
}

function timber(wall: MeshBatch, h: House, x: number, y: number, rise: number) {
  const b = h.height,
    z = h.z,
    clear = b - y;
  wall.box(0xdbc9a5, [0.14, clear, h.length], [x - 0.32, y + clear / 2, z]);
  for (const k of [-1, 0, 1]) {
    const centre = z + k * opening(h, 4).offset;
    const top = k ? b - 0.58 : b + 1.59;
    const bottom = y + 0.77;
    const wide = k ? 3.38 : 4.62;
    wall.box(
      wood,
      [0.45, top - bottom + 0.42, wide + 0.37],
      [x - 0.15, (top + bottom) / 2, centre],
    );
    wall.box(0x1a2b34, [0.08, top - bottom, wide], [x + 0.09, (top + bottom) / 2, centre]);
    wall.box(0x455967, [0.09, 0.65, wide], [x + 0.1, top - 0.34, centre]);
    for (let j = 1; j < 4; j++)
      wall.box(
        0xb6996d,
        [0.11, top - bottom, 0.09],
        [x + 0.15, (top + bottom) / 2, centre + wide * (j / 4 - 0.5)],
      );
    for (const dy of k ? [top - 0.7] : [top - 0.7, b - 0.15])
      wall.box(wood, [0.16, 0.14, wide], [x + 0.15, dy, centre]);
  }
  for (const s of [-1, 1]) {
    for (const u of [2.61, 4.48, 8.39, 10.52]) {
      const top = b + rise * (1 - u / (h.length / 2));
      wall.box(wood, [0.42, top - y, 0.22], [x - 0.07, (top + y) / 2, z + s * u]);
    }
    rake(wall, x + 0.11, y + 0.15, z + s * 4.47, -s * 1.84, clear - 0.29, wood);
    rake(wall, x + 0.11, y + 0.14, z + s * 8.42, s * 2.1, clear - 0.29, wood);
    rake(wall, x + 0.11, b, z + s * 8.4, -s * 5.79, rise * 0.73, wood);
  }
  wall.box(wood, [0.21, 0.23, 5.32], [x + 0.12, b + 1.9, z]);
}

export function streetClub(wall: MeshBatch, h: House, i: number, rise: number) {
  const depth = recess(i),
    x = h.width / 2,
    y = deck(h);
  if (!depth) return;
  wall.box(0x4a3b32, [depth + 0.56, 0.23, h.length], [x - depth / 2, y, h.z]);
  wall.box(cream, [depth + 0.64, 0.085, h.length], [x - depth / 2, y + 0.135, h.z]);
  for (const end of [-1, 1])
    wall.box(
      0x615447,
      [depth, h.height - y, 0.14],
      [x - depth / 2, (y + h.height) / 2, h.z + end * (h.length / 2 - 0.08)],
    );
  if (i === 2) return gallery(wall, h, x, y);
  streetWindows(wall, h, i);
  if (i === 3) oriel(wall, h, x, y);
  else timber(wall, h, x, y, rise);
}
