import type { BufferGeometry } from 'three';
import { sidewalk } from '../shared/street-border';
import type { WorldLayout } from '../shared/world-layout';
import { StreetParts } from './street-kit';
import type { SiteTree } from './city-exposure';

export const plantNames = [
  'BrickRim',
  'IronWell',
  'CurbInlet',
  'Sedge',
  'Liriope',
  'WaterStone',
  'Coneflower',
  'MownEdge',
] as const;
export type PlantName = (typeof plantNames)[number];
export type Garden = StreetParts<PlantName>;
export type PlantKit = Record<PlantName, BufferGeometry>;
type Street = NonNullable<WorldLayout['street']>;

// The curb span ends at the first missing slab. An 18 mm saw cut between
// adjacent panels can pass underneath the surround. A turn opening cannot.
export function footwayBeds(details: Street) {
  const parts = new StreetParts<PlantName>();
  const covered = new Set<SiteTree>();
  const walks = details.borders.props.filter(
    (p) => p.size[1] === sidewalk.height && p.size[0] === sidewalk.width,
  );
  const lips = details.borders.props.filter((p) => p.size[0] === 0.34 && p.size[2] > 1.2);
  for (const tree of details.trees) {
    const [x, , z] = tree.center;
    const park = tree.district === 'parkway';
    const setback = park ? 3.94 : 2.45;
    for (const curb of details.borders.curbs) {
      const c = Math.cos(curb.yawRad),
        s = Math.sin(curb.yawRad);
      const dx = x - curb.centerX,
        dz = z - curb.centerZ;
      const along = dx * s + dz * c;
      if (Math.abs(along) + 0.81 > curb.halfLengthZ) continue;
      const across = dx * c - dz * s;
      if (Math.abs(Math.abs(across) + curb.halfWidthX + 0.004 - setback) > 0.001) continue;
      // The same crossing may have an unrelated raised rail.
      const footway = walks.some((p) => {
        if (p.yaw !== curb.yawRad) return false;
        const u = x - p.center[0],
          v = z - p.center[2];
        return (
          Math.abs(u * s + v * c) < p.size[2] / 2 + 0.011 &&
          Math.abs(Math.abs(u * c - v * s) - (setback - sidewalk.offset)) < 0.001
        );
      });
      if (!footway) continue;
      if (!park) {
        const brick = tree.district === 'center_city';
        parts.add(brick ? 'BrickRim' : 'IronWell', [x, sidewalk.height + 0.002, z], curb.yawRad);
        covered.add(tree);
      }
      // Use the closest continuous piece on the curb, with a gap from any
      // existing lamp or signal. A row may have several trees for one inlet.
      for (const lip of lips) {
        if (lip.yaw !== curb.yawRad) continue;
        const u = lip.center[0] - curb.centerX,
          v = lip.center[2] - curb.centerZ;
        if (Math.abs(u * c - v * s) > 0.001) continue;
        const d = u * s + v * c;
        if (Math.abs(along - d) > lip.size[2] / 2 + 0.012 || Math.abs(d) + 0.46 > curb.halfLengthZ)
          continue;
        const a = curb.centerX + s * d,
          b = curb.centerZ + c * d;
        if (
          parts.jobs
            .get('CurbInlet')
            ?.some((p) => Math.hypot(p.center[0] - a, p.center[2] - b) < 46)
        )
          break;
        if (
          details.obstacles.some(
            (p) => p.fixture !== 'tree' && Math.hypot(p.centerX - a, p.centerZ - b) < 1.57,
          )
        )
          break;
        parts.add('CurbInlet', [a, curb.heightM + 0.001, b], curb.yawRad);
        break;
      }
      break;
    }
  }
  return { parts, covered };
}
