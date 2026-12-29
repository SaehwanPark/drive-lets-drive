import * as THREE from 'three';
import { texture, uv, vec2, smoothstep } from 'three/tsl';
import { SeededRng } from '../shared/math';
import type { Disposable } from './mesh-batch';

// A different drawing on each strip of track, in chainage metres.
// Red and green store pale and ochre pigment. Blue is a dark repair.
const sites = [
  831, 2903, 3797, 5090, 6296, 7326, 7914, 8841, 11829, 12032, 13468, 14251, 14464, 14948, 15783,
  16997,
];
const letters: Record<string, number[][]> = {
  T: [
    [0, 1, 1, 1],
    [0.51, 1, 0.48, 0.01],
  ],
  E: [
    [0.95, 1, 0.05, 1, 0.01, 0, 1, 0.03],
    [0.05, 0.53, 0.73, 0.54],
  ],
  I: [[0.42, 0, 0.48, 1]],
  F: [
    [0.06, 0, 0.06, 0.96, 1, 1],
    [0.09, 0.57, 0.8, 0.55],
  ],
  L: [[0.08, 1, 0.02, 0.01, 0.93, 0.02]],
  '0': [
    [
      0.37, 0.04, 0.08, 0.33, 0.09, 0.74, 0.31, 1, 0.73, 0.97, 0.91, 0.77, 0.93, 0.27, 0.72, 0.03,
      0.31, 0.03,
    ],
  ],
  '1': [[0.05, 0.68, 0.68, 1, 0.61, 0]],
  '2': [[0.01, 0.82, 0.35, 0.99, 0.87, 0.92, 0.87, 0.73, 0.08, 0.05, 0.94, 0.08]],
  '3': [[0.03, 0.86, 0.54, 1, 0.92, 0.84, 0.51, 0.53, 0.93, 0.34, 0.83, 0.08, 0.29, 0.03, 0, 0.14]],
  '8': [
    [
      0.24, 0.56, 0.06, 0.76, 0.35, 1, 0.79, 0.96, 0.91, 0.78, 0.71, 0.51, 0.26, 0.52, 0.03, 0.24,
      0.21, 0.03, 0.73, 0.01, 0.94, 0.3, 0.71, 0.51,
    ],
  ],
  '.': [[0.14, 0.02, 0.17, 0.06]],
};
const captions = ['EIFEL', 'T13', '20.832'];

