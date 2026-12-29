import * as THREE from 'three';
import { texture, uv, vec2, smoothstep } from 'three/tsl';
import type { Node } from 'three/webgpu';
import type { Disposable } from './mesh-batch';
import { SeededRng } from '../shared/math';

// Preserve the grid and Arena at 5 px/m. Pack repairs on the rest of the lap
// into the upper half, so the patches never recur in the next corner.
// Red is the cut edge, green the replacement mix and blue loose rubber.
export function repairs(owned: Disposable[], grain: Node<'float'>) {
  const rng = new SeededRng(73312);
  const map = document.createElement('canvas');
  map.width = 512;
  map.height = 8192;
  const c = map.getContext('2d')!;
  c.fillStyle = '#000';
  c.fillRect(0, 0, map.width, map.height);
  c.setTransform(32, 0, 0, -5, 256, map.height);
  c.lineJoin = 'round';
  function patch(x: number, s: number, w: number, l: number) {
    const skew = rng.range(-1.1, 1.09);
    c.beginPath();
    c.moveTo(x, s);
    c.lineTo(x + w * 0.51, s + skew * 0.5);
    c.lineTo(x + w, s + skew);
    c.lineTo(x + w - 0.08, s + l - 0.8);
    c.lineTo(x + w - 0.39, s + l);
    c.lineTo(x + 0.07, s + l - 0.16);
    c.lineTo(x - 0.031, s + l * 0.72);
    c.closePath();
    c.fillStyle = 'rgb(0,' + Math.round(rng.range(106, 201)) + ',0)';
    c.fill();
    c.strokeStyle = '#5b1a00';
    c.lineWidth = 0.129;
    c.stroke();
    c.strokeStyle = '#dd1000';
    c.lineWidth = 0.044;
    c.stroke();
  }
  for (const [x, s, w, l] of [
    [-4.86, 54, 1.9, 9.4],
    [1.73, 98, 3.8, 19],
    [-3.11, 205, 4.1, 5.9],
    [-5.3, 363, 1.76, 11],
    [2.5, 421, 2.43, 16],
    [-4.35, 467, 3.6, 8.9],
    [-1.03, 508, 1.98, 13.44],
    [1.08, 562, 4.72, 6.67],
    [4.11, 596, 1.77, 15.17],
    [-4.08, 659, 2.3, 15.16],
    [0.7, 690, 3.93, 9],
    [-5.11, 742, 3.55, 18],
  ] as const)
    patch(x, s, w, l);
  c.globalCompositeOperation = 'lighter';
  const outer = 4096 / (5148 - 819.2);
  const beyondArena = () => c.setTransform(32, 0, 0, -outer, 256, 4096 + 819.2 * outer);
  for (const [s, x, length, turn] of [
    [415, -2.73, 49, 0.53],
    [464, -2.33, 65, 0.48],
    [524, -1.81, 41, 1.9],
    [580, -0.66, 29, 2.7],
    [647, 1.67, 28, -1.94],
    [681, 0.91, 35, 1.34],
    [721, 1.41, 32, -0.47],
  ] as const)
    wear(s, x, length, turn);
  function wear(s: number, x: number, length: number, turn: number) {
    for (let n = 0; n < 13; n++) {
      const at = rng.range(0, 0.74);
      const span = rng.range(0.09, 0.39);
      const dx = rng.range(-1.47, 1.42);
      const drift = rng.range(-1.7, 0.87);
      for (const side of [-1, 1])
        for (let rib = 0; rib < 4; rib++) {
          c.beginPath();
          for (let k = 0; k <= 12; k++) {
            const t = at + (k * span) / 12;
            const r = x + dx + turn * t * t + (t - at) * drift + side * 0.78 + 0.052 * rib;
            if (!k) c.moveTo(r, s + t * length);
            else c.lineTo(r + rng.range(-0.006, 0.006), s + t * length);
          }
          c.lineWidth = rng.range(0.031, 0.051);
          c.strokeStyle = 'rgb(0,0,' + Math.round(rng.range(48, 155)) + ')';
          c.stroke();
        }
    }
    for (let j = 0; j < 960; j++) {
      const x = (rng.next() > 0.55 ? 1 : -1) * rng.range(3.81, 6.47);
      c.fillStyle = '#000066';
      c.fillRect(x, s + rng.next() * length, rng.range(0.03, 0.112), rng.range(0.11, 0.32));
    }
  }
  beyondArena();
  c.globalCompositeOperation = 'source-over';
  for (const [x, s, w, l] of [
    [-5.72, 880, 3.7, 18],
    [2.43, 984, 3.31, 28],
    [-1.62, 1129, 4.04, 21],
    [-0.41, 1545, 4.71, 23],
    [-5.5, 1784, 2.76, 16],
    [2.25, 1906, 3.7, 12],
    [-4.72, 2223, 1.86, 26],
    [-4.31, 2288, 3.7, 16],
    [1.74, 2464, 4.32, 13],
    [1.84, 2520, 3.5, 22],
    [-5.51, 2760, 1.92, 23],
    [0.23, 2961, 3.23, 15],
    [1.74, 3359, 4.34, 21],
    [-4.87, 3496, 2.95, 33],
    [-3.87, 3595, 1.99, 13],
    [3.77, 4034, 2.08, 49],
    [-5.3, 4176, 1.41, 48],
    [3.16, 4419, 2.56, 27],
    [1.14, 4470, 4.47, 28],
    [-5.02, 4533, 2.79, 11],
    [-2.26, 4605, 5.38, 15],
    [-5.5, 4702, 2.45, 20],
    [-3.25, 4748, 2.63, 39],
    [1.2, 4845, 4.16, 16],
  ] as const)
    patch(x, s, w, l);
  c.globalCompositeOperation = 'lighter';
  for (const [s, x, length, turn] of [
    [916, 2.26, 62, -0.87],
    [978, 1.77, 54, -3.54],
    [1516, 2.54, 91, -0.64],
    [1612, 1.42, 79, -3.24],
    [1761, -2.94, 73, 2.74],
    [1835, 1.24, 56, 1.85],
    [2267, -2.78, 85, 0.38],
    [2352, -2.17, 66, 3.72],
    [2441, 1.53, 73, 1.21],
    [2541, 2.54, 95, -5.36],
    [2716, 2.95, 84, -2.45],
    [2837, -1.84, 79, 3.63],
    [3261, 2.61, 82, -0.71],
    [3346, 0.76, 66, -3.55],
    [3495, -2.43, 63, 0.97],
    [3571, 0.22, 49, 2.09],
    [4360, 2.64, 81, -0.43],
    [4449, 2.17, 74, -3.73],
    [4530, -1.57, 55, 3.57],
    [4686, -2.46, 60, 0.83],
    [4764, -0.81, 72, 3.25],
    [4867, 2.34, 88, -4.16],
  ] as const)
    wear(s, x, length, turn);
  const atlas = new THREE.CanvasTexture(map);
  atlas.anisotropy = 8;
  owned.push(atlas);
  const pos = uv();
  const sample = texture(
    atlas,
    vec2(pos.x.div(16).add(0.5), pos.y.mul(5).min(pos.y.sub(819.2).mul(outer).add(4096)).div(8192)),
  );
  const zone = smoothstep(5010, 5110, pos.y)
    .oneMinus()
    .mul(smoothstep(7, 7.5, pos.x.abs()).oneMinus());
  const tar = sample.r.mul(0.64).add(sample.g.mul(0.302)).add(sample.b.mul(0.51)).mul(zone);
  return {
    shade: tar.mul(grain.mul(0.62).add(0.7)).min(0.69).oneMinus(),
    sheen: sample.b.mul(0.16).add(sample.g.mul(0.043)).mul(zone),
  };
}
