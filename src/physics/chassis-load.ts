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
  const { frontFraction, cgHeightM, inertiaKgM2, powertrain, components } = p.massDistribution;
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
  if (components) {
    let mass = 0,
      moment = 0;
    for (const c of components) {
      if (!(
        c.fraction > 0 &&
        c.lengthM > 0 &&
        c.heightM > 0 &&
        c.widthM > 0 &&
        c.heightM <= 2 * p.halfHeightM &&
        c.widthM <= 2 * p.halfWidthM &&
        Math.abs(c.centerZM) + c.lengthM / 2 <= p.halfLengthM
      ))
        throw RangeError('Invalid mass component');
      mass += c.fraction;
      moment += c.centerZM * c.fraction;
    }
    if (
      powertrain ||
      inertiaKgM2 ||
      !(mass > 0 && mass < 1 && Math.abs((p.comOffsetZM - moment) / (1 - mass)) < p.halfLengthM)
    )
      throw RangeError('Invalid residual chassis');
  }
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
  if (distribution?.components) {
    const cg = p.rearAxleZM - distribution.frontFraction * (p.frontAxleZM + p.rearAxleZM);
    let shell = m,
      moment = 0,
      x = 0,
      y = 0,
      z = 0;
    for (const c of distribution.components) {
      const kg = m * c.fraction,
        dz = c.centerZM - cg;
      shell -= kg;
      moment += kg * dz;
      x += kg * ((c.heightM ** 2 + c.lengthM ** 2) / 12 + dz ** 2);
      y += kg * ((c.widthM ** 2 + c.lengthM ** 2) / 12 + dz ** 2);
      z += (kg * (c.widthM ** 2 + c.heightM ** 2)) / 12;
    }
    // Shift the residual shell by -moment / shell to preserve both axle loads.
    const shift = (moment * moment) / shell;
    return {
      x: (shell / m) * box.x + x + shift,
      y: (shell / m) * box.y + y + shift,
      z: (shell / m) * box.z + z,
    };
  }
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
