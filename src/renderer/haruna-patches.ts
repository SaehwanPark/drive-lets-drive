import * as T from 'three';
import { SeededRng } from '../shared/math';

// Unique metres down the pass. R = open aggregate / tar joints, G = newer
// repairs, B = braking scuffs. This drawing is never reused on the next bend.
export function repairs(span: number, mirror: number) {
  const c = document.createElement('canvas');
  const w = (c.width = 512),
    h = (c.height = 8192);
  const g = c.getContext('2d')!;
  const rng = new SeededRng(25894);
  g.fillStyle = '#000';
  g.fillRect(0, 0, w, h);
  g.setTransform(w / 8, 0, 0, h / span, w / 2, 0);
  g.globalCompositeOperation = 'lighter';
  g.lineJoin = 'round';
  g.lineCap = 'round';

  function fissure(x: number, y: number, a: number, n: number, fork: boolean) {
    const width = rng.range(0.007, 0.017);
    const path = new Path2D();
    path.moveTo(x, y);
    let heading = a;
    for (let j = 0; j < n; j++) {
      const split = heading + rng.range(-0.83, 0.83);
      const d = rng.range(0.033, 0.184);
      x += d * Math.sin(split);
      y += d * Math.cos(split);
      heading = heading * 0.7 + a * 0.3 + rng.range(-0.28, 0.28);
      path.lineTo(x, y);
      if (fork && rng.next() < 0.04)
        fissure(x, y, a + rng.range(-1.46, 1.46), rng.range(3, 19), false);
    }
    g.strokeStyle = '#430000';
    g.lineWidth = width * 3.9;
    g.stroke(path);
    g.strokeStyle = '#d10000';
    g.lineWidth = width;
    g.stroke(path);
  }
  for (let j = 0; j < 154; j++) {
    const x = rng.next() < 0.65 ? rng.range(1.95, 3.1) : rng.range(0.1, 2.57);
    fissure(
      x * (j % 2 ? 1 : -1),
      rng.range(0, span),
      rng.range(-0.41, 0.41),
      rng.range(8, 86),
      true,
    );
  }
  for (let j = 0; j < 17; j++) {
    const y = rng.range(6, span - 15);
    const side = j % 2 ? 1 : -1;
    const x = side * rng.range(0.63, 3.2);
    const half = rng.range(0.235, 0.63);
    const length = rng.range(0.81, 6.8);
    g.beginPath();
    g.moveTo(x - half, y);
    g.lineTo(x + half, y - 0.04);
    g.lineTo(x + half + 0.014, y + length);
    g.lineTo(x - half - 0.023, y + length + 0.03);
    g.closePath();
    g.fillStyle = 'rgb(0,' + Math.round(rng.range(81, 187)) + ',0)';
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
  const map = new T.CanvasTexture(c);
  map.flipY = false;
  map.anisotropy = 8;
  return map;
}
