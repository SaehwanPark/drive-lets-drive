import { DriveSound } from '../../../src/audio/drive-sound';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { circuitLayout } from '../../../src/shared/circuit/track';
import { carId, type CarId } from '../../../src/shared/fleet';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import type { VehicleSnapshot } from '../../../src/shared/types';
import { makeInput } from '../../headless/scenarios';
import { straight } from '../../legends/straight';
import { pcm } from '../motor/trace';

// Opening gesture only, in seconds and Hz. The first bite of the starter,
// free rise and ring of the enclosure, independent of actual physics.
const turn: Record<CarId, readonly [number, number, number, number, number]> = {
  ff_compact: [0.22, 2080, 327, 146, 4],
  ff_exec: [0.29, 1660, 268, 123, 4],
  fr_coupe: [0.238, 2210, 263, 136, 4],
  fr_grand: [0.306, 1810, 223, 106, 6],
  awd_hatch: [0.174, 1820, 378, 168, 4],
  awd_rally: [0.274, 2350, 192, 91, 4],
  rr_classic: [0.315, 2140, 293, 103, 6],
  rr_targa: [0.192, 2570, 352, 156, 6],
  gc8: [0.266, 2500, 277, 98, 4],
  evo6: [0.185, 2600, 370, 159, 4],
  r32: [0.322, 2330, 236, 122, 6],
  ae86: [0.281, 2720, 414, 191, 4],
  nsx: [0.225, 2840, 354, 163, 6],
  gt2: [0.15, 3110, 313, 111, 6],
  gt3: [0.248, 3640, 409, 167, 6],
  idr: [0.12, 0, 762, 208, 0],
  one: [0.136, 4030, 614, 202, 6],
  evo: [0.185, 3510, 521, 142, 4],
};
const rate = 48000,
  n = rate * 1.25,
  tau = 2 * Math.PI;
const smooth = (x: number) => Math.min(1, Math.max(0, x));
const gate = (t: number, time: number, fade: number) => smooth((t - time) / fade);
function relay(t: number, r: number, hit: number) {
  if (t < 0) return 0;
  return (
    0.4 * hit * Math.exp(-380 * t) +
    (0.23 * Math.sin(tau * (r * 7.7) * t) + 0.38 * Math.sin(tau * r * t)) * Math.exp(-89 * t)
  );
}

async function motor(v: VehicleSnapshot, id: CarId) {
  const [bite, rise] = turn[id];
  const p = mountainPreset(id);
  const ctx = new OfflineAudioContext(2, n, rate);
  const voice = new DriveSound(
    ctx,
    ctx.destination,
    ctx.createGain(),
    p.track?.model,
    p.mountain,
    p.id,
  );
  const unit = voice.installation?.source;
  try {
    if (unit) {
      await unit.prepare();
      if (!unit['motor'] || unit['controls'].spec.id !== id) throw Error('Wrong engine ' + id);
    } else if (!voice.electric || !v.track?.electric || p.track?.model !== id)
      throw Error('Missing electric drive ' + id);
    const idle = Math.max(800, v.engineRpm);
    for (let i = 0; i < 150; i += 2) {
      const t = i / 120,
        u = Math.max(0, t - bite);
      const flare = gate(u, 0, 0.152) ** 0.74 * Math.exp(-Math.max(0, u - 0.15) * 3.24);
      const rpm = 420 + (idle - 420) * gate(u, 0, 0.109) + (rise - idle) * flare;
      const power =
        0.065 * gate(u, 0, 0.1) + 0.66 * Math.exp(-Math.max(0, u - 0.088) * 10) * gate(u, 0, 0.046);
      const track = v.track;
      if (track?.hybrid)
        Object.assign(track.hybrid, {
          engineKW: 173 * power,
          crankKW: 31 * power,
          generatorKW: 16 * power,
        });
      voice.update({ ...v, simTimeSec: t, engineLoad: power, engineRpm: rpm }, t, false, 'chase');
    }
    return await ctx.startRendering();
  } finally {
    voice.installation?.dispose();
    voice.electric?.dispose();
  }
}

