import * as THREE from 'three';
import { texture, uv, vec2, smoothstep } from 'three/tsl';
import type { Node } from 'three/webgpu';
import type { Disposable } from './mesh-batch';
import { SeededRng } from '../shared/math';

// One non-repeating plan, in metres, between the gantry and the Arena exit.
// Red is the cut edge, green the replacement mix and blue loose rubber.
export function repairs(owned: Disposable[], grain: Node<'float'>) {
  const rng = new SeededRng(73312);
  const map = document.createElement('canvas');
  map.width = 512;
  map.height = 4096;
  const c = map.getContext('2d')!;
  c.fillStyle = '#000';
  c.fillRect(0, 0, map.width, map.height);
  c.setTransform(32, 0, 0, -5, 256, 4096);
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
  for (const [s, x, length, turn] of [
    [415, -2.73, 49, 0.53],
    [464, -2.33, 65, 0.48],
    [524, -1.81, 41, 1.9],
    [580, -0.66, 29, 2.7],
    [647, 1.67, 28, -1.94],
    [681, 0.91, 35, 1.34],
    [721, 1.41, 32, -0.47],
  ] as const) {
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
  const atlas = new THREE.CanvasTexture(map);
  atlas.anisotropy = 8;
  owned.push(atlas);
  const pos = uv();
  const sample = texture(atlas, vec2(pos.x.div(16).add(0.5), pos.y.div(819.2)));
  const zone = smoothstep(789, 812, pos.y)
    .oneMinus()
    .mul(smoothstep(7, 7.5, pos.x.abs()).oneMinus());
  const tar = sample.r.mul(0.64).add(sample.g.mul(0.302)).add(sample.b.mul(0.51)).mul(zone);
  return {
    shade: tar.mul(grain.mul(0.62).add(0.7)).min(0.69).oneMinus(),
    sheen: sample.b.mul(0.16).add(sample.g.mul(0.043)).mul(zone),
  };
}
