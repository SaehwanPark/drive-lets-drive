import { AvenueCrown, lateralSprays } from './avenue-leaves';
import { SeededRng } from '../shared/math';
import { polar } from './foliage';
import type { Point } from './mesh-batch';

// A short line of planes below Logan, narrow uprights beside the spray,
// and spreading red oaks above the square. Preserve the actual trunk positions.
export function boulevardTree(x: number, z: number, seed: number) {
  if (Math.hypot(x + 320, z + 315) < 29) return 'upright';
  if (x < -405 && x > -629 && z < -405 && z > -628 && Math.abs(x - z) < 47)
    return seed % 5 === 1 ? 'mature' : 'oak';
  if (x < -54 && x > -227 && z < -54 && z > -221 && Math.abs(x - z) < 34) return 'plane';
}

export function grove(kind: 'oak' | 'upright') {
  const oak = kind === 'oak';
  const rng = new SeededRng(oak ? 6721 : 1991);
  const tree = new AvenueCrown();
  const count = oak ? 11 : 7;
  for (let i = 0; i < count; i++) {
    const top = i / (count - 1);
    const angle = i * 2.39996 + rng.range(-0.27, 0.27);
    const base = 3.62 + top * 1.742;
    const spread = oak ? 5.241 : 1.291;
    const reach =
      spread *
      (0.756 + 0.298 * Math.sin(top * 4.04) - Math.pow(top, 7) * 0.462) *
      rng.range(0.788, 1.186);
    const elbow = polar(angle + 0.18, reach * 0.41, base + rng.range(1.054, 1.734));
    tree.limb([0, base, 0], elbow, oak ? 0.16 : 0.112, 0.094);
    for (const side of [-1, 1]) {
      const a = angle + side * rng.range(0.063, 0.421);
      const y = elbow[1] + (oak ? 1.17 + top * 1.577 : 1.356 + top * 2.6) + rng.range(-0.683, 0.54);
      const tip = polar(a, reach * rng.range(0.784, 1.13), y);
      tree.limb(elbow, tip, 0.085, 0.031);
      for (let j = 0; j < 4; j++) {
        const dir = a + j * 1.571 + rng.range(-0.261, 0.261);
        const sweep = polar(
          dir,
          rng.range(0.74, 1.294) * (oak ? 1.971 : 0.77),
          rng.range(1.311, oak ? 2.991 : 3.43),
        );
        const edge = polar(
          dir + 1.571 + rng.range(-0.278, 0.278),
          (oak ? 1.592 : 0.85) * rng.range(0.734, 1.297),
          rng.range(-0.41, 0.377),
        );
        const pos = (sign: number, h: number): Point => [
          tip[0] + h * sweep[0] + sign * edge[0],
          y + h * sweep[1] + sign * edge[1],
          tip[2] + h * sweep[2] + sign * edge[2],
        ];
        const tint = (oak ? 0.83 : 1.11) * rng.range(0.72, 1.45) * (0.921 + 0.84 * top);
        tree.quad(
          [pos(-1, -0.153), pos(1, -0.153), pos(-1, 1), pos(1, 1)],
          48 / 560,
          1,
          tint * 0.85,
          tint * 1.68,
        );
      }
    }
  }
  lateralSprays(tree, oak ? 5.39 : 1.25, oak ? 31253 : 48217);
  return tree.build();
}
