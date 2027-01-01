import type { RoadEdge } from '../shared/road-graph';
import { SeededRng } from '../shared/math';
import { AvenueCrown } from './avenue-leaves';
import type { cityExposure, streetCrown, SiteTree } from './city-exposure';
import { polar } from './foliage';
import type { Point } from './mesh-batch';
import { loganPaths } from './park-walks';

// Positive local X carries the long limb. Keep the four walks and the
// sightline across the spray between trees, even where the lawn is empty.
function islandGap(x: number, z: number) {
  const u = x + 320,
    v = z + 315;
  let gap = Math.hypot(u, v) - 5.76;
  for (const { sx, sz, length } of loganPaths) {
    const d = u * sx + v * sz;
    if (d > 5.548 && d < length) gap = Math.min(gap, Math.abs(u * sz - v * sx) - 1.456);
  }
  return gap;
}

// Survey at setup only. A flank with a smaller neighbour can support a longer
// fork. Stop short of the intersections at both ends of parkway_0_0_f.
export function parkwayCrown(
  site: ReturnType<typeof streetCrown>,
  trees: readonly SiteTree[],
  survey: ReturnType<typeof cityExposure>,
  avenue: RoadEdge | undefined,
) {
  const { placement: t, form } = site;
  if (!avenue || t.district !== 'parkway' || (form !== 'plane' && form !== 'upright')) return site;
  const row = form === 'plane';
  const [x, , z] = t.center;
  const neighbours = trees.filter(
    ({ center: c }) => c !== t.center && Math.hypot(c[0] - x, c[2] - z) < (row ? 21 : 12),
  );
  const reach = row ? 7 : 3.6;
  // Allow for both crown radii. Close pairs keep a rising leader.
  const crowded =
    !row &&
    neighbours.some(
      ({ center: c, size }) => Math.hypot(c[0] - x, c[2] - z) < 2.32 * (t.size[0] + size[0]),
    );
  let best = -Infinity,
    yaw = t.yaw;
  for (let i = 0; i < 16; i++) {
    const a = t.yaw + (i * Math.PI) / 8;
    const dx = Math.cos(a),
      dz = -Math.sin(a);
    const px = x + reach * dx,
      pz = z + reach * dz;
    const { light, clearance } = survey(px, pz, 7);
    let gap = Math.min(clearance, reach * 1.5);
    for (const { center, size } of neighbours) {
      gap = Math.min(gap, Math.hypot(center[0] - px, center[2] - pz) - size[0] * (row ? 4 : 2));
    }
    const along = (px - avenue.startX) * avenue.dirX + (pz - avenue.startZ) * avenue.dirZ;
    const corridor = row
      ? Math.min(0, along - 16.4, avenue.lengthM - 16.4 - along) +
        6 * Math.abs(avenue.dirX * dx + avenue.dirZ * dz)
      : Math.min(1.8, islandGap(px, pz));
    const score = gap + corridor + light * 2;
    if (score > best) {
      best = score;
      yaw = a;
    }
  }
  const shape: ParkShape = row
    ? t.size[0] >= 1.78
      ? 'arching'
      : 'ascending'
    : !crowded && best > 6.4
      ? 'lawn'
      : 'sheltered';
  return { form: shape, placement: { ...t, yaw } } as const;
}

// Each scaffold is a fork anchored on the existing trunk, with a distinct
// height, reach and bearing. The lower lateral fans and the rising leader
// share their elbows with the leaf-bearing twigs.
// [height on trunk, fork X, fork Y, fork Z] in metres before instance scaling.
const arch = [
  [3.74, 4.36, 5.34, 0.28],
  [3.94, -2.51, 5.94, 1.23],
  [4.32, 1.12, 6.47, -2.86],
  [4.62, 2.24, 7.64, 1.87],
  [4.91, -2.14, 7.41, -1.31],
  [5.17, -0.66, 6.45, 2.71],
  [5.36, 0.68, 8.62, -0.27],
] as const;
const rising = [
  [3.84, -1.19, 5.48, -1.72],
  [4.15, 2.95, 6.75, -0.54],
  [4.48, 0.58, 5.61, 2.18],
  [4.68, -2.13, 7.68, 0.38],
  [4.93, 1.05, 8.18, -1.93],
  [5.22, 1.38, 8.82, 1.31],
  [5.34, -0.48, 9.39, -0.67],
] as const;

export type ParkShape = 'arching' | 'ascending' | 'lawn' | 'sheltered';

export function parkBranches(shape: ParkShape) {
  const row = shape === 'arching' || shape === 'ascending';
  const wide = shape === 'arching' || shape === 'lawn';
  const rng = new SeededRng(wide ? 1843 : 5411);
  const tree = new AvenueCrown();
  const span = row ? 1 : wide ? 0.47 : 0.41;
  for (const [base, x, y, z] of wide ? arch : rising) {
    const angle = Math.atan2(z, x);
    const height = shape === 'sheltered' ? y + (y - base) * 0.3 : y;
    const elbow = polar(
      angle + rng.range(-0.32, 0.32),
      span * Math.hypot(x, z) * 0.52,
      base + (height - base) * (wide ? 0.66 : 0.47),
    );
    tree.limb([0, base, 0], elbow, 0.157 - (base - 3.6) * 0.029, 0.09);
    for (const side of [-1, 0, 1]) {
      const axis = angle + side * rng.range(0.68, 1.23);
      const offset = polar(axis, span * (side === 0 ? 0.17 : 1.18), rng.range(-0.34, 0.48));
      const tip: Point = [span * x + offset[0], height + offset[1], span * z + offset[2]];
      tree.limb(elbow, tip, 0.079, 0.025);
      for (let i = 0; i < 5; i++) {
        const a = axis + 1.257 * i + rng.range(-0.33, 0.33);
        const width = polar(
          a + 1.57,
          rng.range(0.89, 1.56) * (row ? 1 : 0.63),
          rng.range(-0.25, 0.25),
        );
        const hanging = i === 0 && side !== 0;
        const sweep = polar(
          a,
          rng.range(0.48, 1.68) * span,
          hanging ? -0.73 : rng.range(1.17, 2.72),
        );
        const end = (s: number, l: number): Point => [
          tip[0] + s * width[0] + l * sweep[0],
          tip[1] + s * width[1] + l * sweep[1],
          tip[2] + s * width[2] + l * sweep[2],
        ];
        const tone = (0.78 + (y - 5) * 0.17) * rng.range(0.79, 1.32);
        tree.quad(
          [end(-1, -0.12), end(1, -0.12), end(-1, 1), end(1, 1)],
          48 / 560,
          1,
          tone * 0.76,
          tone * (hanging ? 0.96 : 1.82),
        );
      }
    }
  }
  return tree.build();
}
