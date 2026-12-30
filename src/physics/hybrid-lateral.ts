import type { TireConfig } from '../shared/presets';
import type { Vec3, WheelIndex } from '../shared/types';
import { evaluateWideSlipPlateau } from './tire-model';

// The rig measures velocity at the road but applies grip at this world-Y offset.
export const TIRE_IMPULSE_HEIGHT_M = 0.04;

function patch() {
  return {
    axis: { x: 0, y: 0, z: 0 },
    road: { x: 0, y: 0, z: 0 },
    applied: { x: 0, y: 0, z: 0 },
  };
}

function dot(a: Vec3, b: Vec3) {
  return a.x * b.x + a.y * b.y + a.z * b.z;
}

// Project r cross tangent onto the installed principal axes. Both arms
// use forward for the last component, so the two minus signs cancel.
function moment(
  out: Vec3,
  x: number,
  y: number,
  z: number,
  axis: Vec3,
  right: Vec3,
  up: Vec3,
  forward: Vec3,
) {
  const a = y * axis.z - z * axis.y,
    b = z * axis.x - x * axis.z,
    c = x * axis.y - y * axis.x;
  out.x = a * right.x + b * right.y + c * right.z;
  out.y = a * up.x + b * up.y + c * up.z;
  out.z = a * forward.x + b * forward.y + c * forward.z;
}

// Only the split and sprint hybrids price all four contacts before drive.
export class HybridLateralImpulse {
  private readonly patches = [patch(), patch(), patch(), patch()] as const;
  constructor(
    private readonly mass: number,
    private readonly inertia: Vec3,
  ) {}

  observe(
    i: WheelIndex,
    axis: Vec3,
    contact: Vec3,
    center: Vec3,
    right: Vec3,
    up: Vec3,
    forward: Vec3,
  ) {
    const p = this.patches[i],
      x = contact.x - center.x,
      z = contact.z - center.z;
    p.axis = axis;
    moment(p.road, x, contact.y - center.y, z, axis, right, up, forward);
    moment(p.applied, x, TIRE_IMPULSE_HEIGHT_M, z, axis, right, up, forward);
  }

  // Response to one N s at j, sampled along i. Bound both the road
  // response and the symmetric work matrix at the actual force height.
  // Exclude unloaded wheels, whose cached frames can belong to a prior tick.
  row(i: WheelIndex, grounded: Uint8Array, frames: readonly { tireNormalLoadN: number }[]) {
    const p = this.patches[i],
      inertia = this.inertia;
    let sum = 0;
    for (let j = 0; j < 4; j++) {
      if (!grounded[j] || frames[j]!.tireNormalLoadN <= 1e-3) continue;
      const q = this.patches[j]!;
      const linear = dot(p.axis, q.axis) / this.mass;
      const x = q.applied.x / inertia.x,
        y = q.applied.y / inertia.y,
        z = q.applied.z / inertia.z;
      const road = linear + p.road.x * x + p.road.y * y + p.road.z * z;
      const applied = linear + p.applied.x * x + p.applied.y * y + p.applied.z * z;
      sum += Math.max(Math.abs(road), Math.abs(applied));
    }
    return sum;
  }
}

// Limit |J_i / u_i| to the reciprocal absolute row sum. The existing
// standstill scale acts once, after the friction circle. Invert only a
// clipped request on the rising branch, never remap an untouched slide.
export function hybridDemandAngle(
  tire: Readonly<TireConfig>,
  angle: number,
  lateral: number,
  peak: number,
  scale: number,
  response: number,
  dt: number,
) {
  const gain = peak * scale * response * dt;
  if (!gain || Math.abs(lateral) >= gain) return angle;
  const fraction = Math.abs(lateral) / gain;
  const start = tire.slipAnglePlateauStartRad,
    stiffness = tire.lateralStiffness;
  const request = evaluateWideSlipPlateau(
    Math.abs(angle),
    start,
    tire.slipAnglePlateauEndRad,
    tire.slipAngleFloorFactor,
    stiffness,
  );
  if (request <= fraction) return angle;
  return (Math.sign(angle) * Math.asin(fraction) * 2 * start) / (Math.PI * stiffness);
}
