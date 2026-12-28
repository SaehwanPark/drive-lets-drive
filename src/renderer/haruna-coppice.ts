import { smoothstep } from '../shared/math';
import type { CrossSection } from './haruna-contours';
import type { Hillside } from './haruna-earth';
import type { Point } from './mesh-batch';

export interface Tree {
  x: number;
  y: number;
  z: number;
  yaw: number;
  form: number;
  wide: number;
  deep: number;
  tall: number;
  light: number;
  warm: number;
  gold?: number;
}

const bend = (index: number) => smoothstep(1972, 1980, index) * smoothstep(2005, 1996, index);

// Keep the rooted forest between the two roads. Treat a shallow hollow
// and a projecting shoulder differently even at the same distance below
// the rail. This is a growth model on the fitted D15 terrain, not a
// survey of the species or age of individual trees.
export function growCrown(tree: Tree, hill: Hillside, section: CrossSection) {
  const { index, gap, side, height } = section;
  const stand = bend(index) * smoothstep(43, 25, gap);
  if (!stand) return;
  const { x, y, z } = tree;
  const surrounding =
    hill.ground(x - 2.5, z) +
    hill.ground(x + 2.5, z) +
    hill.ground(x, z - 2.5) +
    hill.ground(x, z + 2.5);
  const hollow = smoothstep(-0.2, 0.2, surrounding * 0.25 - y);
  if (tree.form < 10) {
    if (side < 0) return;
    // The high stems on the lip still frame the view. In the falling
    // ground behind them, sheltered leaders rise above exposed beeches.
    const bank = stand * smoothstep(7, 11, gap) * smoothstep(0.2, 0.48, (height - y) / gap);
    // Mix three of the kit's cedar silhouettes into the deepest pockets.
    if (bank > 0.8 && hollow > 0.78 && tree.form < 3) tree.form += 6;
    tree.tall *= 1 + bank * (0.27 * hollow - 0.064);
    tree.wide *= 1 - bank * (0.13 + 0.18 * hollow);
    tree.deep *= 1 - bank * 0.16;
    tree.light *= 1 - bank * (0.12 + 0.24 * hollow);
    tree.warm -= bank * 0.86;
    return;
  }

  // Thin, upright saplings reach above the lower, spreading shrub
  // layer. Never widen the original road and sign clearance envelopes.
  const shrub = tree.form >= 14;
  // The inner wedge alternates small exposed shelves and tall hummocks.
  // Let the stone show through between neighbouring groups of low leaves.
  if (shrub && side < 0) {
    const shelf = stand * smoothstep(5.4, 1.8, gap) * smoothstep(0.45, 1.34, y - height);
    const pocket = smoothstep(-0.6, 0.85, Math.sin(x * 0.9 + z * 0.52) - 0.51 * hollow);
    tree.tall *= 1 - 0.71 * shelf * pocket;
    tree.wide *= 1 - 0.38 * shelf * pocket;
    tree.deep *= 1 - 0.44 * shelf * pocket;
    tree.light *= 1 - 0.23 * shelf;
  }
  const lift = shrub ? 0.46 * hollow - 0.46 : 0.7 * hollow - 0.25;
  tree.tall *= 1 + stand * lift;
  if (!shrub && side > 0) {
    // Between the lip and the mature trees below it, young leaders grow
    // up through the sun gap. Retain a lower tier on the convex spurs.
    const gully =
      smoothstep(7, 10, gap) * smoothstep(18, 12, gap) * smoothstep(3.5, 5.5, height - y);
    const growth = Math.min(0.13 + 1.24 * hollow, Math.max(0, 1.64 - tree.tall));
    tree.tall += stand * gully * growth;
  }
  tree.wide *= 1 - stand * (shrub ? 0.09 : 0.19 + hollow * 0.18);
  tree.deep *= 1 - stand * (shrub ? 0.04 : 0.26 - hollow * 0.13);
  tree.light *= 1 - stand * (0.23 + 0.22 * (1 - hollow));
  tree.warm -= stand * (0.68 + hollow * 0.55);
}

// Colonies cross the three-metre construction joints. The exposed bank
// dries out sooner than the hollow above the drain. Short plants remain
// between the tufts, leaving room for the soil and fallen leaves to show.
export function groundCover(hill: Hillside, index: number, gap: number, base: Point, rail = false) {
  const active = bend(index) * smoothstep(2.6, 0.7, gap);
  if (!active) return 1;
  const [x, , z] = base;
  const grade = hill.ground(x, z);
  const fall =
    grade -
    Math.min(
      hill.ground(x + 3, z),
      hill.ground(x - 3, z),
      hill.ground(x, z + 3),
      hill.ground(x, z - 3),
    );
  const dry = smoothstep(0.12, 0.97, fall);
  const patch =
    Math.sin(x * 0.87 - z * 0.76 + Math.cos(z * 0.97)) +
    0.72 * Math.sin(x * 1.63 + z * 1.29) +
    0.38 * Math.cos(z * 3.14 - x * 2.25);
  const edge = smoothstep(-0.54, 0.53, gap);
  const swale = smoothstep(-1.28, 1.43, patch + 0.74 * edge - 0.59 * dry);
  // Short, sheltered clumps survive by the feet of the posts even
  // where most of the narrow gravel strip is bare.
  const post = Math.hypot(3 * (index - Math.round(index)), gap - 0.17);
  const shelter = rail ? smoothstep(0.57, 0.13, post) * (0.96 - 0.26 * dry) : 0;
  const fill = Math.max(swale, shelter);
  return 1 + active * (fill * (0.91 + 0.21 * edge) - 0.71);
}
