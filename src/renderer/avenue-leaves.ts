import { SeededRng } from '../shared/math';
import { type Crown, polar } from './foliage';
import type { Point } from './mesh-batch';

// Leave apertures under older lateral scaffolds. A few shoots hang out of
// each fork, with a gap between the nearest low leaves and the upright tips.
export function lateralSprays(tree: Crown, radius: number, seed: number) {
  const rng = new SeededRng(seed);
  const n = radius > 3.2 ? 9 : 6;
  for (let i = 0; i < n; ++i) {
    const angle = i * 2.39996 + rng.range(-0.38, 0.38);
    const start = 3.63 + (i / n) * 1.36;
    const r = radius * rng.range(0.55, 1.05);
    const branch = polar(angle, r * 0.52, start + rng.range(0.83, 1.41));
    tree.limb([0, start, 0], branch, 0.104, 0.061);
    for (const side of [-1, 1]) {
      const a = angle + side * rng.range(0.18, 0.52);
      const end = polar(a, r * (side === 1 ? 1 : 0.71), branch[1] + rng.range(0.14, 0.86));
      tree.limb(branch, end, 0.052, 0.018);
      for (let j = 0; j < 3; j++) {
        const b = a + j * 2.097 + rng.range(-0.44, 0.57);
        const across = polar(
          b + 1.571,
          Math.min(0.92, radius * 0.45) * rng.range(0.69, 1.26),
          rng.range(-0.26, 0.27),
        );
        const spread = polar(
          b,
          rng.range(0.46, 0.94) * Math.min(1.5, radius * 0.59),
          rng.range(-0.27, 1.34),
        );
        const point = (s: number, l: number): Point => [
          end[0] + s * across[0] + l * spread[0],
          end[1] + s * across[1] + l * spread[1],
          end[2] + s * across[2] + l * spread[2],
        ];
        const f = rng.range(0.6, 1.23);
        tree.quad(
          [point(-1, -0.09), point(1, -0.09), point(-1, 1), point(1, 1)],
          48 / 560,
          1,
          f * 0.72,
          f * 1.36,
        );
      }
    }
  }
}

// Draw branching midribs and lobed leaves against clear sky. Values are
// modulated by the local daylight estimate and the chosen crown material.
export function avenueLeaves(ctx: CanvasRenderingContext2D) {
  const rng = new SeededRng(23841);
  const palette = [
    '#626468',
    '#747868',
    '#868a68',
    '#8f966d',
    '#9ba679',
    '#afb985',
    '#c1c98e',
    '#dce39e',
    '#f4f2ab',
  ];
  function branch(x: number, y: number, u: number, v: number, w: number, shade: string) {
    ctx.lineWidth = w;
    ctx.strokeStyle = shade;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.quadraticCurveTo(x + 0.37 * (u - x), y + 0.72 * (v - y), u, v);
    ctx.stroke();
  }
  function leaf(x: number, y: number, a: number, r: number, tint: number) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(a);
    ctx.scale(r, r * rng.range(0.63, 1.04));
    ctx.fillStyle = palette[tint]!;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(0.27, -0.61);
    ctx.lineTo(0.59, -0.48);
    ctx.lineTo(0.87, -0.75);
    ctx.lineTo(1, -0.35);
    ctx.lineTo(1.76, 0);
    ctx.lineTo(0.97, 0.27);
    ctx.lineTo(0.74, 0.83);
    ctx.lineTo(0.52, 0.46);
    ctx.lineTo(0.22, 0.54);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = 'rgba(47,60,52,.24)';
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(1.64, 0);
    ctx.lineTo(0.85, 0.41);
    ctx.lineTo(0.33, 0.31);
    ctx.fill();
    ctx.restore();
  }
  branch(256, 502, 253, 148, 9, '#8a785d');
  for (let k = 0; k < 13; k++) {
    const side = k % 2 === 0 ? 1 : -1;
    const x = 249 + side * rng.range(96, 162) * (1 - 0.62 * (k / 12) ** 3);
    const y = 311 - k * 20 + rng.range(-24, 21);
    const base = Math.min(458, y + 156);
    branch(256, base, x, y, 5.4 - k * 0.24, '#8f7d55');
    for (let i = 0; i < 10; i++) {
      const a = i * 2.39996 + rng.range(-0.31, 0.18);
      const r = rng.range(19, 92);
      const u = Math.max(30, Math.min(480, x + r * Math.cos(a)));
      const v = Math.max(37, Math.min(440, y + r * Math.sin(a)));
      branch(x, y, u, v, 2.2, '#998855');
      const tone = 4.4 - 0.009 * v + rng.range(-1.4, 1.25);
      for (let j = 0; j < 45; j++) {
        const t = rng.range(0.03, 1.11);
        const half = j % 2 ? 1 : -1;
        const dir = Math.atan2(v - y, u - x) + half * rng.range(0.24, 1.64);
        const l = t * rng.range(5, 25);
        const px = x + t * (u - x) + Math.cos(dir) * l;
        const py = y + t * (v - y) + Math.sin(dir) * l;
        const tint = Math.floor(Math.max(0, Math.min(8, tone + 1.62 * t + rng.range(-1.02, 2.48))));
        leaf(px, py, dir, rng.range(3.3, 9.6), tint);
      }
    }
  }
}
