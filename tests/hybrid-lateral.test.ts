import { expect, it } from 'vitest';
import { chassisInertia } from '../src/physics/chassis-load';
import { hybridDemandAngle, HybridLateralImpulse } from '../src/physics/hybrid-lateral';
import { computeEffectiveMu, computeTireForces } from '../src/physics/tire-model';
import { legendPreset } from '../src/shared/circuit/legends';
import { FIXED_DT } from '../src/shared/types';

const right = { x: 1, y: 0, z: 0 },
  up = { x: 0, y: 1, z: 0 },
  forward = { x: 0, y: 0, z: -1 };
const center = { x: 0, y: 0, z: 0 };
const wheels = [0, 1, 2, 3] as const;

it.each(['evo', 'one'] as const)('dissipates symmetric %s lateral and yaw perturbations', (car) => {
  const p = legendPreset(car),
    inertia = chassisInertia(p),
    bound = new HybridLateralImpulse(p.massKg, inertia);
  const grounded = new Uint8Array(4).fill(1);
  const frames = wheels.map(() => ({ tireNormalLoadN: (p.massKg * 9.81) / 4 }));
  const z = (i: number) => (i < 2 ? -p.frontAxleZM : p.rearAxleZM) - p.comOffsetZM;
  for (const i of wheels)
    bound.observe(
      i,
      right,
      { x: (i % 2 ? 1 : -1) * p.halfTrackM, y: -p.track!.cgHeightM, z: z(i) },
      center,
      right,
      up,
      forward,
    );

  // Free planar body, no assist, suspension or power impulses. Include
  // roll energy imparted by the 4 cm arm even though initial roll is zero.
  function step(side: number, yaw: number) {
    let impulse = 0,
      moment = 0;
    for (const i of wheels) {
      const u = side + z(i) * yaw;
      const load = frames[i]!.tireNormalLoadN;
      const peak = load * computeEffectiveMu(p.tire, 1, load, i < 2);
      const row = bound.row(i, grounded, frames);
      const angle = hybridDemandAngle(p.tire, Math.atan2(u, 2), u, peak, 1, row, FIXED_DT);
      const force = computeTireForces(p.tire, 1, load, angle, 0, i < 2, {
        lateralForceN: 0,
        longitudinalForceN: 0,
        effectiveMu: 0,
        gripUtilization: 0,
      }).lateralForceN;
      expect(force * u).toBeLessThan(0);
      expect(Math.abs(force) * FIXED_DT * row).toBeCloseTo(Math.abs(u), 12);
      impulse += force * FIXED_DT;
      moment += z(i) * force * FIXED_DT;
    }
    const v = side + impulse / p.massKg,
      w = yaw + moment / inertia.y;
    const after = p.massKg * v ** 2 + inertia.y * w ** 2 + (0.04 * impulse) ** 2 / inertia.z;
    expect(after).toBeLessThan(p.massKg * side ** 2 + inertia.y * yaw ** 2);
    return { v, w };
  }
  for (const [v, w] of [
    [0, 0.03],
    [0.04, 0],
    [0.01, -0.02],
  ] as const) {
    const positive = step(v, w),
      negative = step(-v, -w);
    expect(negative.v).toBe(-positive.v);
    expect(negative.w).toBe(-positive.w);
  }
});

it('uses the steered tangent and both heights, excluding air and zero-load contacts', () => {
  const bound = new HybridLateralImpulse(1000, { x: 800, y: 1200, z: 500 });
  const frames = wheels.map(() => ({ tireNormalLoadN: 2500 }));
  const grounded = new Uint8Array([1, 1, 1, 0]);
  frames[2]!.tireNormalLoadN = 0;
  const tangent = { x: 0.8, y: 0, z: -0.6 };
  for (const i of wheels)
    bound.observe(
      i,
      i ? right : tangent,
      { x: 1, y: -0.2, z: i ? 1 : -2 },
      center,
      right,
      up,
      forward,
    );
  // Yaw arms -1 and +1. The self response is largest at the impulse
  // height, the negative cross term is largest at the road.
  const self = 1 / 1000 + 1 / 1200 + 0.04 ** 2 * (0.6 ** 2 / 800 + 0.8 ** 2 / 500);
  const other = 0.8 / 1000 - 1 / 1200 - (0.2 * 0.04 * 0.8) / 500;
  expect(bound.row(0, grounded, frames)).toBeCloseTo(self + Math.abs(other), 14);
});

it('keeps the unbounded curve and charges standstill attenuation only once', () => {
  const tire = legendPreset('evo').tire;
  const demand = (u: number, speed: number, scale = 1) =>
    hybridDemandAngle(tire, Math.atan2(u, speed), u, 6000, scale, 0.004, FIXED_DT);
  expect(demand(0, 2)).toBe(0);
  expect(demand(0.01, 40)).toBe(Math.atan2(0.01, 40));
  expect(demand(-12, 40)).toBe(Math.atan2(-12, 40));
  expect(demand(0.01, 1.35, 0.1)).toBe(Math.atan2(0.01, 1.35));
  expect(demand(0.01, 1.35, 0.5)).toBeCloseTo(demand(0.02, 1.35), 14);
});
