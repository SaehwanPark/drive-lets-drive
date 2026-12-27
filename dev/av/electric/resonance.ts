// Alternative instrument. Two independent broadband sources excite a
// moving bank of resonators. No phase-locked partial synthesis.
import { clamp01 } from '../../../src/shared/math';
import type { Shaft } from '../../../src/audio/motor/electric';

function vent(ctx: BaseAudioContext, out: AudioNode, from: AudioNode, q: number) {
  const b = ctx.createBiquadFilter(),
    amp = ctx.createGain();
  b.type = 'bandpass';
  b.Q.value = q;
  amp.gain.value = 0;
  from.connect(b).connect(amp).connect(out);
  return (frequency: number, gain: number, t: number) => {
    b.frequency.setTargetAtTime(frequency, t, 0.013);
    amp.gain.setTargetAtTime(gain, t, 0.022);
  };
}
export class Resonance {
  private readonly magnet;
  private readonly poles;
  private readonly retarder;
  private readonly diffuser;
  private readonly inverter;
  private readonly tyre;
  constructor(ctx: BaseAudioContext, front: AudioNode, rear: AudioNode, noise: AudioBuffer) {
    const a = ctx.createBufferSource(),
      b = ctx.createBufferSource();
    a.buffer = b.buffer = noise;
    a.loop = b.loop = true;
    this.magnet = vent(ctx, front, a, 56);
    this.poles = vent(ctx, rear, b, 105);
    this.retarder = vent(ctx, front, b, 118);
    this.inverter = vent(ctx, rear, a, 38);
    this.diffuser = vent(ctx, rear, a, 0.94);
    this.tyre = vent(ctx, front, b, 0.78);
    a.start(0, 1.15);
    b.start(0, 0.293);
  }
  update(e: Shaft, speed: number, ratio: number, t: number) {
    const roll = clamp01((speed - 0.3) / 4);
    const power = clamp01(e.motorKW / 500) * roll;
    const braking = clamp01(e.regenKW / 320) * roll;
    const hz = Math.max(10, e.motorRpm / 60) * ratio;
    const v = clamp01(speed / 76);
    this.magnet(4 * hz, 0.43 * roll + 2.73 * power, t);
    this.poles(8 * hz, 0.22 * roll + 0.908 * power, t);
    this.retarder(6 * hz, 2.94 * braking, t);
    this.inverter((3090 + 3 * hz) * ratio, 0.13 * braking + 0.091 * power, t);
    this.diffuser((356 + 1226 * v) * ratio, 0.207 * roll * v ** 2 * (1 - 0.26 * e.opening), t);
    this.tyre((133 + 162 * v) * ratio, roll * (0.096 + 0.282 * Math.sqrt(v)) + 0.047 * braking, t);
  }
}
