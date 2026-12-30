// Observe existing impulses about the vehicle up axis in the isolated drill.
// No force, velocity or pose is written by this observer.
import assert from 'node:assert/strict';
import type { mountainSimulation } from '../../../src/mountain-simulation';
import { cornerSupport, rollingYawAcceleration } from '../../../src/physics/rolling-grip';
import { rollingGrip } from '../../../src/shared/tire-feedback';
import { FIXED_DT, type RawInputFrame } from '../../../src/shared/types';

export type Simulation = Awaited<ReturnType<typeof mountainSimulation>>;

export function observeForces(sim: Simulation) {
  const rig = sim['rig'],
    body = rig['chassisBody'],
    at = body.applyImpulseAtPoint,
    yaw = rig['applyYawImpulse'],
    p = sim.getPreset(),
    v = sim.getSnapshot();
  // A driven-axle coast car cannot receive the separate legacy lift-off impulse.
  assert.equal(p.drivetrain.coastBraking, 'driven');
  assert(!v.track);
  let tires = 0,
    direct = 0,
    last = 0;
  body.applyImpulseAtPoint = function (j, point, awake) {
    if (point === rig['scratchVecA']) {
      const c = rig['scratchComWorld'],
        up = rig['scratchUp'];
      const x = point.x - c.x,
        y = point.y - c.y,
        z = point.z - c.z;
      tires += up.x * (y * j.z - z * j.y) + up.y * (z * j.x - x * j.z) + up.z * (x * j.y - y * j.x);
    }
    return at.call(this, j, point, awake);
  };
  rig['applyYawImpulse'] = function (value) {
    direct += value;
    last = value;
    yaw.call(rig, value);
  };
  return (raw: Readonly<RawInputFrame>) => {
    const f = v.forwardSpeedMs,
      l = v.lateralSpeedMs,
      r = v.yawRateRadS;
    const grip = rollingGrip(Math.hypot(f, l));
    const support = cornerSupport(
      f,
      rig['inputAssistState'].smoothedSteerNorm,
      raw.handbrake,
      Math.atan2(l, Math.max(1.5, Math.abs(f))),
    );
    tires = direct = last = 0;
    sim.step(raw);
    const { wheels: w } = v;
    const rear = Math.abs(w[2].slipAngleRad) >= Math.abs(w[3].slipAngleRad) ? w[2] : w[3];
    const inertia = rig['yawInertia'];
    const axle = rig['rollingCorrection'].yaw * inertia;
    const rolling =
      Math.max(grip, support) && v.groundedWheels >= 2
        ? rollingYawAcceleration(
            f,
            l,
            v.steeringAngleRad,
            p.frontAxleZM + p.rearAxleZM,
            r,
            rear.slipAngleRad,
            grip,
            support,
          ) *
          inertia *
          FIXED_DT
        : 0;
    // Rolling recovery is last in prepare(). Verify its actual impulse before
    // accounting the remaining direct yaw as the existing Sport stability path.
    if (rolling) assert(Math.abs(rolling - last) < 1e-8);
    const stability = direct - axle - rolling;
    if (raw.steer && Math.abs(Math.atan2(l, Math.abs(f))) <= 0.04 && Math.abs(r) <= 0.8)
      assert(Math.abs(stability) < 1e-8);
    return { tires, rolling, axle, stability, support, grip };
  };
}
