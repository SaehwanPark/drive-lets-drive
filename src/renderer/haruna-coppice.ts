import { smoothstep } from '../shared/math';
import type { CrossSection } from './haruna-contours';
import type { Hillside } from './haruna-earth';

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

// Keep the rooted forest between the two roads. Treat a shallow hollow
// and a projecting shoulder differently even at the same distance below
// the rail. This is a growth model on the fitted D15 terrain, not a
// survey of the species or age of individual trees.
export function growCrown(tree: Tree, hill: Hillside, section: CrossSection) {
  const { index, gap, side, height } = section;
  const bend = smoothstep(1972, 1980, index) * smoothstep(2005, 1996, index);
  const stand = bend * smoothstep(43, 25, gap);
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
    tree.tall *= 1 + bank * (0.4 * hollow - 0.21);
    tree.wide *= 1 - bank * (0.13 + 0.18 * hollow);
    tree.deep *= 1 - bank * 0.16;
    tree.light *= 1 - bank * (0.12 + 0.24 * hollow);
    tree.warm -= bank * 0.86;
    return;
  }

  // Thin, upright saplings reach above the lower, spreading shrub
  // layer. Never widen the original road and sign clearance envelopes.
  const shrub = tree.form >= 14;
  const lift = shrub ? 0.46 * hollow - 0.46 : 0.7 * hollow - 0.25;
  tree.tall *= 1 + stand * lift;
  tree.wide *= 1 - stand * (shrub ? 0.09 : 0.19 + hollow * 0.18);
  tree.deep *= 1 - stand * (shrub ? 0.04 : 0.26 - hollow * 0.13);
  tree.light *= 1 - stand * (0.23 + 0.22 * (1 - hollow));
  tree.warm -= stand * (0.68 + hollow * 0.55);
}
