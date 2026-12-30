import { Color } from 'three';
import type { Track } from '../shared/circuit/track';
import { smoothstep } from '../shared/math';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';
import { transform } from './haruna-bank';
import type { Tree } from './haruna-coppice';
import { exposure, habitat, patch } from './haruna-ecotopes';
import { scarpEnd, scarpStart } from './haruna-scarp';

// Inferred cohorts on the descending flank [station, metres right of
// centre, coppice form, maturity]. Leave a window over the convex spur.
// The taller, narrower leaders are farther down the sheltered fold.
const pockets = [
  [1359.3, 16.6, 2, 0.83],
  [1362.7, 22.4, 6, 0.86],
  [1364.8, 14.5, 12, 0.98],
  [1376.3, 26.6, 8, 0.86],
  [1378.6, 21.1, 0, 0.86],
  [1380.1, 15.2, 3, 0.93],
  [1381.4, 17.7, 11, 0.87],
  [1383.5, 23.3, 7, 0.95],
  [1386.1, 20.4, 9, 1.04],
  [1388.2, 17.8, 4, 0.88],
  [1391.5, 21.7, 6, 0.96],
] as const;

export function outlookTrees(
  track: Track,
  field: Pick<ReturnType<typeof relief>, 'ground' | 'closest'>,
) {
  const trees: Tree[] = [];
  for (const [station, side, form, age] of pockets) {
    const i = Math.floor(station);
    const [x, base, z] = transform(track, i, 1)(side - 4, 0, (station - i) * 3);
    const y = field.ground(x, z);
    if (!Number.isFinite(y) || y >= base) continue;
    const site = habitat(x, z);
    const gap = field.closest(x, z).d;
    const crown = form < 6 ? 8.64 : form < 10 ? 6.41 : 4.35;
    // Allow for the arm of the utility pole as well as the swept rail.
    const wide = Math.min((gap - 4) / crown, age * (0.89 - 0.22 * site.cliff));
    if (wide <= 0) continue;
    const shade = smoothstep(4, 19, base - y);
    trees.push({
      x,
      y,
      z,
      form,
      wide,
      deep: wide * (0.87 + 0.11 * site.opening),
      tall: age * (0.78 + 0.22 * site.height),
      yaw: station * 2.4,
      warm: site.warmth - 0.59 - 0.63 * shade,
      light: (0.62 + 0.29 * site.light) * (1 - 0.31 * shade),
    });
  }
  return trees;
}

// Preserve the root anchors and the first 27 m of canopy. The back rows
// follow the same drainage field as summitWood, with room between crowns
// on steep, exposed shoulders and fuller leaders in sheltered folds.
export function shadeFlank(track: Track, stands: ReturnType<typeof grove>) {
  const start = track.points[scarpStart]!,
    end = track.points[scarpEnd]!;
  const length = Math.hypot(end.x - start.x, end.z - start.z);
  const dx = (end.x - start.x) / length,
    dz = (end.z - start.z) / length;
  for (const kind of ['birch', 'spruce', 'beech'] as const) {
    const row = stands[kind];
    for (const [i, tree] of row.entries()) {
      const [x, , z] = tree.center;
      const s = (x - start.x) * dx + (z - start.z) * dz;
      const r = (z - start.z) * dx - (x - start.x) * dz;
      const reach =
        smoothstep(5, 24, Math.min(s, length - s)) * smoothstep(21, 30, r) * smoothstep(74, 53, r);
      if (!reach) continue;
      const { wet, light, opening } = habitat(x, z);
      const cool = smoothstep(0.12, 0.53, wet + 0.19 * patch(x, z, 17));
      const tint = new Color(0x58684b)
        .lerp(new Color(0x354e4b), cool)
        .multiplyScalar(0.71 + 0.23 * light);
      const color = new Color(tree.color).lerp(tint, 0.89 * reach).getHex();
      const site = exposure(x, z);
      const blend = reach * smoothstep(27, 36, r);
      if (!site || !blend) {
        row[i] = { ...tree, color };
        continue;
      }
      const hollow = smoothstep(-0.14, -0.72, site.relief);
      const shelter = hollow * smoothstep(0.08, 0.39, site.runoff);
      const exposed = smoothstep(21, 39, site.slope) * (1 - shelter);
      const gap = smoothstep(0.16, 0.86, exposed + 0.26 * opening + 0.24 * site.relief);
      const [width, height, depth] = tree.size;
      const spread = 1 - 0.42 * blend * gap;
      // Limit growth to the stand's existing mature height. The buried
      // silhouettes in the last row retain their original vertical scale.
      const limit = kind === 'spruce' ? 18.7 : 18.1;
      const leader = Math.min(Math.max(0, limit - height), height * 0.09 * shelter);
      const tall = kind === 'beech' ? height : height + blend * (leader - 0.29 * height * gap);
      row[i] = { ...tree, color, size: [width * spread, tall, depth * spread] };
    }
  }
}
