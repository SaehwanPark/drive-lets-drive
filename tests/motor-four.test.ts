import { expect, it } from 'vitest';
import { Boxer } from '../src/audio/motor/boxer';
import { flows } from '../src/audio/motor/flows';
import { EngineAnchors, hasInstallation } from '../src/audio/motor/anchors';
import { mountainPreset } from '../src/shared/mountain-cars';

it('places the low forward block and the left outlet relative to a right-hand driver', () => {
  const spec = mountainPreset('gc8').mountain!;
  expect(hasInstallation(spec)).toBe(true);
  const a = new EngineAnchors(spec);
  a.locate('cockpit', spec, 0);
  expect(a.x).toBeCloseTo(-0.335);
  expect(a.z).toBeCloseTo(-1.42);
  expect(a.endX).toBeCloseTo(-0.78);
  expect(a.endZ).toBeCloseTo(1.993);
  a.locate('cockpit', spec, Math.PI / 2);
  expect(a.x).toBeCloseTo(1.42);
  expect(a.z).toBeCloseTo(-0.335);
  expect(a.endX).toBeCloseTo(-1.993);
  expect(a.endZ).toBeCloseTo(-0.78);
  a.locate('hood', spec, 0, 2, -1, Math.PI / 2);
  expect(a.x).toBeCloseTo(0.74);
  expect(a.endX).toBeCloseTo(4.153);
  expect(a.endZ).toBeCloseTo(0.261);
  a.locate('chase', spec, 0);
  expect(a.z).toBeCloseTo(-5.785);
  expect(a.endX).toBeCloseTo(-0.446);
  expect(a.endZ).toBeCloseTo(-2.372);
});

function magnitude(x: Float32Array, order: number, rate: number) {
  let re = 0,
    im = 0;
  for (let i = 0; i < x.length; i++) {
    const p = (Math.PI * 2 * 4000 * order * i) / (120 * rate);
    re += x[i]! * Math.cos(p);
    im += x[i]! * Math.sin(p);
  }
  return Math.hypot(re, im) / x.length;
}
it.each([44100, 48000, 96000])(
  'keeps the four-stroke comb on both paths and vents only at the intake at %i Hz',
  (rate) => {
    const box = new Boxer(rate),
      closed = new Boxer(rate);
    const block = new Float32Array(rate * 0.75),
      tail = new Float32Array(block.length);
    const gap = [0, 0];
    let peak = 0;
    for (let i = -rate / 2; i < rate * 1.25; i++) {
      const t = i / rate - 0.75,
        lift = t >= 0;
      const pressure = lift ? Math.exp(-t / 0.042) : 1;
      box.sample(4000, lift ? 0 : 1, pressure, lift ? Math.exp(-t / 0.106) : 0);
      closed.sample(4000, lift ? 0 : 1, pressure, 0);
      peak = Math.max(peak, Math.abs(box.engine), Math.abs(box.exhaust));
      if (i >= 0 && !lift) {
        block[i] = box.engine;
        tail[i] = box.exhaust;
      }
      if (lift) {
        const k = t < 0.25 ? 0 : 1;
        gap[k] = gap[k]! + (box.engine - closed.engine) ** 2;
        if (box.exhaust !== closed.exhaust) throw Error('release leaked into tail');
      }
    }
    expect(peak).toBeLessThan(0.25);
    expect(gap[0]! / rate).toBeGreaterThan(1e-6);
    expect(gap[1]!).toBeLessThan(gap[0]! * 0.1);
    for (const samples of [block, tail]) {
      const main = magnitude(samples, 4, rate);
      expect(main).toBeGreaterThan(0.02);
      for (const k of [1, 2, 3, 5]) {
        const ratio = magnitude(samples, k, rate) / main;
        expect(ratio).toBeGreaterThan(0.05);
        expect(ratio).toBeLessThan(0.65);
      }
    }
  },
);

it('retains paired sidebands and separate load envelopes without the processor', () => {
  const high = [];
  for (let part = 0; part < 4; part++) {
    const re = new Float32Array(193),
      im = new Float32Array(193);
    flows(re, im, part);
    const amp = (k: number) => Math.hypot(re[k]!, im[k]!);
    expect(amp(0)).toBe(0);
    expect(amp(3) / amp(4)).toBeGreaterThan(0.1);
    expect(amp(1) / amp(4)).toBeGreaterThan(0.1);
    expect(amp(4)).toBeGreaterThan(amp(8));
    high.push(amp(16) / amp(4));
  }
  expect(new Set(high).size).toBe(4);
});
