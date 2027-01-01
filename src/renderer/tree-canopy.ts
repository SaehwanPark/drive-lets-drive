import { parkBranches, type ParkShape } from './parkway-crowns';
import { AvenueCrown, lateralSprays } from './avenue-leaves';
import { grove, boulevardTree } from './park-grove';
import { avenueTree } from './avenue-trees';
import { Crown, polar } from './foliage';
import { SeededRng } from '../shared/math';
import type { DistrictTag } from '../shared/road-graph';
import type { Point } from './mesh-batch';

const forms = {
  oval: { spread: 1.29, rise: 2.34, height: 2.39, radius: 0.963 },
  vase: { spread: 1.534, rise: 2.044, height: 2.398, radius: 0.932 },
  spreading: { spread: 1.942, rise: 1.783, height: 1.974, radius: 1.383 },
  column: { spread: 0.838, rise: 3.33, height: 2.91, radius: 0.817 },
};
type Form = keyof typeof forms | 'plane' | 'locust' | 'mature' | 'oak' | 'upright';
const avenues: Record<DistrictTag, readonly Form[]> = {
  center_city: ['plane', 'locust', 'plane', 'vase', 'locust', 'plane', 'locust'],
  parkway: ['spreading', 'vase', 'oval', 'spreading', 'column', 'vase', 'spreading'],
  old_city: ['locust', 'plane', 'vase', 'locust', 'oval', 'plane', 'plane', 'locust'],
  highway: ['spreading', 'oval', 'vase'],
};
export function canopyForm(district: DistrictTag, seed: number, x = 0, z = 0) {
  // Narrower crowns flank the two seats on the open side of Third.
  // The court between them keeps its broad, overlapping shade.
  if (district === 'old_city' && Math.abs(x - 847.05) < 0.01) {
    if (Math.abs(z - 258) < 1) return 'locust';
    if (Math.abs(z - 391) < 1) return 'plane';
  }
  // Reserve the longest branches for the open side of Third Street
  // and the square. The same trunk and ground contact stay in place.
  if (
    district === 'old_city' &&
    z > 0 &&
    z < 420 &&
    (x > 846 || (x > 610 && x < 614 && z > 215 && z < 338))
  )
    return 'mature';
  if (district === 'parkway') {
    const form = boulevardTree(x, z, seed);
    if (form) return form;
  }
  const choices = avenues[district];
  return choices[seed % choices.length]!;
}

// Branches emerge above the traffic envelope. Attach the heel of
// every spray to a real fork and retain that volume at all distances.
export function crown(form: Form | ParkShape, street = false) {
  if (form === 'arching' || form === 'ascending' || form === 'lawn' || form === 'sheltered')
    return parkBranches(form);
  if (form === 'mature' || form === 'plane' || form === 'locust') return avenueTree(form);
  if (form === 'oak' || form === 'upright') return grove(form);
  const { spread, rise, height, radius } = forms[form];
  const rng = new SeededRng(Math.round(169 * rise));
  const leaves = street ? new AvenueCrown() : new Crown();
  for (let i = 0; i < 12; i++) {
    const t = i / 11;
    const a = i * 2.39996 + rng.range(-0.244, 0.244);
    const width =
      form === 'vase'
        ? 0.57 + 0.56 * Math.sin(t * 2.716)
        : form === 'spreading'
          ? 1.19 - t * 0.48
          : 0.632 + Math.sin(t * Math.PI) * 0.512;
    const reach = i === 11 ? 0 : spread * width * rng.range(0.769, 1.13);
    const y = 5.185 + t * rise + rng.range(-0.264, 0.344);
    const end = polar(a, reach, y);
    leaves.fork(4.218 + t * 0.926, end, 0.098 - t * 0.038);
    for (let j = 0; j < 4; j++) {
      const tilt = a + j * 1.57 + rng.range(-0.32, 0.32);
      const length = height * rng.range(0.718, 1.27) * (j === 1 ? 0.85 : 1);
      const d = polar(
        tilt + Math.PI / 2 + rng.range(-0.416, 0.416),
        radius * rng.range(0.872, 1.282),
        0,
      );
      const tip = polar(tilt, spread * rng.range(0.352, 0.963) * (1 - t * 0.472), length);
      const at = (side: number, lift: number): Point => [
        end[0] + side * d[0] + lift * tip[0],
        y + length * lift,
        end[2] + side * d[2] + lift * tip[2],
      ];
      const tint = rng.range(0.83, 1.56) * (0.88 + t * 0.576);
      leaves.quad(
        [at(-1, -0.072), at(1, -0.072), at(-1, 0.938), at(1, 0.938)],
        48 / 560,
        1,
        tint * 0.728,
        tint * 1.79,
      );
    }
  }
  if (street) lateralSprays(leaves, spread * 1.54, Math.round(783 * rise));
  return leaves.build();
}
