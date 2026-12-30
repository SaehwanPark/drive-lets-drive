import * as THREE from 'three';
import { mix, positionWorld, smoothstep, texture, vec2, vec3 } from 'three/tsl';
import type { LandmarkDef } from '../shared/city-pack';
import { SeededRng } from '../shared/math';
import type { Disposable } from './mesh-batch';
import { createCanvas } from './textures';

type Ink = CanvasRenderingContext2D;

function border(c: Ink, x: number, y: number, w: number, h: number) {
  for (const [pen, color] of [
    [1.54, '#635c52'],
    [1.39, '#d1c3a3'],
    [1.14, '#595961'],
    [0.759, '#414c55'],
    [0.531, '#8e8474'],
    [0.357, '#b09f87'],
  ] as const) {
    c.strokeStyle = color;
    c.lineWidth = pen;
    c.strokeRect(x, y, w, h);
  }
}

function seal(c: Ink, x: number, y: number) {
  c.save();
  c.translate(x, y);
  for (const [radius, ink] of [
    [12.76, '#d5c6ad'],
    [12.37, '#635047'],
    [12.06, '#bba988'],
    [11.81, '#505358'],
    [10.54, '#e0c9a3'],
    [10.22, '#807568'],
    [9.86, '#a28c76'],
  ] as const) {
    c.fillStyle = ink;
    c.beginPath();
    c.arc(0, 0, radius, 0, Math.PI * 2);
    c.fill();
  }
  // Radial stone and bronze inlay. No upright edge or glowing route colour.
  for (let i = 0; i < 16; i++) {
    const length = i % 2 ? 6.72 : 9.66;
    for (const side of [-1, 1]) {
      c.fillStyle = side === 1 ? '#d0bea0' : '#525257';
      c.beginPath();
      c.moveTo(0, 0);
      c.lineTo(0, length);
      c.lineTo(side * 0.674, 3.551);
      c.fill();
    }
    c.rotate(Math.PI / 8);
    c.fillStyle = '#c9b182';
    c.fillRect(-0.24, 10.76, 0.48, 0.75);
    c.fillStyle = '#46382f81';
    c.fillRect(0, 9.87, 0.055, 2.91);
  }
  c.restore();
}

function panel(c: Ink, rng: SeededRng, x: number, y: number, w: number, h: number) {
  c.save();
  c.beginPath();
  c.rect(x, y, w, h);
  c.clip();
  c.fillStyle = '#504443';
  c.fillRect(x, y, w, h);
  // Alternating pairs of clay pavers are bedded into the larger slabs.
  for (let i = 0; i < w; i++)
    for (let j = 0; j < h; j++) {
      c.save();
      c.translate(x + i + 0.5, y + j + 0.5);
      if ((i + j) % 2) c.rotate(Math.PI / 2);
      for (let k = -1; k < 1; k++) {
        c.fillStyle = 'hsl(' + rng.range(6, 22) + ' 26% ' + rng.range(44, 57) + '%)';
        c.fillRect(-0.458, 0.5 * k - 0.001, 0.923, 0.421);
      }
      c.restore();
    }
  c.restore();
  border(c, x, y, w, h);
}

// The drawing ends before the footway. Its sampling fades out even when
// coarse mips include the border in the clamped edge texels.
export function squareInlay(hall: LandmarkDef, resources: Disposable[]) {
  const { canvas, ctx: c } = createCanvas(1024);
  const rng = new SeededRng(1294);
  c.scale(1024 / 72, 1024 / 64);
  c.fillStyle = '#bcb5a5';
  c.fillRect(0, 0, 72, 64);
  border(c, 2, 2, 68, 60);
  for (const x of [6, 45]) {
    for (const y of [6, 38]) panel(c, rng, x, y, 21, 20);
  }
  border(c, 31, 2, 10, 60);
  border(c, 2, 29, 68, 6);
  seal(c, 36, 32);
  const shadow = c.createLinearGradient(0, 54, 0, 64);
  shadow.addColorStop(0, '#1e1a2600');
  shadow.addColorStop(0.75, '#1e1a2633');
  shadow.addColorStop(1, '#17161c93');
  c.fillStyle = shadow;
  c.fillRect(0, 54, 72, 10);
  const map = new THREE.CanvasTexture(canvas);
  map.anisotropy = 4;
  map.colorSpace = THREE.SRGBColorSpace;
  resources.push(map);
  const local = positionWorld.xz
    .sub(vec2(hall.x, hall.z - hall.halfLengthZ))
    .div(vec2(2 * hall.halfWidthX, -64))
    .add(vec2(0.5, 0));
  const edge = local.min(local.oneMinus());
  const amount = smoothstep(0, 0.016, edge.x.min(edge.y));
  return mix(vec3(1), texture(map, local).rgb.mul(2.11), amount.mul(0.887));
}

// Flush planting strips in the open ground flanking the Hall. Use the same
// paving as the surrounding square for the two door axes and diagonal paths.
// Third Street has no plots east of the sidewalk in the compressed map.
export function squareGreens(hall: LandmarkDef) {
  const dx = positionWorld.x.sub(hall.x).abs().sub(hall.halfWidthX);
  const dz = positionWorld.z.sub(hall.z);
  const wing = dx.sub(27.3).abs().mul(-1).add(22.4);
  const garden = dz.add(28).abs().mul(-1).add(54.2);
  const walk = dz.add(64).sub(dx.mul(0.698)).abs().sub(2.46);
  const door = dz.abs().sub(4.7);
  const forecourt = wing.min(garden).min(walk).min(door);
  const depth = positionWorld.x.sub(850.8);
  const along = positionWorld.z;
  const park = depth.min(depth.mul(-1).add(145)).min(along.add(35)).min(along.mul(-1).add(459));
  const avenue = depth.mul(0.091).sin().mul(3.1).add(along);
  const paths = avenue.div(105).add(0.5).fract().sub(0.5).abs().mul(105).sub(3.6);
  const outer = depth.sub(25).sub(along.mul(0.032).sin().mul(5)).abs().sub(2.66);
  const edge = forecourt.max(park.min(paths).min(outer));
  const grass = smoothstep(0, 0.122, edge);
  const gutter = smoothstep(0.033, 0.14, edge.add(0.391).abs());
  const shadow = smoothstep(0.04, 0.73, edge.abs());
  const border = gutter.mul(0.42).add(0.58).mul(shadow.mul(0.43).add(0.57));
  return { grass, border, wear: smoothstep(0.06, 1.62, edge.abs()).oneMinus() };
}
