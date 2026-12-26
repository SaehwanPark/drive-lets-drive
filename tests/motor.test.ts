import { it, expect } from 'vitest';
import { mountainPreset } from '../src/shared/mountain-cars';
import { MotorControls } from '../src/audio/motor/controls';
import { Combustion } from '../src/audio/motor/combustion';

it('derives spool, lift and the shift cut without changing the drivetrain sample', () => {
  const controls = new MotorControls(mountainPreset('r32').mountain!);
  expect([controls.spec.position, controls.spec.induction]).toEqual(['front', 'twin-turbo']);
  const sample = { engineRpm: 4400, engineLoad: 1, gear: 2, simTimeSec: 0 };
  for (let tick = 0; tick <= 120; tick++)
    controls.read(Object.freeze({ ...sample, simTimeSec: tick / 120 }));
  expect(controls.charge).toBeGreaterThan(0.98);
  controls.read({ ...sample, simTimeSec: 1.01, gear: 3 });
  expect(controls.relief).toBeGreaterThan(0.98);
  expect(controls.load).toBe(0);
  controls.read({ ...sample, simTimeSec: 1.07, gear: 3 });
  expect(controls.load).toBe(1);
  expect(controls.relief).toBeLessThan(0.6);
  controls.read(sample);
  expect([controls.load, controls.charge, controls.relief]).toEqual([1, 0, 0]);
});

it('keeps naturally aspirated pressure at zero through a lift', () => {
  const controls = new MotorControls(mountainPreset('nsx').mountain!);
  expect([controls.spec.position, controls.spec.induction]).toEqual(['mid', 'natural']);
  for (let tick = 0; tick <= 120; tick++) {
    controls.read({
      engineRpm: 7200,
      engineLoad: tick < 90 ? 1 : 0,
      gear: 3,
      simTimeSec: tick / 120,
    });
    expect(controls.charge + controls.relief).toBe(0);
  }
});

it.each([44100, 48000])('keeps the shaft reference through overrun at %d Hz', (rate) => {
  const engine = new Combustion(rate, 6);
  for (const load of [1, 0]) {
    let x = 0,
      y = 0,
      mean = 0,
      peak = 0;
    for (let i = 0; i < rate; i++) {
      const sample = engine.sample(4000, load);
      if (i < 0.2 * rate) continue;
      const phase = (2 * Math.PI * 200 * i) / rate;
      x += Math.cos(phase) * sample;
      y += Math.sin(phase) * sample;
      mean += sample;
      peak = Math.max(peak, Math.abs(sample));
    }
    expect(Math.hypot(x, y) / rate).toBeGreaterThan(0.005);
    expect(Math.abs(mean / rate)).toBeLessThan(0.001);
    expect(peak).toBeLessThan(0.6);
  }
});
