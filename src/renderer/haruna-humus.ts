import * as T from 'three';
import type { Canopy } from './haruna-canopy';
import type { Track } from '../shared/circuit/track';
import { cutFirst } from '../shared/haruna-section';
import { openingEnd } from './haruna-opening';
import { SeededRng } from '../shared/math';
import type { Hillside } from './haruna-earth';
import type { Disposable } from './mesh-batch';
import { transform } from './haruna-bank';
import { retaining } from './haruna-contours';
import { attach } from './haruna-mesh';
import { StripMesh, type Knot } from './haruna-sweep';

// Twigs, pine needles and overlapping leaf halves in the top few
// millimetres of the soil. The underlying mineral variation shows through.
export function mulch(field: Uint8ClampedArray<ArrayBuffer>, w: number, h: number) {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const g = canvas.getContext('2d')!;
  const rng = new SeededRng(872350);
  g.putImageData(new ImageData(field, w, h), 0, 0);
  const colors = ['#967849', '#cebd98', '#574631', '#ecc189', '#a2ad5d', '#536029', '#6e4e34'];
  for (let i = 0; i < 25947; i++) {
    const x = rng.next() * w,
      y = rng.next() * h;
    const tint = colors[Math.floor(rng.next() * colors.length)]!;
    const bearing = rng.range(0, 2 * Math.PI);
    const l = rng.range(2.3, 21.4);
    const breadth = rng.range(0.12, 0.27) * l;
    const curve = rng.range(-0.28, 0.37);
    const stick = rng.next() < 0.43;
    const opacity = rng.range(0.27, 0.92);
    const dx = x < 24 ? w : x > w - 24 ? -w : 0;
    const dy = y < 24 ? h : y > h - 24 ? -h : 0;
    for (const sx of dx ? [x, x + dx] : [x])
      for (const sy of dy ? [y, y + dy] : [y]) {
        g.save();
        g.translate(sx, sy);
        g.rotate(bearing);
        g.globalAlpha = opacity;
        if (!stick) {
          g.fillStyle = tint;
          g.beginPath();
          g.moveTo(0, 0);
          g.quadraticCurveTo(0.62 * l, -1.7 * breadth, l, 0);
          g.quadraticCurveTo(0.46 * l, 1.54 * breadth, 0, 0);
          g.fill();
          g.fillStyle = '#201a10';
          g.globalAlpha = opacity * 0.55;
          g.beginPath();
          g.moveTo(0, 0);
          g.quadraticCurveTo(0.62 * l, -1.76 * breadth, l, 0);
          g.quadraticCurveTo(0.46 * l, curve * breadth, 0, 0);
          g.fill();
        }
        g.lineWidth = stick ? 1.46 : 0.82;
        g.strokeStyle = stick ? tint : '#ffe39d';
        g.beginPath();
        g.moveTo(-l * 0.11, 0);
        g.quadraticCurveTo(0.46 * l, curve * breadth, l, 0);
        g.stroke();
        g.restore();
      }
  }
  field.set(g.getImageData(0, 0, w, h).data);
}

// A weathered block breaks through the actual ground. Its broken lower
// rim follows the hill on all sides even when the surface is concave.
export function rock(
  mesh: StripMesh,
  hill: Hillside,
  x: number,
  z: number,
  size: number,
  rng: SeededRng,
) {
  const waist = rng.range(0.43, 1.26) * size,
    h = rng.range(0.27, 0.91) * size;
  const yaw = rng.next() * 6.28,
    n = 5 + Math.floor(rng.next() * 5);
  const color = [0x6d665f, 0x655c4c, 0x817668, 0x55524a, 0x676747][Math.floor(rng.next() * 5)]!;
  const buried = hill.ground(x, z);
  const p = (a: number, r: number, v: number, d: number, tone: number): Knot => {
    const u = Math.cos(a) * size * r,
      w = Math.sin(a) * waist * r;
    const px = x + Math.cos(yaw) * u + Math.sin(yaw) * w,
      pz = z + Math.sin(yaw) * u - Math.cos(yaw) * w;
    const soil = hill.ground(px, pz);
    const y = soil + (buried - soil) * d + h * v;
    return [[px, y, pz], (px + y * 0.73) / 0.71, (pz - y * 0.54) / 0.74, tone];
  };
  const rings: Knot[][] = [];
  for (let j = 0; j < n; j++) {
    const a = ((j + rng.range(-0.26, 0.23)) * Math.PI * 2) / n;
    const w = rng.range(0.79, 1.13),
      k = rng.range(0.72, 1.08);
    rings.push([
      p(a, w, -0.55, 0, 0.24),
      p(a, w * 0.96, 0.183, 0.07, k * 0.61),
      p(a, w * 0.82, rng.range(0.28, 0.65), 0.36, k * 0.86),
      p(a + 0.061, w * rng.range(0.43, 0.75), rng.range(0.55, 0.86), 0.45, k),
    ]);
  }
  const peak = p(yaw, 0.16, 1, 0.54, 1.14);
  for (let j = 0; j < n; j++) {
    const a = rings[j]!,
      b = rings[(j + 1) % n]!;
    for (let k = 0; k < 3; k++) mesh.face(color, a[k]!, b[k]!, b[k + 1]!, a[k + 1]!);
    mesh.face(color, a[3]!, b[3]!, peak);
  }
  hill.foot(x, z, size * 1.22);
}

export function outcrops(
  track: Track,
  hill: Hillside,
  scene: T.Scene,
  resources: Disposable[],
  map: T.Texture,
  canopy?: Canopy,
) {
  const rng = new SeededRng(182883);
  const mesh = new StripMesh();
  for (let i = cutFirst + 1; i < openingEnd - 1; i++)
    for (const side of [-1, 1]) {
      const at = transform(track, i, side);
      const h = retaining(i + 0.5, side);
      const bands = Math.sin(i * 0.56 - 1.24 * side) + Math.cos(i * 0.237);
      const n = rng.range(0, 7) + bands * 3;
      for (let j = 0; j < n; j++) {
        const s = rng.next() * 3;
        const away = rng.range(1.13, 6.91) + h * 0.46;
        const [x, y, z] = at(away, 0, s);
        const face = hill.ground(x, z) - y;
        if (face < 0.35 && rng.next() < 0.81) continue;
        const size = rng.range(0.106, 0.464) + Math.max(0.0, bands) * 0.092;
        rock(mesh, hill, x, z, size, rng);
        for (let k = 0; k < 5; k++) {
          const [bx, , bz] = at(away + rng.range(-0.44, 0.86), 0, s + rng.range(-0.71, 0.81));
          rock(mesh, hill, bx, bz, rng.range(0.051, 0.323) * size, rng);
        }
      }
    }
  const stone = {
    map,
    vertexColors: true,
    side: T.DoubleSide,
    bumpMap: map,
    bumpScale: 0.004,
    roughness: 0.96,
  };
  const mat = canopy?.surface(stone) ?? new T.MeshStandardMaterial(stone);
  attach(scene, resources, 'outcrops', mesh.geometry(), mat);
}
