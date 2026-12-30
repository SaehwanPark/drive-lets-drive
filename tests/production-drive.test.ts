import { expect, it } from 'vitest';
import { guideProfile } from '../src/data/guide-profile';
import { chassisInertia, prepareChassis } from '../src/physics/chassis-load';
import {
  createDrivetrainState,
  evaluateTorqueCurve,
  overrunTorqueNm,
  stageOverrunGear,
  stepDrivetrain,
  type DrivetrainOutput,
} from '../src/physics/drivetrain';
import { STOCK_ASSISTS } from '../src/shared/driver-settings';
import { mountainPreset } from '../src/shared/mountain-cars';
import {
  DRIVING_MODES,
  DRIVING_MODE_ORDER,
  VEHICLE_PRESETS,
  cloneVehiclePreset,
  equilibriumY,
  parseVehiclePreset,
  type VehiclePreset,
} from '../src/shared/presets';
import { FIXED_DT } from '../src/shared/types';
import { applyUpgradeLoadout, type UpgradeTier } from '../src/shared/upgrades';

const civic = VEHICLE_PRESETS.ff_compact;
const d = civic.drivetrain;

function step(p: VehiclePreset, speed: number, throttle = 0, shift: 0 | -1 | 1 = 0, brake = 0) {
  const drive = p.drivetrain;
  const state = createDrivetrainState(drive);
  stageOverrunGear(state, drive, speed, p.wheelRadiusM);
  const out: DrivetrainOutput = {
    frontLeftTorqueNm: 0,
    frontRightTorqueNm: 0,
    rearLeftTorqueNm: 0,
    rearRightTorqueNm: 0,
    engineBrakeRearExtraN: 0,
    tcsActive: false,
    shiftedFrom: 0,
    shiftedTo: 0,
  };
  stepDrivetrain(
    state,
    drive,
    DRIVING_MODES.Sport,
    throttle,
    brake,
    speed,
    p.wheelRadiusM,
    0,
    shift,
    FIXED_DT,
    out,
  );
  return { ...out, ...state };
}

it('couples SiR 5MT road speed and force to the same mounted wheel radius', () => {
  expect(civic.massKg).toBe(1040);
  expect(d.gearRatios).toEqual([3.23, 2.105, 1.458, 1.107, 0.848]);
  expect(d.peakTorqueNm * evaluateTorqueCurve(7300, d)).toBeCloseTo(16 * 9.80665);
  const omega = (7800 * Math.PI) / 30;
  expect((d.peakTorqueNm * evaluateTorqueCurve(7800, d) * omega) / 735.49875).toBeCloseTo(170);
  const speed = (omega * 0.32) / (3.23 * 4.4);
  const coast = step(civic, speed);
  expect(coast.engineRpm).toBeCloseTo(7800);
  expect(coast.engineBrakeRearExtraN).toBe(0);
  expect(coast.frontLeftTorqueNm).toBe(0);
  const work = (150000 + (50000 * 7800) / 8200) * 0.001595;
  expect(coast.engineBrakeFrontExtraN! * speed * 0.9).toBeCloseTo((work * 7800) / 120);
  const up = step(civic, speed, 0, 1);
  expect(up.gear).toBe(2);
  expect(up.engineBrakeFrontExtraN).toBeLessThan(coast.engineBrakeFrontExtraN!);
  expect(step(civic, speed * 1.2, 0, -1).gear).toBe(2);
  expect(step(civic, 0, 0, 0, 1).gear).toBe(-1);
  expect(step(civic, 1).engineBrakeFrontExtraN).toBe(0);
  expect(overrunTorqueNm(d, 7800, 0.08)).toBe(0);
  for (const gas of [0.01, 0.035, 0.05, 0.07, 0.08, 1]) {
    const x = step(civic, speed, gas);
    expect(x.engineBrakeFrontExtraN! * x.frontLeftTorqueNm).toBe(0);
    expect(x.engineBrakeRearExtraN).toBe(0);
  }
});

