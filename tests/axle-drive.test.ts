import { it, expect } from 'vitest';
import {
  axlePedalLimit,
  gearedTorqueNm,
  splitTorque,
  transferNm,
  wheelBrakeDemand,
} from '../src/physics/axle-drive';
import {
  createDrivetrainState,
  evaluateTorqueCurve,
  stepDrivetrain,
  type DrivetrainOutput,
} from '../src/physics/drivetrain';
import {
  cloneVehiclePreset,
  DRIVING_MODES,
  parseVehiclePreset,
  VEHICLE_PRESETS,
} from '../src/shared/presets';
import { FIXED_DT } from '../src/shared/types';
import { applyUpgradeLoadout, DEFAULT_UPGRADE_LOADOUT } from '../src/shared/upgrades';

const output = (): DrivetrainOutput => ({
  frontLeftTorqueNm: 0,
  frontRightTorqueNm: 0,
  rearLeftTorqueNm: 0,
  rearRightTorqueNm: 0,
  engineBrakeRearExtraN: 0,
  tcsActive: false,
  shiftedFrom: 1,
  shiftedTo: 1,
});

it('distinguishes reverse drive from backdrive in a locked reduction', () => {
  // 100 rad/s at the engine, 10 rad/s at the wheel shaft, 80% efficiency.
  for (const direction of [1, -1]) {
    const drive = gearedTorqueNm(100, 2 * direction, 5, 0.8);
    const coast = gearedTorqueNm(-80, 2 * direction, 5, 0.8);
    expect(100 * 100 - drive * 10 * direction).toBe(2000);
    expect(-80 * 100 - coast * 10 * direction).toBe(2000);
  }
  expect(() => gearedTorqueNm(100, 2, 5, 0)).toThrow();
});

it('moves torque down the speed gradient, caps it and mirrors either axle', () => {
  const out = output();
  const pair = { firstRadS: 110, secondRadS: 90, gainNmPerRadS: 2, limitNm: 20 };
  const mirror = { ...pair, firstRadS: 90, secondRadS: 110 };
  expect(transferNm({ ...pair, secondRadS: 110 })).toBe(0);
  expect(transferNm(mirror)).toBe(-20);
  expect(() => transferNm({ ...pair, limitNm: -1 })).toThrow();
  splitTorque(out, 400, 0.5, { rear: pair });
  expect(out.rearLeftTorqueNm * 110 + out.rearRightTorqueNm * 90).toBe(20000 - 400);
  splitTorque(out, 400, 0.5, { center: pair, front: mirror, rear: pair });
  expect(out).toMatchObject({
    frontLeftTorqueNm: 110,
    frontRightTorqueNm: 70,
    rearLeftTorqueNm: 90,
    rearRightTorqueNm: 130,
  });
  splitTorque(out, 400, 0.5);
  expect(out).toMatchObject({
    frontLeftTorqueNm: 100,
    frontRightTorqueNm: 100,
    rearLeftTorqueNm: 100,
    rearRightTorqueNm: 100,
  });
  expect(axlePedalLimit(1, 0.3, 500, 70, 130, true)).toBeCloseTo(0.705);
  expect(axlePedalLimit(1, 0.3, 500, 130, 70, true)).toBeCloseTo(0.705);
  expect(axlePedalLimit(1, 0.3, 500, 70, 130, false)).toBeGreaterThan(1);
});

it('allocates a single overrun budget independently of service and hand brakes', () => {
  const p = VEHICLE_PRESETS.ff_exec,
    d = { ...p.drivetrain };
  delete d.coastBraking;
  const state = createDrivetrainState(d),
    out = output();
  const coast = (driven: boolean, gas = 0) =>
    stepDrivetrain(
      state,
      driven ? p.drivetrain : d,
      DRIVING_MODES.Sport,
      gas,
      0,
      30,
      p.wheelRadiusM,
      0,
      0,
      FIXED_DT,
      out,
    );
  const old = coast(false).engineBrakeRearExtraN;
  expect(old).toBeGreaterThan(0);
  coast(true);
  const scratch = { serviceBrakeN: 0, handbrakeN: 0, engineBrakeN: 0 };
  const front = { ...wheelBrakeDemand(scratch, p, out, 0.5, 1, true) };
  const rear = wheelBrakeDemand(scratch, p, out, 0.5, 1, false);
  expect(2 * (front.serviceBrakeN + rear.serviceBrakeN)).toBeCloseTo(p.brakeForceMaxN * 0.5);
  expect(front.handbrakeN).toBe(0);
  expect(2 * rear.handbrakeN).toBe(p.handbrakeForceN);
  expect(2 * front.engineBrakeN).toBe(old);
  expect(rear.engineBrakeN).toBe(0);
  expect(coast(true, 1).engineBrakeFrontExtraN).toBe(0);
  expect(coast(false).engineBrakeRearExtraN).toBe(old);
});

it.each([
  ['awd_hatch', 0.42],
  ['awd_rally', 0.38],
] as const)('shares %s coast without changing the service brake bias', (id, split) => {
  const p = VEHICLE_PRESETS[id],
    d = p.drivetrain;
  const coast = stepDrivetrain(
    createDrivetrainState(d),
    d,
    DRIVING_MODES.Sport,
    0,
    0.2,
    30,
    p.wheelRadiusM,
    0,
    0,
    FIXED_DT,
    output(),
  );
  const total = d.liftOffOversteerFactor * 1400;
  for (const front of [true, false]) {
    const scratch = { serviceBrakeN: 0, handbrakeN: 0, engineBrakeN: 0 };
    const wheel = wheelBrakeDemand(scratch, p, coast, 0.2, 0, front);
    expect(2 * wheel.engineBrakeN).toBeCloseTo(total * (front ? split : 1 - split), 9);
    expect(2 * wheel.serviceBrakeN).toBeCloseTo(
      0.2 * p.brakeForceMaxN * (front ? p.frontBrakeBias : 1 - p.frontBrakeBias),
      9,
    );
  }
});

it('applies the selected turbo multiplier once without replacing the factory torque table', () => {
  const base = cloneVehiclePreset(VEHICLE_PRESETS.ff_exec);
  expect(parseVehiclePreset(base)).toEqual(base);
  base.drivetrain.torqueCurve = [
    [850, 190],
    [4000, 260],
    [7200, 180],
  ];
  expect(parseVehiclePreset(base)).toBeNull();
  const tuned = applyUpgradeLoadout(base, { ...DEFAULT_UPGRADE_LOADOUT, turbo: 2 }).preset
    .drivetrain;
  expect(evaluateTorqueCurve(4000, tuned) * tuned.peakTorqueNm).toBeCloseTo(369.2);
  expect(evaluateTorqueCurve(5600, tuned) * tuned.peakTorqueNm).toBeCloseTo(220 * 1.42);
  expect(base.drivetrain.torqueCurve[1]![1]).toBe(260);
  expect(VEHICLE_PRESETS.ff_exec.drivetrain.torqueCurve).toBeUndefined();
});