// One take layers the installed engine over contactor, pinion and brush;
// the other excites two acoustic cavities directly at each compression.
function take(id: CarId, baked?: AudioBuffer) {
  const [bite, peak, tooth, box, pots] = turn[id];
  const stereo = new AudioBuffer({ length: n, sampleRate: rate, numberOfChannels: 2 });
  const left = stereo.getChannelData(0),
    right = stereo.getChannelData(1);
  let crank = 0,
    idle = 0,
    brush = 0,
    seed = peak + box,
    pulse = 0,
    body = 0,
    last = 0,
    high = 0,
    spin = 0,
    induction = 0,
    wind = 0;
  const engine = baked ? [baked.getChannelData(0), baked.getChannelData(1)] : undefined;
  let power = 0;
  for (const a of engine ?? []) for (const y of a) power += y * y;
  const level = 0.139 / Math.max(0.002, Math.sqrt(power / (n * 2)));
  const hybrid = id === 'one' || id === 'evo';
  for (let i = 0; i < n; i++) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const noise = seed / 2147483648 - 1;
    const t = i / rate,
      u = t - bite;
    brush += 0.23 * (noise - brush);
    wind += 0.036 * (noise - wind);
    const click =
      relay(t - 0.012, box, noise) +
      0.58 * relay(t - 0.024, box * 1.45, noise) +
      0.66 * relay(u - 0.028, box * 0.62, noise);
    const drag = gate(t, 0.018, 0.053);
    crank +=
      (tau *
        tooth *
        (0.53 + 0.55 * drag + 0.096 * Math.sin(tau * (6 + box * 0.023) * t) + 0.055 * brush)) /
      rate;
    const coil = drag * (1 - gate(u, 0, 0.072));
    let dry =
      click * 0.73 +
      coil *
        (0.097 * Math.sin(crank) + 0.061 * Math.sin(2.92 * crank) + 0.24 * brush + 0.27 * wind);
    if (!baked) {
      const zap = Math.max(0, u);
      const rpm =
        315 +
        gate(zap, 0, 0.1) * 590 +
        (peak - 905) *
          Math.sin(gate(zap, 0, 0.243) * 1.57) *
          Math.exp(-Math.max(0, zap - 0.245) * 3.32);
      const hz = (pots * rpm) / 120;
      const shade = id === 'awd_rally' || id === 'gc8' ? 0.27 : 0.105;
      idle += hz / rate;
      if (idle > 1 + 0.09 * Math.sin(spin * 0.43)) {
        idle -= 1 + 0.09 * Math.sin(spin * 0.43);
        spin++;
        pulse = 1 + shade * Math.cos(spin * 1.57) + noise * 0.33;
      }
      const emit = pulse * (0.93 + 0.48 * brush);
      pulse *= 0.974;
      const force = (box * tau) / rate;
      const out = 2 * body - last + force * force * (emit - body) - 0.31 * force * (body - last);
      last = body;
      body = out;
      high += 0.08 * (body - high);
      dry +=
        gate(u, -0.012, 0.03) *
        (0.42 + 0.31 * Math.exp(-zap * 3)) *
        (0.88 * body + 1.13 * (body - high) + 0.27 * emit + 0.18 * wind);
    }
    if (!pots || hybrid) {
      const time = Math.max(0, t - 0.041);
      const closed = 1 - Math.exp(-time * 5.4);
      const field = tooth * (0.19 + 0.824 * closed);
      induction += (tau * field) / rate;
      const charge = gate(time, 0, 0.134) * (1 - gate(time, 0.31, 0.64));
      dry +=
        (pots ? 0.36 : 1) *
        charge *
        (0.28 * wind +
          0.16 * brush +
          0.113 * Math.sin(induction + 0.44 * wind) +
          0.09 * Math.sin(induction * 0.257) +
          0.032 * Math.sin(induction * 2.028));
    }
    const gain = gate(t, 0, 0.004) * (1 - gate(t, 0.779, 0.463));
    const start = gate(u, -0.024, 0.064) * level;
    const l = dry + (engine ? engine[0]![i]! * start : 0),
      r = 0.86 * dry + (engine ? engine[1]![i]! * start : 0);
    left[i] =
      gain * Math.tanh(l * 1.39 + (right[i - 906] ?? 0) * 0.17 - (left[i - 2384] ?? 0) * 0.094);
    right[i] =
      gain * Math.tanh(0.97 * r + (left[i - 518] ?? 0) * 0.19 + (right[i - 1724] ?? 0) * 0.088);
  }
  return pcm(stereo);
}

export async function fire(id: CarId, modes: ('installed' | 'resonant')[]) {
  const p = mountainPreset(id);
  const sim = await HeadlessSimulation.create({
    layout: circuitLayout(straight(), 80),
    seed: 71,
    presetId: p.id,
    drivingMode: 'Sport',
  });
  try {
    sim.loadPreset(p, true);
    sim.createCircuitField([{ preset: p, mode: 'Sport' }]).stage(0, 80, 0, 0);
    const initial = structuredClone(sim.getSnapshot());
    const pedal = makeInput(1);
    for (let k = 0; k < 25; k++) sim.step(pedal);
    const v = sim.getSnapshot();
    const actual = (v.track ? sim.getPreset().track?.model : v.mountain?.id) ?? v.presetId;
    if (carId(sim.getPreset()) !== id || actual !== id || v.tick !== 25 || v.speedKmh <= 0)
      throw Error('Wrong start ' + id + ' ' + actual + ' ' + v.speedKmh);
    const data: Record<string, string> = {};
    for (const mode of modes)
      data[mode] = take(id, mode === 'installed' ? await motor(initial, id) : undefined);
    return { id, actual, speed: v.speedKmh, tick: v.tick, crank: turn[id], data };
  } finally {
    sim.dispose();
  }
}
