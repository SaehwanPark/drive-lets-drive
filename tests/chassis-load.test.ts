import { expect, it } from 'vitest';
import {
  chassisInertia,
  equilibriumY,
  prepareChassis,
  tireLoadN,
} from '../src/physics/chassis-load';
import { computeTireForces } from '../src/physics/tire-model';
import {
  cloneChassisDonor,
  parseVehiclePreset,
  VEHICLE_PRESETS,
  type MassDistribution,
} from '../src/shared/presets';
import { mountainPreset } from '../src/shared/mountain-cars';

const massDistribution: MassDistribution = {
  frontFraction: 0.6,
  cgHeightM: 0.5,
  inertiaKgM2: [1600, 1900, 500],
};
it('locates a synthetic center of mass on the existing asymmetric wheelbase and preserves the donor', () => {
  const stock = VEHICLE_PRESETS.ff_compact;
  const source = { ...stock, massDistribution };
  const p = prepareChassis(source);
  const wheelbase = p.frontAxleZM + p.rearAxleZM;
  expect((p.rearAxleZM - p.comOffsetZM) / wheelbase).toBeCloseTo(0.6, 12);
  expect(p.comOffsetYM + equilibriumY(p)).toBeCloseTo(0.5, 12);
  expect(chassisInertia(p)).toEqual({ x: 1600, y: 1900, z: 500 });
  expect(cloneChassisDonor(source)).toEqual(stock);
  expect(source.comOffsetZM).toBe(stock.comOffsetZM);
  expect(parseVehiclePreset(source)).toBeNull();
  for (const bad of [{ frontFraction: 0 }, { cgHeightM: NaN }, { inertiaKgM2: [1, 5, 1] as const }])
    expect(() =>
      prepareChassis({ ...stock, massDistribution: { ...massDistribution, ...bad } }),
    ).toThrow();
});

it('mirrors load transfer on the installed tracks and gives an unloaded tire no combined force', () => {
  const stock = mountainPreset('nsx');
  const p = prepareChassis({ ...stock, massDistribution });
  const wb = p.frontAxleZM + p.rearAxleZM;
  const load = (i: number, ax: number, ay: number) => tireLoadN(p, i, 3000, wb, ax, ay);
  expect(load(0, -4, 0) + load(1, -4, 0) - 6000).toBeCloseTo((p.massKg * 4 * 0.5) / wb, 9);
  expect(load(0, 0, 3)).toBe(load(1, 0, -3));
  expect(load(0, 0, 3) - load(1, 0, 3)).toBeCloseTo(
    (p.massKg * 3 * 0.5) / stock.mountain!.frontTyre!.frontTrack,
    9,
  );
  expect(load(2, 0, 3) - load(3, 0, 3)).toBeCloseTo(
    (p.massKg * 3 * 0.5) / stock.mountain!.frontTyre!.rearTrack,
    9,
  );
  expect(load(0, 100, 0)).toBe(1050);
  expect(load(0, -100, 0)).toBe(5250);
  const out = { lateralForceN: 0, longitudinalForceN: 0, gripUtilization: 0, effectiveMu: 0 };
  for (const n of [load(1, 0, -3), tireLoadN(p, 1, 0, wb, -4, -3)]) {
    computeTireForces(p.tire, 0.7, n, 0.2, 0.17, true, out);
    expect(Math.hypot(out.longitudinalForceN, out.lateralForceN)).toBeCloseTo(
      n * out.effectiveMu,
      8,
    );
  }
  expect(out.lateralForceN).toBe(0);
  expect(out.longitudinalForceN).toBe(0);
});
