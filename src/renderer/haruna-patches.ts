import * as T from 'three';
import { SeededRng } from '../shared/math';
import { repairLayout } from '../shared/haruna-repairs';

// Unique metres down the pass. R = open aggregate / tar joints, G = newer
// repairs, B = braking scuffs. This drawing is never reused on the next bend.
export function repairs(span: number, mirror: number) {
  const c = document.createElement('canvas');
  const w = (c.width = 512),
    h = (c.height = 8192);
  const g = c.getContext('2d')!;
  g.fillStyle = '#000';
  g.fillRect(0, 0, w, h);
  g.setTransform(w / 8, 0, 0, h / span, w / 2, 0);
  g.globalCompositeOperation = 'lighter';
  g.lineJoin = 'round';
  g.lineCap = 'round';

  const { patches, rng } = repairLayout(span, (line, width) => {
    const path = new Path2D();
    path.moveTo(line[0]!, line[1]!);
    for (let i = 2; i < line.length; i += 2) path.lineTo(line[i]!, line[i + 1]!);
    g.strokeStyle = '#430000';
    g.lineWidth = width * 3.9;
    g.stroke(path);
    g.strokeStyle = '#d10000';
    g.lineWidth = width;
    g.stroke(path);
  });
  for (const { x, y, half, length, green } of patches) {
    g.beginPath();
    g.moveTo(x - half, y);
    g.lineTo(x + half, y - 0.04);
    g.lineTo(x + half + 0.014, y + length);
    g.lineTo(x - half - 0.023, y + length + 0.03);
    g.closePath();
    g.fillStyle = 'rgb(0,' + green + ',0)';
    g.fill();
    g.strokeStyle = '#a80800';
    g.lineWidth = 0.027;
    g.stroke();
  }
  for (const side of [-1, 1]) {
    for (let j = 0; j < 44; j++) {
      const start = mirror + rng.range(-76, 32);
      const length = rng.range(5, 43);
      const offset = side * rng.range(1.33, 1.69);
      const drift = rng.range(-0.34, 0.33);
      for (const tire of [-0.735, 0.735]) {
        const p = new Path2D();
        for (let s = 0; s <= length; s += 0.28) {
          const y = start + s;
          const x = tire + offset + Math.sin((y - mirror) * 0.104) * 0.239 + (drift * s) / length;
          p.lineTo(x, y);
        }
        const ink = g.createLinearGradient(0, start, 0, start + length);
        ink.addColorStop(0, '#000000');
        ink.addColorStop(0.4, 'rgb(0,0,' + Math.floor(rng.range(17, 142)) + ')');
        ink.addColorStop(1, '#000000');
        g.strokeStyle = ink;
        g.lineWidth = rng.range(0.022, 0.158);
        g.stroke(p);
      }
    }
  }
  // Short, overlapping saw cuts from two shoulder repairs. Both end
  // before the centre stripe. Keep the original braking marks underneath.
  for (const [start, length, width] of [
    [-31.7, 7.2, 0.34],
    [11.6, 12.4, 0.44],
  ] as const) {
    const y = mirror + start;
    g.beginPath();
    g.moveTo(-3.49, y);
    for (let j = 0; j <= 18; j++) {
      const offset = j < 4 ? 0.13 : j > 14 ? -0.17 : 0;
      g.lineTo(-3 + width + offset + rng.range(-0.018, 0.018), y + (length * j) / 18 + 0.12);
    }
    g.lineTo(-3.49, y + length);
    g.fillStyle = '#007400';
    g.fill();
    g.lineWidth = 0.032;
    g.strokeStyle = '#8b1400';
    g.stroke();
  }
  return surfaceMap(c);
}

// A narrowing strip beside the uphill drain, a seam where the shaded
// left turn was resurfaced and braking wear before the first hairpin.
// Distances run downhill from the previous join. No audio events here.
export function openingRepairs(span: number) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 8192;
  const g = c.getContext('2d')!;
  const rng = new SeededRng(80314);
  g.fillStyle = '#000';
  g.fillRect(0, 0, c.width, c.height);
  g.setTransform(c.width / 8, 0, 0, c.height / span, c.width / 2, 0);
  g.lineJoin = 'round';
  g.lineCap = 'round';
  g.globalCompositeOperation = 'lighter';
  for (const [s, length, outer, inner] of [
    [24, 18, -3.49, -2.35],
    [99, 3.44, -3.31, -0.81],
    [166, 12, 1.87, 3.32],
    [193, 29, -3.38, -0.21],
    [241, 5.43, -3.39, -1.99],
    [291, 18.62, -3.42, -2.72],
    [366, 8.9, -2.93, -1.03],
    [416, 11.71, 2.73, 3.44],
  ] as const) {
    g.beginPath();
    g.moveTo(outer, s);
    for (let k = 0; k <= 31; k++)
      g.lineTo(
        inner + rng.range(-0.03, 0.03) + Math.sin(0.28 * k) * 0.046,
        s + 0.11 + (k * length) / 31,
      );
    g.lineTo(outer, s + length);
    g.closePath();
    g.fillStyle = 'rgb(0,' + Math.floor(rng.range(76, 171)) + ',0)';
    g.fill();
    g.strokeStyle = '#ae1000';
    g.lineWidth = 0.026;
    g.stroke();
  }
  for (let n = 0; n < 224; n++) {
    let x = (n % 2 ? 1 : -1) * rng.range(0.24, 3.27);
    let s = rng.range(2, span - 9);
    g.beginPath();
    g.moveTo(x, s);
    for (let k = 0; k < rng.range(5, 57); k++) {
      s += rng.range(-0.042, 0.21);
      x += rng.range(-0.077, 0.078);
      g.lineTo(x, s);
    }
    g.strokeStyle = '#8b0000';
    g.lineWidth = rng.range(0.011, 0.025);
    g.stroke();
  }
  for (const [bend, turn] of [
    [113, -1],
    [261, 1],
    [span - 9, 1],
  ] as const)
    for (let j = 0; j < 24; j++) {
      const s = bend - rng.range(12, 65),
        length = rng.range(4, 22);
      const offset = (j % 2 ? 1 : -1) * rng.range(1.31, 1.87);
      const stain = g.createLinearGradient(0, s, 0, s + length);
      stain.addColorStop(0, '#000');
      stain.addColorStop(0.57, '#00004b');
      stain.addColorStop(1, '#000');
      g.strokeStyle = stain;
      g.lineWidth = rng.range(0.045, 0.156);
      for (const tire of [-0.71, 0.71]) {
        g.beginPath();
        for (let j = 0; j < 31; j++)
          g.lineTo(offset + tire + turn * 0.42 * (j / 30) ** 2, s + (length * j) / 30);
        g.stroke();
      }
    }
  return surfaceMap(c);
}
function surfaceMap(c: HTMLCanvasElement) {
  const map = new T.CanvasTexture(c);
  map.flipY = false;
  map.anisotropy = 8;
  return map;
}
