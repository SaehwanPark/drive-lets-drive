import * as T from 'three';
import { descentLayout, repairLayout, routeLayout } from '../shared/haruna-repairs';
import { SeededRng } from '../shared/math';
import type { Track } from '../shared/circuit/track';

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
// Distances run downhill from the previous join.
export function openingRepairs(span: number) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 8192;
  const g = c.getContext('2d')!;
  g.fillStyle = '#000';
  g.fillRect(0, 0, c.width, c.height);
  g.setTransform(c.width / 8, 0, 0, c.height / span, c.width / 2, 0);
  g.lineJoin = 'round';
  g.lineCap = 'round';
  g.globalCompositeOperation = 'lighter';
  const { rng } = descentLayout((s, length, outer, inner, waviness, green) => {
    g.beginPath();
    g.moveTo(outer, s);
    for (let k = 0; k <= 31; k++) g.lineTo(inner + waviness[k]!, s + 0.11 + (k * length) / 31);
    g.lineTo(outer, s + length);
    g.closePath();
    g.fillStyle = 'rgb(0,' + green + ',0)';
    g.fill();
    g.strokeStyle = '#ae1000';
    g.lineWidth = 0.026;
    g.stroke();
  });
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

// Sixteen strips share the same world origin on both runs. Duplicate
// the two metres at each end so a cut through a repair stays continuous.
export function passAtlas(track: Track) {
  const { patches, start, end, at, meadow } = routeLayout(track);
  const cols = 16,
    span = (end - start) / cols;
  const canvas = document.createElement('canvas');
  canvas.width = 4096;
  canvas.height = 4096;
  const c = canvas.getContext('2d')!;
  c.fillStyle = '#000';
  c.fillRect(0, 0, 4096, 4096);
  const random = new SeededRng(84178);
  const curves = [
    693, 801, 932, 955, 1069, 1157, 1205, 1433, 1459, 1615, 1677, 2236, 2269, 2310, 2343, 2433,
    2469, 2543, 2618, 2790, 2856, 2987, 3067, 3132,
  ];
  for (let j = 0; j < cols; j++) {
    const low = start + j * span;
    c.save();
    c.beginPath();
    c.rect(j * 256, 0, 256, 4096);
    c.clip();
    c.globalCompositeOperation = 'lighter';
    const ratio = canvas.height / (span + 4);
    c.setTransform(32, 0, 0, ratio, j * 256 + 128, (2 - low) * ratio);
    for (const { x, y, length, half, green } of patches) {
      if (y > low + span + 2 || y + length < low - 2) continue;
      c.beginPath();
      for (const side of [-1, 1]) {
        for (let k = 0; k <= 41; k++) {
          const t = side === 1 ? k / 41 : 1 - k / 41;
          c.lineTo(
            x + side * (half + 0.035 * Math.sin(t * 37 + y) + 0.017 * Math.sin(117 * t)),
            y + t * length,
          );
        }
      }
      c.closePath();
      c.fillStyle = 'rgb(0,' + green + ',0)';
      c.fill();
      c.lineWidth = 0.034;
      c.strokeStyle = '#931000';
      c.stroke();
    }
    for (let k = 0; k < (j < 2 ? 116 : 232); k++) {
      let y = low + random.range(0, span - 12);
      let x = random.range(-3.32, 3.32);
      const n = Math.floor(random.range(6, 48));
      c.beginPath();
      c.moveTo(x, y);
      for (let l = 0; l < n; l++) {
        x += random.range(-0.122, 0.122);
        y += random.range(-0.051, 0.324);
        c.lineTo(x, y);
      }
      c.strokeStyle = '#930000';
      c.lineWidth = random.range(0.011, 0.031);
      c.stroke();
    }
    // Braking arcs follow the approach to each actual tangent reversal.
    for (const centre of curves) {
      const s = at(centre);
      if (s < low - 73 || s > low + span + 73) continue;
      const rng = new SeededRng(centre);
      const i = track.direction === 'reverse' ? track.points.length - 1 - centre : centre;
      const a = track.points[i - 6]!,
        b = track.points[i + 6]!;
      const sign = Math.sign(
        (a.rx * b.rz - a.rz * b.rx) * (track.direction === 'reverse' ? -1 : 1),
      );
      for (const direction of [-1, 1])
        for (let n = 0; n < 11; n++) {
          const y = s + direction * rng.range(18, 65),
            d = -direction * rng.range(8, 21);
          const axis = direction * rng.range(1.08, 1.81);
          const grade = c.createLinearGradient(0, y, 0, y + d);
          grade.addColorStop(0, '#000');
          grade.addColorStop(0.55, '#00004b');
          grade.addColorStop(1, '#000');
          c.lineWidth = rng.range(0.064, 0.155);
          c.strokeStyle = grade;
          for (const tire of [-0.738, 0.738]) {
            c.beginPath();
            c.moveTo(axis + tire, y);
            c.quadraticCurveTo(
              axis + tire + 0.21 * sign,
              y + 0.61 * d,
              axis + tire - 0.46 * sign,
              y + d,
            );
            c.stroke();
          }
        }
    }
    c.restore();
  }
  return { map: surfaceMap(canvas), cols, span, start, meadow };
}
