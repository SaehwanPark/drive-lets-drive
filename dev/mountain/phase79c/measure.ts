import type { bench } from '../bench';
import type { Pedals } from '../frozen';
type Rig = Awaited<ReturnType<typeof bench>>;
export const fork = 135;

export function hillInput(name: 'hold' | 'lift' | 'exit', i: number): Pedals {
  if (i < 55) return [0.18, 0.185, 0];
  if (i < 95) return [0, 0.23, 0.18];
  if (i < fork) return [0.21, 0.29, 0];
  return [name === 'hold' ? 0.21 : name === 'lift' ? 0 : 0.8, 0.42, 0];
}

export function sample({ v, sim, p }: Pick<Rig, 'v' | 'sim' | 'p'>) {
  const rig = sim['rig'],
    drive = rig['scratchDriveOut'],
    assist = rig['inputAssistState'];
  const brake = rig['scratchProcessedInput'].brake;
  const a = (v.wheels[0].steerAngleRad + v.wheels[1].steerAngleRad) / 2;
  return {
    speed: v.speedKmh,
    gear: v.gear,
    rpm: v.engineRpm,
    pedals: [v.engineLoad, brake, v.tractionThrottle],
    steer: [
      assist.smoothedSteerNorm,
      v.steeringAngleRad,
      v.wheels[0].steerAngleRad,
      v.wheels[1].steerAngleRad,
    ],
    yaw: v.yawRateRadS,
    curvaturePerSteer: Math.abs(a) > 0.01 && v.speedMs > 1 ? v.yawRateRadS / v.speedMs / a : null,
    slip: v.slipAngleDeg,
    g: [v.weightTransfer.longG, v.weightTransfer.latG],
    coast: [drive.engineBrakeFrontExtraN ?? 0, drive.engineBrakeRearExtraN],
    service: [p.frontBrakeBias, 1 - p.frontBrakeBias].map((x) => x * brake * p.brakeForceMaxN),
    assists: [assist.absFactor, rig['drivetrainState'].tcsFactor, v.countersteerRad],
    wheels: v.wheels.map((w) => [
      w.normalLoadN,
      w.driveTorqueNm,
      w.longitudinalForceN,
      w.lateralForceN,
      w.slipRatio,
      w.slipAngleRad,
      w.gripUtilization,
    ]),
  };
}
