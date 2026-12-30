import { AvenueCrown, lateralSprays } from './avenue-leaves';
import { SeededRng } from '../shared/math';
import type { Point } from './mesh-batch';
import { polar } from './foliage';

// Train the tree over the carriageway. Each scaffold divides at the
// elbow. A rising central leader breaks up the rim against the sky.
export function avenueTree(kind: 'plane' | 'locust' | 'mature') {
  const broad = kind !== 'locust';
  const mature = kind === 'mature';
  const rng = new SeededRng(mature ? 5437 : broad ? 3745 : 3576);
  const tree = new AvenueCrown();
  for (let i = 0; i < 8; ++i) {
    const top = i === 7;
    const turn = i * 2.39996 + rng.range(-0.23, 0.23);
    const lift = i / 7;
    const base = 3.51 + 1.84 * lift;
    const reach =
      (mature ? 4.96 : broad ? 2.94 : 2.26) *
      rng.range(0.75, 1.14) *
      (top ? 0.16 : 1 - lift * 0.42);
    const elbow = polar(turn, 0.54 * reach, base + rng.range(0.82, 1.45) + (mature ? 0.83 : 0));
    tree.limb([0, base, 0], elbow, 0.151 - lift * 0.035, 0.079);
    for (const branch of [-1, 1]) {
      const dir = turn + branch * rng.range(0.18, 0.56);
      const r = reach * (branch > 0 ? 0.72 : 1.03);
      const h =
        elbow[1] + (branch > 0 ? 1.2 : 0.57) + rng.range(-0.3, 0.3) + (broad ? 0 : lift * 1.09);
      const tip = polar(dir, r, h);
      tree.limb(elbow, tip, 0.08, 0.026);
      const shade = (broad ? 1.12 : 1.37) * (0.79 + lift * 0.66) * rng.range(0.78, 1.25);
      for (let j = 0; j < 5; j++) {
        const a = dir + j * 1.257 + rng.range(-0.25, 0.25);
        const sweep = j === 0 ? (mature ? 2.48 : 1.26) : rng.range(0.26, 1.09);
        const length = (mature ? 2.76 : broad ? 1.98 : 1.67) * rng.range(0.59, 1.43);
        const radius = (mature ? 1.73 : broad ? 1.21 : 0.91) * rng.range(0.76, 1.31);
        const across = polar(a + 1.57 + rng.range(-0.6, 0.6), radius, 0);
        const offset = polar(a, sweep, 0);
        const lip = (side: number, t: number): Point => [
          tip[0] + side * across[0] + t * offset[0],
          h + t * length + side * 0.13,
          tip[2] + side * across[2] + t * offset[2],
        ];
        const tint = shade * rng.range(0.78, 1.47);
        tree.quad(
          [lip(-1, -0.12), lip(1, -0.12), lip(-1, 1), lip(1, 1)],
          48 / 560,
          1,
          tint * 0.76,
          tint * 1.82,
        );
      }
    }
  }
  lateralSprays(tree, mature ? 4.84 : broad ? 3.06 : 1.92, mature ? 31661 : broad ? 29031 : 48307);
  return tree.build();
}
