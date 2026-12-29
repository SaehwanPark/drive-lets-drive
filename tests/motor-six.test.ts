import { it, expect } from 'vitest';
import { mountainPreset } from '../src/shared/mountain-cars';
import { EngineAnchors, hasInstallation } from '../src/audio/motor/anchors';
import { Modes } from '../src/audio/motor/six';

it('only attaches the new voices to their own vehicles', () => {
  expect(hasInstallation()).toBe(false);
  expect(hasInstallation(mountainPreset('fr_coupe').mountain)).toBe(false);
  for (const id of ['r32', 'nsx', 'ae86', 'gc8', 'evo6'] as const)
    expect(hasInstallation(mountainPreset(id).mountain)).toBe(true);
});

it.each(['r32', 'nsx'] as const)(
  'places the %s block and tail independently in listener space',
  (id) => {
    const spec = mountainPreset(id).mountain!;
    const a = new EngineAnchors(spec);
    a.locate('cockpit', spec, 0);
    const front = id === 'r32';
    expect(a.z).toBeCloseTo(front ? -1.294 : 0.885);
    expect(a.endZ).toBeGreaterThan(1.9);
    a.locate('cockpit', spec, Math.PI / 2);
    expect(a.x).toBeCloseTo(front ? 1.294 : -0.885);
    expect(a.endX).toBeLessThan(-1.9);
    a.locate('chase', spec, Math.PI, 3, -4, Math.PI / 2);
    expect(a.x).toBeCloseTo(-3 - a.block);
    expect(a.endX).toBeCloseTo(-3 - a.outlet);
    expect(a.z).toBeCloseTo(front ? 10.905 : 8.656724);
  },
);

it.each([44100, 48000])(
  'preserves order and independent airflow through a lift at %i Hz',
  (rate) => {
    for (const mid of [false, true]) {
      const motor = new Modes(rate, mid);
      const dry = new Modes(rate, mid);
      let real = 0,
        imag = 0,
        vent = 0,
        energy = 0,
        peak = 0;
      for (let i = 0; i < rate; i++) {
        const load = i < rate / 2 ? 1 : 0;
        const boost = mid ? 0 : load;
        const release = mid || load ? 0 : Math.exp((0.5 - i / rate) / 0.106);
        motor.sample(4000, load, boost, release);
        dry.sample(4000, load, boost, 0);
        peak = Math.max(peak, Math.abs(motor.engine), Math.abs(motor.exhaust));
        vent += (motor.engine - dry.engine) ** 2;
        energy += (motor.engine - motor.exhaust) ** 2;
        const phase = (2 * Math.PI * 200 * i) / rate;
        real += Math.cos(phase) * motor.exhaust;
        imag += Math.sin(phase) * motor.exhaust;
      }
      expect(Math.hypot(real, imag) / rate).toBeGreaterThan(0.005);
      expect(peak).toBeLessThan(0.6);
      expect(energy / rate).toBeGreaterThan(0.001);
      if (mid) expect(vent).toBe(0);
      else expect(vent / rate).toBeGreaterThan(0.00001);
    }
  },
);
