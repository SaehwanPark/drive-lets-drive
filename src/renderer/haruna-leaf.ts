import * as T from 'three';
import { SeededRng, clamp } from '../shared/math';

type Brush = CanvasRenderingContext2D;
type Tip = readonly [number, number];
function point([x, y]: Tip, a: number, r: number): Tip {
  return [x + r * Math.cos(a), y + r * Math.sin(a)];
}
function twig(g: Brush, a: Tip, b: Tip, w: number, tint: string) {
  g.beginPath();
  g.moveTo(...a);
  g.lineTo(...b);
  g.lineWidth = w;
  g.strokeStyle = tint;
  g.stroke();
}
function shade(light: number, red: number, blue: number) {
  const n = (x: number) => Math.round(clamp(x, 0, 255));
  return (
    'rgb(' +
    n(light * (0.855 * red + 0.121)) +
    ' ' +
    n(light) +
    ' ' +
    n(light * (0.853 * blue + 0.112)) +
    ')'
  );
}

// A blade has a darker folded half, a petiole and a highlight on the
// central vein. Smaller leaves foreshorten independently on the twig.
function blade(
  g: Brush,
  rng: SeededRng,
  root: Tip,
  a: number,
  l: number,
  light: number,
  fine: boolean,
) {
  const w = l * rng.range(fine ? 0.081 : 0.139, fine ? 0.192 : 0.338);
  const shift = rng.range(-0.36, 0.36);
  const r = rng.range(0.677, 0.892),
    b = rng.range(0.373, 0.552);
  g.save();
  g.translate(...root);
  g.rotate(a);
  for (const s of [-1, 1]) {
    g.beginPath();
    g.moveTo(0.109 * l, 0);
    if (fine) {
      g.lineTo(l * 0.42, w * s * 0.8);
      g.lineTo(l * 0.363, w * s * 1.51);
      g.lineTo(l * 0.594, w * s * 0.87);
      g.lineTo(l * 0.672, w * s * 1.21);
      g.lineTo(l * 0.782, w * s * 0.46);
      g.lineTo(l, 0);
    } else {
      g.bezierCurveTo(0.31 * l, w * s * 1.32, 0.651 * l, w * s * 0.977, l, 0);
    }
    g.quadraticCurveTo(0.56 * l, w * shift, 0.105 * l, 0);
    g.closePath();
    g.fillStyle = shade(light * (s > 0 ? 1 : 0.758), r, b);
    g.fill();
  }
  g.beginPath();
  g.moveTo(0, 0);
  g.quadraticCurveTo(0.48 * l, w * shift, l * 0.885, 0);
  g.lineWidth = rng.range(0.42, 1.27);
  g.strokeStyle = shade(light * 1.1, 0.89, 0.51);
  g.stroke();
  g.restore();
}

function broad(g: Brush, rng: SeededRng, fine: boolean) {
  const trunk: Tip[] = [[0, 256]];
  const angle = rng.range(-0.14, 0.14);
  let prev = trunk[0]!;
  for (let i = 1; i <= 16; i++) {
    const q = point(prev, angle + rng.range(-0.14, 0.14), rng.range(22, 31));
    twig(g, prev, q, 8.2 - i * 0.4, '#635038');
    trunk.push(q);
    prev = q;
  }
  const cluster = (p: Tip, theta: number, len: number, brightness: number) => {
    const n = 6 + Math.floor(rng.next() * 4);
    for (let k = 0; k < n; k++) {
      const q = point(p, theta + rng.range(-0.38, 0.38), len / n);
      twig(g, p, q, 1.94 - k * 0.108, '#736941');
      const l = rng.range(22, 49) * (1 - k * 0.027);
      const a = theta + (k % 2 === 0 ? -1 : 1) * rng.range(0.57, 1.26);
      blade(g, rng, q, a, l, brightness * rng.range(0.74, 1.18), fine);
      if (k === n - 1) blade(g, rng, q, theta, l * 0.91, brightness, fine);
      p = q;
    }
  };
  for (let j = 0; j < 18; j++) {
    const s = j % 2 === 1 ? 1 : -1;
    const t = (j + 0.36) / 18;
    const a = angle + s * rng.range(0.72, 1.38);
    const len = (127 + Math.sin(t * Math.PI) * 91) * rng.range(0.73, 1.08);
    let p = trunk[Math.floor(t * 13) + 1]!;
    const value = rng.range(109, 187) * (1 + t * 0.14);
    for (let k = 0; k < 5; k++) {
      const q = point(p, a + rng.range(-0.24, 0.24), len / 6);
      twig(g, p, q, 3.71 - 0.424 * k, '#715E3C');
      const angle = a + (k % 2 ? s : -s) * rng.range(0.44, 1.03);
      cluster(q, angle, rng.range(43, 89), value * rng.range(0.73, 1.17));
      p = q;
    }
    cluster(p, a, len * 0.231, value * 1.16);
  }
  for (let i = 12; i < 17; i++)
    cluster(trunk[i]!, angle + rng.range(-1.26, 1.26), rng.range(36, 73), rng.range(148, 211));
}

