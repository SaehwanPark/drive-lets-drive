import { expect, it } from 'vitest';
import { RearDifferential } from '../src/physics/rear-differential';
import { legendPreset } from '../src/shared/circuit/legends';

const p = legendPreset('evo');
const spec = p.track!.hybrid!.sprintAxle!.rearLock;
const r = p.wheelRadiusM,
  dt = 1 / 120;
const free = { ...spec, power: 0, overrun: 0, preloadNm: 0 };

function axle(locked = true) {
  const a = new RearDifferential(locked ? spec : free);
  a.stage(21, r);
  return a;
}

function step(a: RearDifferential, left: number, right: number, torque: number, coast = 0) {
  let heat = 0;
  for (const w of [a.left, a.right]) {
    w.reset();
    w.speedMs = 21;
    w.peakN = w.gripN = w === a.left ? left : right;
    w.engineBrakeN = coast;
  }
  a.solve(dt, r, 0.12, torque, 5e5, 150);
  for (const w of [a.left, a.right]) {
    const acceleration = (w.omega - w.previous) / dt;
    expect(spec.wheelInertiaKgM2 * acceleration).toBeCloseTo(
      w.axleNm - w.resistanceNm - r * w.roadN,
      8,
    );
    expect(Math.abs(w.roadN)).toBeLessThanOrEqual(w.limitN);
    if (!w.peakN) expect(Math.abs(w.roadN)).toBe(0);
    heat += (w.resistanceNm * w.omega) / 1000;
  }
  expect(Math.abs(a.transferNm)).toBeLessThanOrEqual(a.capacityNm);
  expect(a.transferNm * (a.right.omega - a.left.omega)).toBeGreaterThanOrEqual(-1e-8);
  expect(a.slipKW).toBeGreaterThanOrEqual(-1e-10);
  expect((a.torqueNm * a.carrier) / 1000).toBeCloseTo(
    a.roadKW + a.slipKW + a.integrationKW + a.inertiaKW + a.lockKW + heat,
    9,
  );
}

it('isolates rear lock with equal contact speeds while the unloaded shaft spins up', () => {
  const on = axle(),
    off = axle(false),
    mirror = axle();
  for (let i = 0; i < 4; i++) {
    step(on, 6000, 0, 1000);
    step(off, 6000, 0, 1000);
    step(mirror, 0, 6000, 1000);
    expect(on.torqueNm).toBe(off.torqueNm);
    expect(on.transferNm).toBeCloseTo(185);
    expect(on.right.omega).toBeGreaterThan(on.left.omega);
    expect(on.right.omega).toBeLessThan(off.right.omega);
    expect(on.left.roadN).toBeGreaterThan(off.left.roadN);
    expect(on.left.roadN).toBeCloseTo(mirror.right.roadN, 9);
    expect(on.lockKW).toBeGreaterThan(0);
    expect(mirror.transferNm).toBeCloseTo(-on.transferNm);
  }
  // No input and both tires off the road. The faster shaft gives up
  // angular momentum to its partner, with finite internal dissipation.
  const mean = on.carrier;
  step(on, 0, 0, 1000);
  expect(on.torqueNm).toBe(0);
  expect(on.carrier).toBeCloseTo(mean, 9);
  expect(on.lockKW).toBeGreaterThan(0);
  expect(on.roadKW).toBe(0);
  step(on, 6000, 6000, 0);
  expect(on.right.roadN).toBeGreaterThan(0);
  expect(on.inertiaKW).toBeLessThan(0);
});

it('sticks below the preload bound, opposes shaft slip even in coast and never adds energy', () => {
  const a = axle();
  step(a, 6000, 0, 150);
  expect(a.left.omega).toBeCloseTo(a.right.omega, 9);
  expect(Math.abs(a.transferNm)).toBeLessThan(90);
  expect(a.lockKW).toBeCloseTo(0, 9);
  a.left.omega = 85;
  a.right.omega = 50;
  step(a, 6000, 6000, 0, 800);
  expect(a.capacityNm).toBeCloseTo(0.52 * 800 * r);
  expect(a.transferNm).toBeCloseTo(-a.capacityNm);
  expect(a.lockKW).toBeGreaterThan(0);
});

it('respects the combined circle, shaft speed and power even if a spun tire returns', () => {
  const a = axle();
  a.left.omega = 96;
  for (const w of [a.left, a.right]) {
    w.speedMs = 21;
    w.peakN = w.gripN = 6000;
    w.lateralN = 5500;
  }
  a.solve(dt, r, 0.12, 6000, 50000, 88);
  expect(a.torqueNm * a.carrier).toBeCloseTo(50000, 4);
  expect(a.carrier).toBeLessThan(88);
  const out = { effectiveMu: 0, lateralForceN: 0, longitudinalForceN: 0, gripUtilization: 0 };
  a.left.forces(out, 2500);
  expect(Math.hypot(out.lateralForceN, out.longitudinalForceN)).toBeCloseTo(6000, 8);
  a.solve(dt, r, 0.12, 6000, 500000, 51);
  expect(a.torqueNm).toBe(0);
});
