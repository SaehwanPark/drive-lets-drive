import { expect, it } from 'vitest';
import { EngineAnchors, hasInstallation } from '../src/audio/motor/anchors';
import { MotorControls } from '../src/audio/motor/controls';
import { motorSpec } from '../src/audio/motor/spec';
import { PressureRipples } from '../src/audio/motor/pressure-ripples';
import { mountainPreset } from '../src/shared/mountain-cars';
import gt2 from '../assets/source/cars/gt2/meuspath/contract.json';
import gt3 from '../assets/source/cars/gt3/hoheacht/contract.json';

it.each(['gt2', 'gt3'] as const)('uses the rear installation of %s in both seats', (id) => {
  const p = mountainPreset(id);
  const spec = motorSpec(p.track?.model, p.mountain)!;
  expect(p.mountain).toBeUndefined();
  expect(spec).toMatchObject({ id, cylinders: 6, position: 'rear', engine: 'boxer6' });
  expect(hasInstallation(spec)).toBe(true);
  const mounts = new EngineAnchors(spec);
  for (const [seat, shape] of [
    ['gt2', gt2],
    ['gt3', gt3],
  ] as const) {
    const listener = motorSpec(seat);
    for (const [view, node] of [
      ['cockpit', 'Eye'],
      ['hood', 'Hood'],
      ['chase', 'Chase'],
    ] as const) {
      mounts.locate(view, listener, 0);
      expect(mounts.z + shape.cameras[node][2]!).toBeCloseTo(mounts.block, 6);
      expect(mounts.x).toBeCloseTo(-shape.cameras[node][0]!, 6);
      expect(mounts.endZ).toBeGreaterThan(mounts.z);
      const previous = mounts.endZ;
      mounts.locate(view, listener, Math.PI);
      expect(mounts.endZ).toBeCloseTo(-previous);
    }
  }
  const control = new MotorControls(spec);
  for (let i = 0; i <= 180; i++)
    control.read({ simTimeSec: i / 120, engineRpm: 4000, gear: 2, engineLoad: 1 });
  const boosted = id === 'gt2';
  expect(control.charge > 0.9).toBe(boosted);
  control.read({ simTimeSec: 1.51, engineRpm: 4000, gear: 3, engineLoad: 1 });
  expect(control.load).toBe(0);
  expect(control.relief > 0.9).toBe(boosted);
  control.read({ simTimeSec: 0, engineRpm: 4000, gear: 2, engineLoad: 0 });
  expect([control.charge, control.relief]).toEqual([0, 0]);
});

it('retains five sport models and leaves existing hybrid and electric paths alone', () => {
  for (const id of ['ae86', 'r32', 'nsx', 'gc8', 'evo6'] as const) {
    const p = mountainPreset(id);
    expect(motorSpec(p.track?.model, p.mountain)).toBe(p.mountain);
  }
  for (const id of ['idr', 'one', 'evo'] as const) expect(motorSpec(id)).toBeUndefined();
});

it.each([44100, 48000, 96000])('keeps the rear engines separate and bounded at %i Hz', (rate) => {
  for (const rpm of [4000, 7000]) {
    const ratio = [];
    for (const turbo of [true, false]) {
      const voice = new PressureRipples(rate, turbo);
      let peak = 0,
        total = 0,
        firstX = 0,
        firstY = 0,
        fourthX = 0,
        fourthY = 0;
      for (let n = 0; n < rate; n++) {
        const cut = n >= 0.72 * rate && n < 0.81 * rate;
        voice.sample(rpm, cut ? 0 : 1, turbo && !cut ? 1 : 0, turbo && cut ? 1 : 0);
        const sample = voice.exhaust + 0.65 * voice.engine;
        peak = Math.max(peak, Math.abs(voice.exhaust), Math.abs(voice.engine), Math.abs(sample));
        if (n < rate * 0.18 || n > rate * 0.7) continue;
        total += sample * sample;
        const q = (Math.PI * 2 * (rpm / 20) * n) / rate;
        firstX += Math.cos(q) * sample;
        firstY += Math.sin(q) * sample;
        fourthX += Math.cos(q * 4) * sample;
        fourthY += Math.sin(q * 4) * sample;
      }
      expect(peak).toBeLessThan(1);
      expect(total / rate).toBeGreaterThan(0.002);
      ratio.push(Math.hypot(fourthX, fourthY) / Math.hypot(firstX, firstY));
    }
    expect(ratio[1]!).toBeGreaterThan(2 * ratio[0]!);
  }
});