function needles(g: Brush, rng: SeededRng) {
  const start: Tip = [0, 256];
  let p = start;
  const a = rng.range(-0.13, 0.13);
  const color = (light: number) => shade(light, 0.664, 0.612);
  for (let i = 0; i < 29; i++) {
    const q = point(p, a + rng.range(-0.21, 0.21), 15.32);
    const s = i % 2 ? 1 : -1;
    const phi = a + s * rng.range(0.82, 1.47);
    const reach = (1 - i * 0.022) * rng.range(125, 233);
    const base = rng.range(95, 169);
    twig(g, p, q, 7.4 - 0.193 * i, '#5B4D38');
    let root = q;
    for (let j = 0; j < 14; j++) {
      const side = j % 2 ? 1 : -1;
      const k = phi - side * rng.range(0.42, 1.05);
      const mid = point(root, phi + rng.range(-0.25, 0.25), reach / 15);
      twig(g, root, mid, 3 - j * 0.11, '#5C623B');
      const l = rng.range(31, 79) * (1 - 0.032 * j);
      const end = point(mid, k, l);
      const light = base * (0.88 + 0.019 * j) * rng.range(0.77, 1.14);
      twig(g, mid, end, 3.67, color(light * 0.79));
      for (let m = 0; m < 18; m++) {
        const from = point(mid, k, (l * m) / 18);
        const angle = k + (m % 2 ? -1 : 1) * rng.range(0.329, 0.94);
        const tip = point(from, angle, rng.range(13, 25) * (1 - 0.029 * m));
        twig(g, from, tip, rng.range(1.61, 3.71), color(light * rng.range(0.68, 1.29)));
      }
      root = mid;
    }
    p = q;
  }
}

// Layout matches tools/av/haruna33/branch.py. Transparent side margins
// keep the last needle of one shoot out of the next one at distance.
export function leafTexture() {
  const rng = new SeededRng(17943);
  const c = document.createElement('canvas'),
    n = 512;
  c.width = c.height = n * 4;
  const dest = c.getContext('2d')!;
  const draft = document.createElement('canvas');
  const size = (draft.width = draft.height = 768);
  const g = draft.getContext('2d', { willReadFrequently: true })!;
  g.lineCap = 'round';
  for (let k = 0; k < 16; k++) {
    const u = (k % 4) * n,
      v = Math.floor(k / 4) * n;
    g.clearRect(0, 0, size, size);
    g.save();
    g.translate(128, 128);
    if (k >= 8 && k < 12) needles(g, rng);
    else broad(g, rng, k >= 4 && k < 8);
    g.restore();
    // Fit the entire shoot around its root instead of clipping its longest
    // leaves at the cell boundary. Continue the stem to the UV origin.
    const a = g.getImageData(0, 0, size, size).data;
    let left = 113,
      right = 128,
      half = 137;
    for (let y = 0; y < size; y++)
      for (let x = 0; x < size; x++) {
        if (!a[4 * (x + y * size) + 3]) continue;
        left = Math.min(left, x - 9);
        right = Math.max(right, x + 9);
        half = Math.max(half, Math.abs(y - 384) + 10);
      }
    twig(g, [left, 384], [130, 384], 7, '#635038');
    dest.drawImage(draft, left, 384 - half, right - left, half * 2, u + 6, v + 7, n - 13, n - 14);
  }
  const map = new T.CanvasTexture(c);
  map.flipY = false;
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 4;
  return map;
}
