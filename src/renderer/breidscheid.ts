import { SeededRng, smoothstep } from '../shared/math';
import type { Field } from './ahr-paths';
import type { Plant } from './circuit-grove';
import type { Survey } from './eifel-grid';
import { adenau } from './north-ground';
import type { Venue } from './venue-kit';

// DOP20 village: a wooded spur turns away from the track at the access yard.
// These are authored groups on the game hillside, not surveyed tree locations.
const canopy = [
  // Over the bend, leave the lower, drier nose between the two clumps open.
  [307, -4701],
  [314, -4696],
  [299, -4695],
  [303, -4691],
  [294, -4687],
  [327, -4688],
  [316, -4684],
  [309, -4681],
  [331, -4678],
  [318, -4676],
  // Below the break in slope, above the low coppice.
  [296, -4672],
  [304, -4675],
  [308, -4666],
  [300, -4662],
  [310, -4659],
  [294, -4656],
  [303, -4653],
  // Behind the dormers. Keep the saddle and the inn's yard open.
  [321, -4636],
  [327, -4639],
  [334, -4636],
  [329, -4632],
  [319, -4625],
  [325, -4624],
] as const;

const coppice = [
  [295, -4693],
  [292, -4688],
  [294, -4683],
  [300, -4678],
  [298, -4675],
  [293, -4671],
  [291, -4663],
  [295, -4665],
  [297, -4662],
  [292, -4659],
  [298, -4653],
  [302, -4649],
  [304, -4650],
  [311, -4652],
  [318, -4638],
  [321, -4632],
  [317, -4628],
  [335, -4641],
] as const;

// The village-wide height filter rejects short forest as potential roofs.
// Restore only this edge after clearing, before the detailed trees are batched.
export function breidscheid(
  field: Field,
  survey: Survey,
  crowns: NonNullable<Venue['crowns']>,
  fronds: Plant[],
) {
  const rng = new SeededRng(541);
  const clear = (x: number, z: number, radius: number) =>
    field.closest(x, z).d > 8 + radius &&
    adenau.every(
      ([kind, u, , v]) => Math.hypot(x - u, z - v) > (kind === 'Inn' ? 13.5 : 9) + radius,
    );

  function grow(x: number, z: number, kind: 'birch' | 'hazel') {
    const target = crowns[kind];
    const low = kind === 'hazel';
    const q = survey.sample(x, z);
    if (!target || !q || q.cover < 0.55 || q.height < 6) return;
    const y = field.ground(x, z);
    const dx = (field.ground(x + 1, z) - field.ground(x - 1, z)) / 2;
    const dz = (field.ground(x, z + 1) - field.ground(x, z - 1)) / 2;
    const slope = Math.hypot(dx, dz);
    if (!Number.isFinite(y + slope) || slope > 1.15) return;
    const damp = smoothstep(0.04, 0.24, q.wet);
    const h = low ? rng.range(1.7, 2.85) + damp : q.height * rng.range(0.77, 1.02);
    // Match the root flare and crown scale of the existing Eifel meshes.
    const scale = h / (low ? 3.7 : 18.65);
    const width = (low ? 6.96 : 14.48) * scale;
    if (!clear(x, z, width / 2)) return;
    const depth = low ? 0.09 : Math.max(0.18, 2.08 * slope - 0.64) * scale;
    target.push({
      center: [x, y - depth, z],
      size: [width, h, width],
      yaw: rng.range(0, 2 * Math.PI),
      color: damp > 0.5 ? 0xc7dfce : 0xe9dba9,
    });
    // Ground cover follows the moist toes, not the dry crest or forecourt.
    if (!low || damp < 0.32) return;
    for (const side of [-1, 1]) {
      const u = x - dx * 1.7 + side * dz;
      const v = z - dz * 1.7 - side * dx;
      if (!clear(u, v, 1)) continue;
      const foot = field.ground(u, v);
      const grade = [
        field.ground(u + 0.5, v) - field.ground(u - 0.5, v),
        field.ground(u, v + 0.5) - field.ground(u, v - 0.5),
      ] as const;
      if (!Number.isFinite(foot + grade[0] + grade[1])) continue;
      fronds.push({
        center: [u, foot - 0.13, v],
        size: [rng.range(1.4, 2.2), 0.37 + 0.53 * damp, 1.76],
        yaw: rng.range(0, 2 * Math.PI),
        grade,
        color: 0x738545,
      });
    }
  }
  for (const [x, z] of canopy) grow(x, z, 'birch');
  for (const [x, z] of coppice) grow(x, z, 'hazel');
}
