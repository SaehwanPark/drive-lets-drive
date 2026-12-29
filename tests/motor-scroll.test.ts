import { it, expect } from 'vitest';
import { EngineAnchors, hasInstallation } from '../src/audio/motor/anchors';
import { MotorControls } from '../src/audio/motor/controls';
import { TwinScroll } from '../src/audio/motor/twin-scroll';
import { pathPhase } from '../src/audio/motor/path-phase';
import { mountainPreset } from '../src/shared/mountain-cars';

it('locates a transverse four and a left outlet from the right seat', () => {
  const spec = mountainPreset('evo6').mountain!;
  expect(hasInstallation(spec)).toBe(true);
  const p = new EngineAnchors(spec);
  p.locate('cockpit', spec, 0);
  expect(p.x).toBeCloseTo(-0.348);
  expect(p.z).toBeCloseTo(-1.328);
  expect(p.endX).toBeCloseTo(-0.856);
  expect(p.endZ).toBeCloseTo(1.962);
  p.locate('chase', spec, 0);
  expect(p.endX).toBeCloseTo(-0.508);
  expect(p.endZ).toBeCloseTo(2.14 - 4.571699468399418);
});

it('releases on the 2–3 change and builds boost without feeding back into RPM', () => {
  const turbo = new MotorControls(mountainPreset('evo6').mountain!);
  const air = new MotorControls(mountainPreset('ae86').mountain!);
  for (let i = 0; i < 182; i++) {
    const v = Object.freeze({
      simTimeSec: i / 60,
      engineLoad: 1,
      gear: i < 120 ? 2 : 3,
      engineRpm: 4000,
    });
    turbo.read(v);
    air.read(v);
    expect(air.charge).toBe(0);
    expect(air.relief).toBe(0);
    expect(turbo.rpm).toBe(air.rpm);
    if (i === 120) {
      expect(turbo.load).toBe(0);
      expect(turbo.relief).toBeGreaterThan(0.95);
    }
    if (i === 122) expect(turbo.charge).toBeLessThan(0.31);
    if (i === 123) {
      expect(turbo.load).toBe(1);
      expect(turbo.charge).toBeLessThan(0.36);
    }
  }
  expect(turbo.charge).toBeGreaterThan(0.95);
  expect(turbo.relief).toBeLessThan(0.001);
  turbo.read({ simTimeSec: 0, engineRpm: 860, gear: 1, engineLoad: 0 });
  expect([turbo.charge, turbo.relief]).toEqual([0, 0]);
});

it.each([44100, 48000, 96000])(
  'retains one pulse per revolution below the firing peak and a decaying release at %i Hz',
  (rate) => {
    const a = new TwinScroll(rate),
      b = new TwinScroll(rate);
    let peak = 0,
      early = 0,
      late = 0;
    const data = new Float32Array(0.75 * rate);
    for (let i = -rate / 2; i < rate * 1.25; i++) {
      const coast = i >= data.length;
      const t = (i - data.length) / rate;
      const charge = coast ? Math.exp(-t / 0.042) : 0.96;
      a.sample(4000, coast ? 0 : 1, charge, coast ? Math.exp(-t / 0.106) : 0);
      b.sample(4000, coast ? 0 : 1, charge, 0);
      if (a.exhaust !== b.exhaust) throw Error('intake relief at outlet');
      peak = Math.max(peak, Math.abs(a.engine), Math.abs(a.exhaust));
      if (i >= 0 && !coast) data[i] = a.exhaust;
      if (coast) {
        if (t < 0.25) early += (a.engine - b.engine) ** 2;
        else late += (a.engine - b.engine) ** 2;
      }
    }
    expect(peak).toBeLessThan(0.85);
    expect(early / rate).toBeGreaterThan(1e-6);
    expect(late).toBeLessThan(0.12 * early);
    const response = (k: number) => {
      let x = 0,
        y = 0;
      for (let i = 0; i < data.length; i++) {
        const angle = (2 * Math.PI * 4000 * i * k) / (rate * 120);
        x += data[i]! * Math.cos(angle);
        y += data[i]! * Math.sin(angle);
      }
      return Math.hypot(x, y) / data.length;
    };
    expect(response(4)).toBeGreaterThan(0.06);
    const relative = response(2) / response(4);
    expect(relative).toBeGreaterThan(0.08);
    expect(relative).toBeLessThan(0.29);
    expect(response(3)).toBeLessThan(response(2));
  },
);
it('retains four distinct load envelopes in the native path', () => {
  const levels = [];
  for (let part = 0; part < 4; part++) {
    const x = new Float32Array(193),
      y = new Float32Array(193);
    pathPhase(x, y, part);
    const a = (k: number) => Math.hypot(x[k]!, y[k]!);
    expect(a(0)).toBe(0);
    expect(a(2)).toBeLessThan(a(4));
    expect(a(2)).toBeGreaterThan(a(3));
    expect(a(4)).toBeGreaterThan(a(8));
    levels.push(a(12));
  }
  expect(new Set(levels).size).toBe(4);
});
