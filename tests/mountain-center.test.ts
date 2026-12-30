import { expect, it } from 'vitest';
import { frontClutchTarget, recordCenterGrip } from '../src/physics/axle-drive';
import {
  createDrivetrainState,
  stepDrivetrain,
  type DrivetrainOutput,
} from '../src/physics/drivetrain';
import { DRIVING_MODES } from '../src/shared/presets';
import { mountainPreset } from '../src/shared/mountain-cars';
import { FIXED_DT } from '../src/shared/types';

it('uses the weaker contact, reserves lateral grip and never feeds front slip back as demand', () => {
  for (const swap of [0, 1]) {
    const grip = { frontNm: 0, rearNm: 0, dry: false };
    for (let i = 0; i < 4; i++) {
      const inside = i % 2 === swap;
      recordCenterGrip(grip, i, 0.3, inside ? 5000 : 6000, inside && i > 1 ? -4000 : 0, true);
    }
    expect(grip).toEqual({ frontNm: 3000, rearNm: 1800, dry: true });
    expect(frontClutchTarget(0, grip, 0)).toBe(0);
    expect(frontClutchTarget(1800, grip, 0)).toBe(0);
    expect(frontClutchTarget(2400, grip, 0)).toBeCloseTo(0.25);
    expect(frontClutchTarget(4000, grip, 0)).toBe(0.3);
    expect(frontClutchTarget(4000, grip, 1)).toBe(0.5);
    recordCenterGrip(grip, 3, 0.3, 3000, 0, false);
    expect(frontClutchTarget(4000, grip, 0)).toBe(0.5);
    expect(frontClutchTarget(8000, grip, 0)).toBeCloseTo(0.375);
    recordCenterGrip(grip, 0, 0.3, 0, 0, false);
    recordCenterGrip(grip, 1, 0.3, 4000, 0, true);
    expect(frontClutchTarget(4000, grip, 0)).toBe(0);
  }
});

it('transfers rear torque progressively, then disengages after lift without increasing the supply', () => {
  const preset = mountainPreset('r32'),
    d = preset.drivetrain,
    state = createDrivetrainState(d);
  const out: DrivetrainOutput = {
    frontLeftTorqueNm: 0,
    frontRightTorqueNm: 0,
    rearLeftTorqueNm: 0,
    rearRightTorqueNm: 0,
    shiftedTo: 1,
    shiftedFrom: 1,
    engineBrakeRearExtraN: 0,
    tcsActive: false,
  };
  const base = { ...d, activeCenter: false },
    rear = createDrivetrainState(base);
  const compare = { ...out };
  expect(state.centerGrip).toEqual({ frontNm: 0, rearNm: 0, dry: false });
  state.centerGrip!.frontNm = 4000;
  let prev = 0;
  for (let i = 0; i < 180; i++) {
    const gas = i < 80 ? 1 : 0;
    stepDrivetrain(
      state,
      d,
      DRIVING_MODES.Sport,
      gas,
      0,
      10,
      preset.wheelRadiusM,
      0.1,
      0,
      FIXED_DT,
      out,
    );
    stepDrivetrain(
      rear,
      base,
      DRIVING_MODES.Sport,
      gas,
      0,
      10,
      preset.wheelRadiusM,
      0.1,
      0,
      FIXED_DT,
      compare,
    );
    expect(state.frontShare - prev).toBeLessThanOrEqual(0.018 + 1e-12);
    expect(prev - state.frontShare).toBeLessThanOrEqual(0.009 + 1e-12);
    expect(out.frontLeftTorqueNm + out.rearLeftTorqueNm).toBeCloseTo(compare.rearLeftTorqueNm, 7);
    expect(state.frontShare).toBeLessThanOrEqual(0.5);
    expect(state.frontShare).toBeGreaterThanOrEqual(0);
    if (i === 27 || i === 79) expect(state.frontShare).toBe(0.5);
    if (i === 80) {
      expect(out.engineBrakeFrontExtraN).toBeGreaterThan(0);
      expect(out.engineBrakeFrontExtraN! + out.engineBrakeRearExtraN).toBeCloseTo(
        compare.engineBrakeRearExtraN,
      );
    }
    if (i === 135) expect(state.frontShare).toBe(0);
    prev = state.frontShare;
  }
  expect(prev).toBe(0);
  state.frontShare = 0.4;
  stepDrivetrain(state, d, DRIVING_MODES.Sport, 0, 1, 0, preset.wheelRadiusM, 0, 0, FIXED_DT, out);
  expect(state.gear).toBe(-1);
  expect(state.frontShare).toBe(0);
  expect(Math.abs(out.frontLeftTorqueNm)).toBe(0);
  expect(createDrivetrainState(d)).toMatchObject({
    frontShare: 0,
    centerGrip: { frontNm: 0, rearNm: 0, dry: false },
  });
});