export function roadDrawings(owned: Disposable[]) {
  const rng = new SeededRng(68169);
  const sheet = document.createElement('canvas');
  sheet.width = 1280;
  sheet.height = 4096;
  const g = sheet.getContext('2d')!;
  const routes = new Uint8Array(4096 * 4);
  g.fillStyle = '#000';
  g.fillRect(0, 0, sheet.width, sheet.height);
  g.lineJoin = g.lineCap = 'round';
  for (const [j, s] of sites.entries()) {
    // Store the station as two bytes. A lookup keeps all the unpainted
    // stretches clear, including the grid and the entire long straight.
    for (let k = Math.floor((s - 48) / 8); k <= Math.floor((s + 48) / 8); k++) {
      routes.set([(j % 4) * 64, Math.floor(j / 4) * 64, s >> 8, s & 255], 4 * k);
    }
    g.save();
    g.setTransform(26, 0, 0, -1024 / 96, 160 + 320 * (j % 4), 512 + 1024 * Math.floor(j / 4));
    g.beginPath();
    g.rect(-4.7, -45, 9.4, 90);
    g.clip();
    function line(path: number[]) {
      g.beginPath();
      for (let k = 0; k < path.length; k += 2)
        g.lineTo(path[k]! + rng.range(-0.029, 0.029), path[k + 1]! + rng.range(-0.052, 0.057));
      g.stroke();
    }
    if (j === 6) {
      for (let k = 0; k < 7; k++) {
        g.fillStyle = 'rgb(' + Math.round(rng.range(133, 218)) + ',0,0)';
        g.fillRect(-4.47, -28 + k * 2.27, 8.94, 0.23);
      }
    } else if (j === 15) {
      for (let k = 0; k < 21; k++) {
        const v = -42 + k * 4.12;
        const x = -4.27 + Math.sin((Math.PI * k) / 21) * 4.7;
        g.fillStyle = 'rgb(' + Math.round(rng.range(91, 161)) + ',0,0)';
        g.strokeStyle = '#000056';
        g.lineWidth = 0.17;
        g.beginPath();
        g.moveTo(-4.51, v);
        g.lineTo(x, v + 0.49);
        g.lineTo(x + rng.range(0.13, 0.44), v + 4.02);
        g.lineTo(-4.5, v + 4);
        g.fill();
        g.stroke();
      }
    }
    const count = [1, 5, 11, 12, 13].includes(j) ? 14 : j === 15 ? 2 : 7;
    for (let k = 0; k < count; k++) {
      g.save();
      const start = j === 6 ? 4 : -40;
      const y = start + ((40 - start) * (k + rng.range(0.1, 0.8))) / count;
      g.translate(rng.range(-2.84, 2.22), y);
      g.rotate(rng.range(-0.56, 0.48));
      const scale = rng.range(0.66, 1.35);
      g.scale(scale, scale);
      g.lineWidth = rng.range(0.116, 0.25);
      const v = Math.round(rng.range(106, 236));
      g.strokeStyle = 'rgb(' + (k % 5 ? v + ',0' : '0,' + v) + ',0)';
      if (k === 2 || k === 10) {
        const caption = captions[(k + j) % captions.length]!;
        g.scale(0.78, 2.84);
        g.translate(-caption.length * 0.65, -0.5);
        g.lineWidth = 0.102;
        for (const letter of caption) {
          for (const stroke of letters[letter]!) line(stroke);
          g.translate(letter === '.' ? 0.57 : 1.3, rng.range(-0.044, 0.044));
        }
      } else if (k % 3 === 0) {
        const rim = [];
        for (let i = 0; i <= 18; i++) {
          const a = (2 * Math.PI * i) / 18;
          rim.push(Math.sin(a) * 1.22, Math.cos(a) * 1.62);
        }
        line(rim);
        line([-0.37, -0.19, -0.42, 0.65, 0.22, 0.73, 0.64, 0.11, 0.01, -0.91]);
      } else if (k % 2) {
        line([-1.62, -0.77, -0.28, 1.17, 0.22, 0.37, 0.82, 0.9, 1.62, -0.91, -1.62, -0.77]);
      } else {
        line([-1.71, -0.51, -0.16, 0.48, 1.83, -0.59]);
        line([-1.71, 0.1, -0.16, 1.2, 1.83, 0.14]);
      }
      g.restore();
    }
    g.globalCompositeOperation = 'destination-out';
    for (let k = 0; k < 3700; k++) {
      g.globalAlpha = rng.range(0.13, 0.85);
      g.fillRect(
        rng.range(-4.9, 4.9),
        rng.range(-46, 46),
        rng.range(0.021, 0.164),
        rng.range(0.053, 0.43),
      );
    }
    g.restore();
  }
  const lookup = new THREE.DataTexture(routes, 4096, 1);
  lookup.needsUpdate = true;
  const paint = new THREE.CanvasTexture(sheet);
  paint.premultiplyAlpha = true;
  paint.anisotropy = 8;
  owned.push(lookup, paint);
  const site = texture(lookup, vec2(uv().y.div(8 * 4096), 0.5))
    .mul(255)
    .round();
  const delta = uv().y.sub(site.b.mul(256).add(site.a));
  const x = uv()
    .x.mul(26 / 1280)
    .add(0.125)
    .add(site.r.div(256));
  const y = delta.div(384).clamp(-0.124, 0.124).add(0.875).sub(site.g.div(256));
  const mask = smoothstep(44, 47, delta.abs())
    .oneMinus()
    .mul(site.b.min(1))
    .mul(smoothstep(4.1, 4.75, uv().x.abs()).oneMinus());
  return texture(paint, vec2(x, y)).rgb.mul(mask);
}
