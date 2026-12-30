import { expect, it } from 'vitest';
import { makeInput } from '../dev/headless/scenarios';
import {
  createInputAssistState,
  computeMaxSteerAngleRad,
  stepInputAssist,
} from '../src/physics/input-assist';
import { Drift } from '../src/shared/drift-input';
import { DRIVING_MODES, VEHICLE_PRESETS } from '../src/shared/presets';
import { FIXED_DT, type ProcessedInputFrame, type VehicleSnapshot } from '../src/shared/types';

const config = VEHICLE_PRESETS.fr_coupe.assist;
const lock = computeMaxSteerAngleRad(16, config);
const held = Drift.Enabled | Drift.Held;
function drive(side = 1, practice = true) {
  const car = {
    gear: 2,
    groundedWheels: 4,
    totalCollisions: 0,
    forwardSpeedMs: 16,
    yawRateRadS: 0,
    impact: { wall: 0, vehicle: 0, fixture: 0, cone: 0 },
    wheels: Array.from({ length: 4 }, () => ({ gripUtilization: 0.22, slipAngleRad: 0 })),
  } as VehicleSnapshot;
  const raw = makeInput(0.43, 0, side);
  const stock = createInputAssistState(),
    active = createInputAssistState();
  const direction = side === 1 ? Drift.Left : Drift.Right;
  function tick(bits = held | direction, slip = 0) {
    raw.driftInput = bits;
    const process = (state: typeof active, enabled: boolean) =>
      stepInputAssist(
        state,
        raw,
        config,
        DRIVING_MODES.Sport,
        16,
        16 * Math.tan(slip),
        slip,
        0,
        FIXED_DT,
        {} as ProcessedInputFrame,
        0,
        car.yawRateRadS,
        car,
        enabled,
      );
    const out = process(active, practice),
      reference = process(stock, false);
    expect(active.drift.beforeRad).toBe(reference.steerAngleRad);
    expect(out.throttle).toBe(reference.throttle);
    expect(out.brake).toBe(reference.brake);
    expect(out.handbrake).toBe(reference.handbrake);
    if (!practice || active.drift.action === 'input') expect(out).toEqual(reference);
    const limit =
      active.drift.action === 'input' || active.drift.action === 'release'
        ? Math.max(lock, Math.abs(reference.steerAngleRad))
        : lock;
    expect(Math.abs(out.steerAngleRad)).toBeLessThanOrEqual(limit + 1e-9);
    return out.steerAngleRad;
  }
  return {
    car,
    raw,
    tick,
    drift: active.drift,
    press: () => tick(held | direction | Drift.Pressed),
  };
}

it('keeps preview-only, missing and saturated entry inputs on the stock path', () => {
  const preview = drive(1, false);
  expect(preview.press()).toBeGreaterThan(0);
  const { car, press, tick, drift } = drive();
  car.wheels[0].gripUtilization = 1;
  expect(press()).toBeGreaterThan(0);
  expect(drift.action).toBe('turn');
  tick(0);
  expect(drift.intent.phase).toBe('idle');
});

it('limits one transfer, returns on early release and never reloads an earlier key through neutral', () => {
  for (const side of [1, -1]) {
    const { press, tick, raw, drift } = drive(side);
    let previous = press();
    expect(previous * side).toBeLessThan(0);
    const direction = side === 1 ? Drift.Left : Drift.Right;
    for (let i = 1; i <= 40; i++) {
      const angle = tick(Drift.Enabled | direction | (i < 7 ? Drift.Held : 0));
      expect(Math.abs(angle - previous)).toBeLessThanOrEqual(
        lock * config.steerReturnRate * FIXED_DT + 1e-9,
      );
      previous = angle;
    }
    expect(drift.intent.phase).toBe('idle');
    expect(previous).toBe(drift.beforeRad);
    raw.steer = 0;
    for (let i = 0; i < 20; i++) previous = tick(Drift.Enabled);
    expect(previous).toBe(0);
    press();
    raw.steer = 0;
    for (let i = 0; i < 18; i++) expect(side * tick(Drift.Enabled)).toBeLessThanOrEqual(0);
  }
});

it('restores Sport’s extra steering travel after releasing just the assist key', () => {
  const { press, tick, drift } = drive();
  press();
  for (let i = 0; i < 90; i++) tick();
  expect(drift.beforeRad).toBeGreaterThan(lock);
  for (let i = 0; i < 20; i++) tick(Drift.Enabled | Drift.Left);
  expect(drift.intent.phase).toBe('idle');
  expect(drift.afterRad).toBe(drift.beforeRad);
});

it('uses one bounded countersteer demand for measured slip, then gives control back', () => {
  const { press, tick, car, drift } = drive();
  car.yawRateRadS = 0.85;
  car.wheels[2].slipAngleRad = 0.2;
  press();
  let angle = 0;
  for (let i = 0; i < 35; i++) angle = tick(held | Drift.Left, 0.18);
  expect(drift.action).toBe('recover');
  expect(angle).toBeCloseTo(-0.35 * lock, 8);
  for (let i = 0; i < 40; i++) angle = tick(Drift.Enabled | Drift.Left, 0.18);
  expect(angle).toBe(drift.beforeRad);
});

it('yields on the interruption tick and ignores held keys after recovery', () => {
  for (const cause of ['opposite', 'pad', 'mouse', 'pause', 'air', 'contact', 'both'] as const) {
    const { tick, press, drift, raw, car } = drive();
    press();
    expect(drift.action).toBe('transfer');
    let bits = held | Drift.Left;
    if (cause === 'opposite') {
      raw.steer = -1;
      bits = held | Drift.Right;
    }
    if (cause === 'both') {
      raw.steer = 0;
      bits |= Drift.Right;
    }
    if (cause === 'pad') bits |= Drift.Pad;
    if (cause === 'mouse') bits |= Drift.Mouse;
    if (cause === 'pause') {
      raw.steer = 0;
      bits = Drift.Enabled | Drift.Cancel;
    }
    if (cause === 'air') car.groundedWheels = 3;
    if (cause === 'contact') car.impact.wall = 25;
    tick(bits);
    expect(drift.action).toBe('input');
    car.groundedWheels = 4;
    car.impact.wall = 0;
    raw.steer = 1;
    tick();
    expect(drift.intent.weight).toBe(0);
    expect(drift.action).toBe('input');
  }
});
