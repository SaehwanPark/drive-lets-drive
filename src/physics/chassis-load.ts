import { clamp } from '../shared/math';
import {
  cloneVehiclePreset,
  equilibriumY,
  wheelHalfTrack,
  type VehiclePreset,
} from '../shared/presets';

export { equilibriumY };

// Resolve after upgrades, before installing the clone. Never move a wheel,
// collider or render guide to obtain a desired static weight distribution.
export function prepareChassis(source: VehiclePreset) {
  const p = cloneVehiclePreset(source);
  if (!p.massDistribution) return p;
  const { frontFraction, cgHeightM, inertiaKgM2, powertrain } = p.massDistribution;
  if (!(frontFraction > 0 && frontFraction < 1 && Number.isFinite(cgHeightM) && cgHeightM > 0))
    throw RangeError('Invalid mass distribution');
  if (
    powertrain &&
    (inertiaKgM2 ||
      !(
        powertrain.fraction > 0 &&
        powertrain.fraction < 1 &&
        Math.abs(powertrain.centerZM) < p.halfLengthM
      ))
  )
    throw RangeError('Invalid powertrain placement');
  if (inertiaKgM2 !== undefined) {
    const [x, y, z] = inertiaKgM2;
    if (
      inertiaKgM2.length !== 3 ||
      ![x, y, z].every((n) => Number.isFinite(n) && n > 0) ||
      x > y + z ||
      y > x + z ||
      z > x + y
    )
      throw RangeError('Invalid principal inertia');
  }
  p.comOffsetZM = p.rearAxleZM - frontFraction * (p.frontAxleZM + p.rearAxleZM);
  p.comOffsetYM = cgHeightM - equilibriumY(p);
  return p;
}

// Chassis axes x/y/z are pitch/yaw/roll. Setup-only, never called per tick.
export function chassisInertia(p: Readonly<VehiclePreset>) {
  const specified = p.massDistribution?.inertiaKgM2;
  if (specified) return { x: specified[0], y: specified[1], z: specified[2] };
  const m = p.massKg,
    w = p.halfWidthM * 2,
    h = p.halfHeightM * 2,
    l = p.halfLengthM * 2;
  const box = {
    x: (m / 12) * (h * h + l * l) * 1.12,
    y: (m / 12) * (w * w + l * l) * 0.95,
    z: (m / 12) * (w * w + h * h) * 1.2,
  };
  const distribution = p.massDistribution;
  if (!distribution?.powertrain) return box;
  // Split the same total mass into a shell and an engine/gearbox envelope.
  // Both centroids lie at CG height. Shift the residual shell oppositely to
  // preserve the axle weights. Parallel-axis terms add to m f d² / (1-f)
  // about pitch and yaw, and zero about roll.
  const unit = distribution.powertrain;
  const f = unit.fraction,
    shell = 1 - f;
  const z = p.rearAxleZM - distribution.frontFraction * (p.frontAxleZM + p.rearAxleZM);
  const shift = (m * f * (unit.centerZM - z) ** 2) / shell;
  const width = unit.transverse ? 1 : 0.65;
  const length = unit.transverse ? 0.65 : 1;
  const height = 0.6,
    k = (m * f) / 12;
  return {
    x: shell * box.x + k * (height ** 2 + length ** 2) + shift,
    y: shell * box.y + k * (width ** 2 + length ** 2) + shift,
    z: shell * box.z + k * (width ** 2 + height ** 2),
  };
}

// Analytical transfer affects tire capacity only. The spring and anti-roll
// bar still provide the actual support impulse at the original mount.
export function tireLoadN(
  p: Readonly<VehiclePreset>,
  wheel: number,
  supportN: number,
  wheelbaseM: number,
  longMs2: number,
  latMs2: number,
) {
  const track = p.massDistribution ? wheelHalfTrack(p, wheel) : p.halfTrackM;
  const height =
    p.massDistribution?.cgHeightM ?? p.track?.cgHeightM ?? p.mountain?.cgHeightM ?? 0.56;
  const longitudinal = ((p.massKg * longMs2 * height) / wheelbaseM) * 0.5;
  const lateral = ((p.massKg * latMs2 * height) / Math.max(track * 2, 1.2)) * 0.5;
  return clamp(
    supportN + (wheel < 2 ? -longitudinal : longitudinal) + (wheel % 2 === 0 ? lateral : -lateral),
    supportN * 0.35,
    supportN * 1.75,
  );
}
