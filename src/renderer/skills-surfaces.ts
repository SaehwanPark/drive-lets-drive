import * as THREE from 'three';
import type { Disposable } from './mesh-batch';
import { createCanvas } from './textures';
import { SeededRng } from '../shared/math';

type Brush = CanvasRenderingContext2D;
const size = 1024,
  metres = 5.5;

// A mixed river-stone bed interrupted by a band of replacement flags.
// Both height and albedo follow the same rounded, irregular joints.
function paving(ctx: Brush, bump: Brush, rng: SeededRng) {
  const rows = 29,
    h = size / rows;
  ctx.fillStyle = '#554e43';
  bump.fillStyle = '#1d1d1d';
  for (const c of [ctx, bump]) c.fillRect(0, 0, size, size);
  for (let row = 0; row < rows; row++) {
    const y = row * h,
      flags = row === 0;
    let x = flags ? 0 : rng.range(-52, -16);
    while (x < size) {
      const w = flags ? 64 : rng.range(26, 61);
      const shape = new Path2D();
      const a = x + rng.range(0.42, 1.96),
        b = x + w - rng.range(0.56, 1.62);
      const l = y + rng.range(0.43, 2.9),
        r = y + h - rng.range(0.37, 2.1);
      if (flags) shape.roundRect(a, l, b - a, r - l, 2);
      else {
        shape.moveTo(a + 0.45 * w, l);
        shape.bezierCurveTo(a + 0.86 * w, l, b + 2, l + 3, b, r - 0.42 * h);
        shape.bezierCurveTo(b - 1, r + 4, a + 0.3 * w, r - 1, a + 0.13 * w, r - 3);
        shape.bezierCurveTo(a - 3, r - 9, a - 1, l + 1, a + 0.45 * w, l);
      }
      const t = rng.range(68, 147);
      ctx.fillStyle = flags
        ? '#928c81'
        : 'rgb(' + (t + rng.range(0, 26)) + ' ' + t + ' ' + (t + rng.range(-19, 3)) + ')';
      ctx.fill(shape);
      ctx.lineWidth = 1.48;
      ctx.strokeStyle = 'rgba(44,35,27,.3)';
      ctx.stroke(shape);
      bump.fillStyle = '#dadada';
      bump.fill(shape);
      for (const [span, ink] of [
        [8, '#686868'],
        [3, '#383838'],
      ] as const) {
        bump.lineWidth = span;
        bump.strokeStyle = ink;
        bump.stroke(shape);
      }
      x += w;
    }
  }
}

// The car runs west along the grooves. A pair repeats every 5.5 m.
// Only the worn crowns get a sharp specular response.
function track(ctx: Brush, bump: Brush, finish: Brush, rng: SeededRng) {
  const scale = size / metres;
  for (const c of [ctx, bump, finish]) {
    c.fillStyle = c === ctx ? '#757673' : c === bump ? '#808080' : '#f0f0f0';
    c.fillRect(0, 0, size, size);
  }
  for (const side of [-1, 1]) {
    const y = side * 0.795 * scale;
    for (let j = 0; j < 11; j++) {
      ctx.fillStyle = j % 2 ? '#49494a' : '#504f50';
      ctx.fillRect((j * size) / 11, y - rng.range(26, 38), size / 11 + 1, rng.range(66, 73));
    }
    const band = (
      offset: number,
      width: number,
      tone: string,
      elevation: string,
      polish: string,
    ) => {
      const b = y + side * offset * scale - (width * scale) / 2;
      for (const [c, tint] of [
        [ctx, tone],
        [bump, elevation],
        [finish, polish],
      ] as const) {
        c.fillStyle = tint;
        c.fillRect(0, b, size, width * scale);
      }
    };
    band(0, 0.178, '#292826', '#242424', '#c8c8c8');
    band(-0.062, 0.029, '#775f49', '#686868', '#a0a0a0');
    band(0.028, 0.073, '#96948e', '#838383', '#636363');
    band(0.029, 0.042, '#bcbdb6', '#a4a4a4', '#3f3f3f');
    for (let j = 0; j < 2; j++) {
      const x = ((j + 0.167 + side * 0.035) * size) / 2;
      ctx.fillStyle = '#34332e';
      ctx.fillRect(x, y - 23, 2.25, 46);
    }
  }
}

export function padMaterial(
  tag: 'cobblestone' | 'trolley_rail',
  width: number,
  length: number,
  owned: Disposable[],
) {
  const rng = new SeededRng(9551),
    ink = createCanvas(size),
    relief = createCanvas(size);
  const gloss = tag === 'trolley_rail' ? createCanvas(size) : undefined;
  if (gloss) track(ink.ctx, relief.ctx, gloss.ctx, rng);
  else paving(ink.ctx, relief.ctx, rng);
  const pixels = ink.ctx.getImageData(0, 0, size, size);
  for (let i = 0; i < pixels.data.length; i += 4) {
    const n = rng.range(-21, 21);
    for (let j = i; j < i + 3; j++) pixels.data[j] = pixels.data[j]! + n;
  }
  ink.ctx.putImageData(pixels, 0, 0);
  function tile(canvas: HTMLCanvasElement) {
    const t = new THREE.CanvasTexture(canvas);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(width / metres, length / metres);
    t.offset.set(
      0.5 * (Math.round(t.repeat.x) - t.repeat.x),
      0.5 * (Math.round(t.repeat.y) - t.repeat.y),
    );
    t.anisotropy = 8;
    owned.push(t);
    return t;
  }
  const map = tile(ink.canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  return new THREE.MeshStandardMaterial({
    map,
    bumpMap: tile(relief.canvas),
    bumpScale: gloss ? 0.004 : 0.011,
    roughness: 0.96,
    metalness: gloss ? 0.094 : 0.012,
    roughnessMap: gloss ? tile(gloss.canvas) : null,
  });
}
