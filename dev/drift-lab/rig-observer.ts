import type { HeadlessSimulation } from '../../src/core/simulation';
import type { RawInputFrame } from '../../src/shared/types';
import { FIXED_DT } from '../../src/shared/types';
import { radToDeg } from '../../src/shared/math';

export interface AssistTrace {
  readonly grip: number;
  readonly support: number;
  readonly yawBefore: number;
  readonly sideBefore: number;
  readonly rollingAcceleration: number;
  readonly appliedRollingAcceleration: number;
  readonly frontChanges: number;
  readonly rearGate?: number;
  readonly intentArm?: number;
  readonly rearAlphaRatio?: number;
  readonly rearUtilization?: number;
}

export interface WheelBrakeRequest {
  readonly serviceN: number;
  readonly handN: number;
  readonly overrunN: number;
}

// Instance-scoped instrumentation only: call every actual WASM impulse
// with the original identical arguments. Compare the direct yaw sum
// against the rolling paths; residual is the ordinary direct stability
// path for driven-coast AE86, not a tire yaw estimate.
export function observeRig(sim: HeadlessSimulation, assists: () => AssistTrace) {
  const rig = sim['rig'];
  const body = rig['chassisBody'];
  const at = body.applyImpulseAtPoint;
  const yaw = rig['applyYawImpulse'];
  let tires = 0;
  let direct = 0;
  let lastDirect = 0;
  let brakes: WheelBrakeRequest[] = [];
  body.applyImpulseAtPoint = function (j, point, awake) {
    if (point === rig['scratchVecA']) {
      const c = rig['scratchComWorld'],
        up = rig['scratchUp'];
      const x = point.x - c.x,
        y = point.y - c.y,
        z = point.z - c.z;
      tires += up.x * (y * j.z - z * j.y) + up.y * (z * j.x - x * j.z) + up.z * (x * j.y - y * j.x);
      const b = rig['scratchBrakes'];
      brakes.push({ serviceN: b.serviceBrakeN, handN: b.handbrakeN, overrunN: b.engineBrakeN });
    }
    return at.call(this, j, point, awake);
  };
  rig['applyYawImpulse'] = function (value) {
    direct += value;
    lastDirect = value;
    yaw.call(rig, value);
  };
  return {
    step(raw: Readonly<RawInputFrame>) {
      tires = direct = lastDirect = 0;
      brakes = [];
      sim.step(raw);
      const result = assists(),
        correction = rig['rollingCorrection'],
        inertia = rig['yawInertia'];
      const rolling = result.appliedRollingAcceleration * inertia * FIXED_DT;
      if (rolling && Math.abs(lastDirect - rolling) > 1e-7)
        throw Error('Rolling yaw impulse does not equal the observed last applied value');
      const w = sim.getSnapshot().wheels;
      const grounded = w.filter((x) => x.grounded);
      if (grounded.length !== brakes.length) throw Error('Impulse/wheel observation mismatch');
      let b = 0;
      return {
        ...result,
        axleYawDeltaRadS: correction.yaw,
        axleSideDeltaMs: correction.side,
        axleYawNsM: correction.yaw * inertia,
        axleSideNs: correction.side * sim.getPreset().massKg,
        recoveryYawNsM: rolling,
        otherDirectYawNsM: direct - correction.yaw * inertia - rolling,
        tireYawNsM: tires,
        steerCommandDeg: radToDeg(rig['scratchProcessedInput'].steerAngleRad),
        processedThrottle: rig['scratchProcessedInput'].throttle,
        processedBrake: rig['scratchProcessedInput'].brake,
        brakes: w.map((x) => (x.grounded ? brakes[b++]! : null)),
      };
    },
    restore() {
      body.applyImpulseAtPoint = at;
      rig['applyYawImpulse'] = yaw;
    },
  };
}
