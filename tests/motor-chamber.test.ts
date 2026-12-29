import { expect, it } from 'vitest';
import { CrossChamber } from '../src/audio/motor/cross-chamber';

const rate = 48000;
function pressure(rpm: number) {
  const motor = new CrossChamber(rate);
  let sum = 0,
    cos = 0,
    sin = 0,
    hiss = 0,
    peak = 0,
    on = 0,
    lift = 0,
    previous = 0;
  for (let i = 0; i < rate; i++) {
    const load = i < rate * 0.7 ? 1 : 0;
    motor.sample(rpm, load);
    const { engine, exhaust } = motor;
    peak = Math.max(peak, Math.abs(engine), Math.abs(exhaust));
    if (i >= rate * 0.2 && i < rate * 0.7) {
      const t = (Math.PI * 2 * rpm * i) / (20 * rate);
      sin += exhaust * Math.sin(t);
      cos += exhaust * Math.cos(t);
      sum += (exhaust - engine) ** 2;
      hiss += (engine - previous) ** 2;
      on += engine ** 2;
    }
    if (i >= rate * 0.85) lift += engine ** 2;
    previous = engine;
  }
  return {
    order: Math.hypot(cos, sin) / rate,
    spread: sum / rate,
    peak,
    grain: hiss / on,
    release: lift / on,
  };
}

it('carries the 120 degree firing order through both chamber states', () => {
  const low = pressure(4400),
    high = pressure(7300);
  for (const sound of [low, pressure(5100), high]) {
    expect(sound.order).toBeGreaterThan(0.015);
    expect(sound.peak).toBeLessThan(0.47);
    expect(sound.spread).toBeGreaterThan(0.002);
    expect(sound.release).toBeLessThan(0.069);
  }
  expect(high.grain).toBeGreaterThan(1.1 * low.grain);
});