it('preserves both road debug formats and rejects partial or inconsistent five-speed setups', () => {
  for (const base of [civic, VEHICLE_PRESETS.ff_exec])
    expect(parseVehiclePreset(JSON.parse(JSON.stringify(base)))).toEqual(base);
  for (const invalid of [
    {
      torqueCurve: [
        [850, 100],
        [850, d.peakTorqueNm],
        [8500, 0],
      ],
    },
    {
      torqueCurve: [
        [850, 100],
        [8500, 0],
      ],
    },
    { gearRatios: [1, 2, 3, 4, 5] },
    { overrunCc: NaN },
    { tractionFeedback: undefined },
  ])
    expect(parseVehiclePreset({ ...civic, drivetrain: { ...d, ...invalid } })).toBeNull();
  const p = cloneVehiclePreset(civic);
  p.massDistribution = { ...civic.massDistribution!, inertiaKgM2: [900, 1000, 400] };
  expect(() => prepareChassis(p)).toThrow();
});

it('moves a fraction of existing mass and conserves the specified static CG', () => {
  const p = prepareChassis(civic);
  const md = p.massDistribution!;
  expect(equilibriumY(p) + p.comOffsetYM).toBeCloseTo(0.56);
  expect(p.comOffsetZM).toBeCloseTo(-0.22);
  const central = chassisInertia({
    ...p,
    massDistribution: { ...md, powertrain: { ...md.powertrain!, centerZM: p.comOffsetZM } },
  });
  const mounted = chassisInertia(p);
  const extra = (p.massKg * (1.32 - 0.22) ** 2) / 5;
  expect(mounted.x - central.x).toBeCloseTo(extra);
  expect(mounted.y - central.y).toBeCloseTo(extra);
  expect(mounted.z).toBe(central.z);
});

it('accepts the same P7 guide after a JSON import and rejects a changed torque curve', () => {
  const exported = JSON.parse(JSON.stringify(civic));
  const imported = parseVehiclePreset(Object.fromEntries(Object.entries(exported).reverse()))!;
  expect(imported).toEqual(civic);
  const profile = (p: VehiclePreset) => guideProfile(prepareChassis(p), 'Sport', STOCK_ASSISTS);
  expect(profile(imported)).toEqual(profile(civic));
  exported.drivetrain.torqueCurve[1][1] += 1;
  const edited = parseVehiclePreset(exported);
  expect(edited).not.toBeNull();
  expect(() => profile(edited!)).toThrow(/out of date/);
});

it('binds the measured guides to all 81 staged SiR upgrades in each control mode', () => {
  const tiers: UpgradeTier[] = [0, 1, 2];
  for (const suspension of tiers)
    for (const tires of tiers)
      for (const brakes of tiers)
        for (const turbo of tiers) {
          const { preset } = applyUpgradeLoadout(civic, { suspension, tires, brakes, turbo });
          const p = prepareChassis(preset);
          expect(equilibriumY(p) + p.comOffsetYM).toBeCloseTo(0.56);
          expect(parseVehiclePreset(p)).toEqual(p);
          for (const mode of DRIVING_MODE_ORDER) {
            const profile = guideProfile(p, mode, STOCK_ASSISTS);
            expect(profile.launch).toBeGreaterThan(0);
            expect(profile.lateral.every((n) => n > 0)).toBe(true);
            expect(profile.braking.every((n) => n > 0)).toBe(true);
          }
        }
  const tampered = cloneVehiclePreset(civic);
  tampered.wheelRadiusM = 0.29775;
  expect(() => guideProfile(tampered, 'Sport', STOCK_ASSISTS)).toThrow(/out of date/);
});

it.each([
  ['ae86', 1587, 0.53],
  ['nsx', 2977, 0.42],
] as const)(
  'routes %s overrun through the rear contact pair and binds its guide',
  (car, cc, front) => {
    const p = prepareChassis(mountainPreset(car));
    expect(p.mountain).toMatchObject({ physics: 7, version: 2 });
    expect(p.massDistribution?.frontFraction).toBe(front);
    expect(p.drivetrain.overrunCc).toBe(cc);
    const coast = step(p, 12);
    expect(coast.engineBrakeFrontExtraN).toBe(0);
    expect(coast.engineBrakeRearExtraN).toBeGreaterThan(0);
    expect(coast.rearLeftTorqueNm).toBe(0);
    const drive = step(p, 12, 1);
    expect(drive.frontLeftTorqueNm).toBe(0);
    expect(drive.rearLeftTorqueNm).toBeGreaterThan(0);
    expect(drive.rearLeftTorqueNm).toBe(drive.rearRightTorqueNm);
    expect(guideProfile(p, 'Sport', STOCK_ASSISTS).braking).toHaveLength(16);
    delete p.drivetrain.overrunCc;
    expect(() => guideProfile(p, 'Sport', STOCK_ASSISTS)).toThrow(/out of date/);
  },
);
