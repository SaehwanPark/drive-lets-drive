import { describe, expect, it } from 'vitest';
import { RadialSuspension } from '../src/physics/radial-suspension';
import { legendPreset } from '../src/shared/circuit/legends';
import { equilibriumY, wheelMount } from '../src/shared/presets';

const p = legendPreset('evo'),
  s = p.suspension,
  kt = s.radialTireRateNm!,
  ks = s.springRateNm,
  load = (p.massKg * 9.81) / 4,
  x0 = load / ks,
  sag = x0 + load / kt,
  dt = 1 / 120;

function bench() {
  const tire = new RadialSuspension(s, kt, x0);
  const ratios = new Float64Array(4),
    strut = new Float64Array(4);
  const step = (l: number, r: number) => {
    tire.travelM.set([l, r, r, l]);
    tire.step(dt, ratios, strut);
    for (const [i, x] of tire.strokeM.entries()) {
      const rate = i < 2 ? s.antiRollFrontNm : s.antiRollRearNm;
      const bar = rate * (x - tire.strokeM[i ^ 1]!);
      expect(strut[i]! + bar).toBeCloseTo(tire.supportN[i]!, 7);
      expect(tire.supportN[i]!).toBeCloseTo(kt * Math.max(0, tire.travelM[i]! - x), 9);
      expect(ratios[i]).toBeCloseTo(x / s.maxTravelM, 10);
    }
  };
  return { tire, step };
}

describe('919 radial tire and damped wheel spring', () => {
  it('adds static deflection in series without changing free reach or target CG', () => {
    const { tire, step } = bench();
    expect(ks).toBe(248000);
    expect(s.restLengthM + p.wheelRadiusM).toBeCloseTo(0.514, 12);
    expect(equilibriumY(p) + wheelMount(p, 0) + sag).toBeCloseTo(0.514, 12);
    expect(equilibriumY(p) + p.comOffsetYM).toBeCloseTo(0.181, 12);
    step(sag, sag);
    for (const force of tire.supportN) expect(force).toBeCloseTo(load, 9);
  });
  it('releases the tire on separation and requires recontact after free rebound', () => {
    const { tire, step } = bench();
    step(0, 0);
    const free = (x0 * s.reboundDampingNsM) / (s.reboundDampingNsM + dt * ks);
    expect(tire.strokeM[0]).toBeCloseTo(free, 10);
    expect([...tire.supportN]).toEqual([0, 0, 0, 0]);
    step(free * 0.5, free * 0.5);
    expect([...tire.supportN]).toEqual([0, 0, 0, 0]);
    step(sag, sag);
    expect(tire.supportN[0]).toBeGreaterThan(0);
    tire.reset(x0);
    step(sag, sag);
    expect(tire.supportN[0]).toBeCloseTo(load, 9);
  });
  it('balances the bar through both tires symmetrically and dissipates energy', () => {
    const a = bench(),
      b = bench();
    const stored = () => {
      const [x, y] = a.tire.strokeM;
      const [f, g] = a.tire.supportN;
      return (
        (ks * (x! ** 2 + y! ** 2) + s.antiRollFrontNm * (x! - y!) ** 2 + (f! ** 2 + g! ** 2) / kt) /
        2
      );
    };
    a.step(sag, sag);
    for (const [left, right] of [
      [0.022, 0.011],
      [0.006, 0],
      [0, 0.025],
      [sag, sag],
    ] as const) {
      const before = stored();
      const dl = left - a.tire.travelM[0]!,
        dr = right - a.tire.travelM[1]!;
      a.step(left, right);
      b.step(right, left);
      const [l, r] = a.tire.supportN;
      expect(l).toBeCloseTo(b.tire.supportN[1]!, 9);
      expect(r).toBeCloseTo(b.tire.supportN[0]!, 9);
      expect(l! * dl + r! * dr - (stored() - before)).toBeGreaterThanOrEqual(-1e-9);
    }
  });
});
