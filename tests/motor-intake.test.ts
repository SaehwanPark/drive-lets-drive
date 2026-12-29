import { it, expect } from 'vitest';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { Plenum } from '../src/audio/motor/plenum';
import { bank } from '../src/audio/motor/bank';
import { mountainPreset } from '../src/shared/mountain-cars';

it('keeps the front block and left tail aligned with the three-door camera mounts', () => {
  const spec = mountainPreset('ae86').mountain!;
  const a = new EngineAnchors(spec);
  a.locate('cockpit', spec, 0);
  expect(a.x).toBeCloseTo(-0.316);
  expect(a.z).toBeCloseTo(-1.174);
  expect(a.endX).toBeCloseTo(-0.828);
  expect(a.endZ).toBeCloseTo(1.822);
  a.locate('chase', spec, 0);
  expect(a.endZ).toBeCloseTo(2.015 - 4.4525);
  expect(a.endX).toBeCloseTo(-0.512);
  expect(a.z).toBeCloseTo(-0.981 - 4.4525);
  a.locate('chase', spec, Math.PI);
  expect(a.endX).toBeCloseTo(0.512);
  expect(a.endZ).toBeCloseTo(4.4525 - 2.015);
});

it.each([44100, 48000, 96000])('keeps the two tracts and firing interval at %i Hz', (rate) => {
  const air = new Plenum(rate);
  let max = 0,
    attack = 0,
    coast = 0;
  let a = 0,
    b = 0,
    c = 0,
    d = 0;
  for (let i = 0; i < rate * 2; i++) {
    const t = i / rate;
    air.sample(t < 1.5 ? 4000 : 5000, t < 1 || t >= 1.5 ? 1 : 0);
    max = Math.max(max, Math.abs(air.engine), Math.abs(air.exhaust));
    if (t >= 0.25 && t < 1) {
      const angle = (t * Math.PI * 2 * 4000) / 30;
      a += air.exhaust * Math.cos(angle);
      b += air.exhaust * Math.sin(angle);
      c += air.exhaust * Math.cos(angle / 2);
      d += air.exhaust * Math.sin(angle / 2);
      attack += air.engine ** 2;
    }
    if (t >= 1.125 && t < 1.5) coast += air.engine ** 2;
  }
  expect(max).toBeLessThan(1);
  expect(attack).toBeGreaterThan(4 * coast);
  expect(Math.hypot(a, b)).toBeGreaterThan(10 * Math.hypot(c, d));
  expect(air['open']).toBeCloseTo(1, 4);
  for (let i = 0; i < rate / 2; i++) air.sample(3000, 1);
  expect(air['open']).toBeCloseTo(0, 4);
});

it('keeps four evenly spaced pulses after loss of the audio worklet', () => {
  for (let i = 0; i < 4; i++) {
    const x = new Float32Array(193),
      y = new Float32Array(193);
    bank(x, y, i);
    const level = (n: number) => Math.hypot(x[n]!, y[n]!);
    expect(level(0)).toBe(0);
    expect(level(4)).toBeGreaterThan(6 * level(2));
    expect(level(8)).toBeGreaterThan(0);
  }
});
