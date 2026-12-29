import * as THREE from 'three';
import type { Disposable } from './mesh-batch';
import { createCanvas } from './textures';
import { SeededRng } from '../shared/math';

type Brush = CanvasRenderingContext2D;
const size = 1024,
  metres = 5.5;

// Jittered nuclei pack the rounded stones together without exposing a
// rectangular grid. Clip each cell against its neighbours, then weather
// the shoulders. One stretcher course runs across the old stone bed.
function paving(ctx: Brush, bump: Brush, rng: SeededRng) {
  type P = [number, number];
  const n = 33,
    h = size / n;
  const cells: P[][] = Array.from({ length: n }, (_, j) =>
    Array.from({ length: n }, (_, i): P => [
      (i + 0.5 + rng.range(-0.45, 0.45)) * h,
      (j + 0.5 + rng.range(-0.46, 0.46)) * h,
    ]),
  );
  const seed = (i: number, j: number): P => {
    const p = cells[(j + n) % n]![(i + n) % n]!;
    return [p[0] + size * Math.floor(i / n), p[1] + size * Math.floor(j / n)];
  };
  ctx.fillStyle = '#574e42';
  bump.fillStyle = '#171717';
  for (const c of [ctx, bump]) c.fillRect(0, 0, size, size);
  for (let i = -1; i <= n; i++)
    for (let j = -1; j <= n; j++) {
      const [x, y] = seed(i, j);
      let vertices: P[] = [
        [-68, -68],
        [68, -68],
        [68, 68],
        [-68, 68],
      ];
      for (let b = j - 2; b <= j + 2; b++)
        for (let a = i - 2; a <= i + 2; a++) {
          if (a === i && b === j) continue;
          const p = seed(a, b),
            dx = p[0] - x,
            dy = p[1] - y,
            mid = (dx * dx + dy * dy) / 2;
          const clipped: P[] = [];
          let [u, v] = vertices[vertices.length - 1]!,
            d = u * dx + v * dy - mid;
          for (const w of vertices) {
            const gap = w[0] * dx + w[1] * dy - mid;
            if (gap > 0 !== d > 0) {
              const t = d / (d - gap);
              clipped.push([u + (w[0] - u) * t, v + (w[1] - v) * t]);
            }
            if (gap <= 0) clipped.push(w);
            u = w[0];
            v = w[1];
            d = gap;
          }
          vertices = clipped;
        }
      const points = vertices.map(([xx, yy]): P => [x + 0.956 * xx, y + 0.956 * yy]);
      const path = new Path2D();
      const first = points[0]!,
        last = points[points.length - 1]!;
      path.moveTo((first[0] + last[0]) / 2, (first[1] + last[1]) / 2);
      for (const [k, [a, b]] of points.entries()) {
        const next = points[(k + 1) % points.length]!;
        path.quadraticCurveTo(a, b, (a + next[0]) / 2, (b + next[1]) / 2);
      }
      path.closePath();
      const t = rng.range(68, 132),
        red = rng.range(-3, 22),
        blue = rng.range(-22, 2);
      const g = ctx.createLinearGradient(x - 9, y - 9, x + 12, y + 12);
      for (const [at, f] of [
        [0, 1.08],
        [0.47, 1],
        [1, 0.79],
      ] as const)
        g.addColorStop(at, 'rgb(' + (t + red) * f + ' ' + t * f + ' ' + (t + blue) * f + ')');
      ctx.fillStyle = g;
      ctx.fill(path);
      for (const [width, shade] of [
        [5, 0.16],
        [2, 0.25],
      ] as const) {
        ctx.lineWidth = width;
        ctx.strokeStyle = 'rgba(35,25,13,' + shade + ')';
        ctx.stroke(path);
      }
      bump.fillStyle = '#d9d9d9';
      bump.fill(path);
      for (const [w, tone] of [
        [10, '#ababab'],
        [5, '#767676'],
        [2, '#363636'],
      ] as const) {
        bump.lineWidth = w;
        bump.strokeStyle = tone;
        bump.stroke(path);
      }
    }
  for (let j = 0; j < 17; j++) {
    const slab = new Path2D(),
      l = size / 17;
    slab.roundRect(5.5, j * l + 1, 38, l - 2, 3);
    ctx.fillStyle = j % 3 ? '#777367' : '#857f71';
    ctx.fill(slab);
    ctx.strokeStyle = '#413e38';
    ctx.lineWidth = 1.8;
    ctx.stroke(slab);
    bump.fillStyle = '#959595';
    bump.fill(slab);
  }
}

// The car runs west along the grooves. A pair repeats every 5.5 m.
// Only the worn crowns get a sharp specular response.
function track(ctx: Brush, bump: Brush, finish: Brush, rng: SeededRng) {
  const scale = size / metres;
  for (const c of [ctx, bump, finish]) {
    c.fillStyle = c === ctx ? '#686867' : c === bump ? '#808080' : '#f0f0f0';
    c.fillRect(0, 0, size, size);
  }
  for (let j = 0; j < 4; j++) {
    const x = (j * size) / 4;
    ctx.fillStyle = 'rgba(28,27,25,0.46)';
    ctx.fillRect(x, 0, 3, size);
    ctx.fillStyle = 'rgba(60,52,47,0.09)';
    ctx.fillRect(x + 3, 0, 17, size);
    for (let k = 0; k < 3; k++) {
      const y = 75 + (k * size) / 3;
      ctx.fillStyle = 'rgba(30,28,26,0.39)';
      ctx.fillRect(x, y, size / 4, 2.4);
      ctx.fillStyle = 'rgba(58,55,46,0.13)';
      ctx.fillRect(x + 4, y + 4, rng.range(160, 244), rng.range(108, 320));
    }
  }
  for (const side of [-1, 1]) {
    const y = size / 2 + side * 0.795 * scale;
    const wear = ctx.createLinearGradient(0, y - 101, 0, y + 101);
    wear.addColorStop(0, 'rgba(18,21,23,0)');
    wear.addColorStop(0.5, 'rgba(18,21,23,.47)');
    wear.addColorStop(1, 'rgba(18,21,23,0)');
    ctx.fillStyle = wear;
    ctx.fillRect(0, y - 101, size, 202);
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
    t.offset.set(0.5 * (Math.round(t.repeat.x) - t.repeat.x), 0.5 * (1 - t.repeat.y));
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
