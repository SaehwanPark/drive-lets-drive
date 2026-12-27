import { clamp01 } from '../../shared/math';
import { rotor, air } from './electric';
import { Recovery, type Flow, type Axle } from './recovery';

export class Manifold {
  private readonly exhaust;
  private readonly crank;
  private readonly rasp;
  private readonly wash;
  private readonly axle;
  private readonly throat;
  private readonly sources;
  private readonly flutter;
  constructor(
    ctx: BaseAudioContext,
    front: AudioNode,
    bay: AudioNode,
    rear: AudioNode,
    noise: AudioBuffer,
  ) {
    this.throat = ctx.createBiquadFilter();
    this.throat.type = 'peaking';
    this.throat.Q.value = 1.65;
    this.throat.frequency.value = 426;
    this.throat.connect(rear);
    this.exhaust = rotor(
      ctx,
      this.throat,
      [
        0, 0.04, 0.095, 0.39, 0.074, 0.11, 1, 0.062, 0.11, 0.36, 0.05, 0.041, 0.52, 0, 0.035, 0.17,
        0.025, 0, 0.31, 0.022, 0, 0.086, 0, 0, 0.15, 0, 0, 0.121, 0, 0, 0.048,
      ],
    );
    this.crank = rotor(
      ctx,
      bay,
      [
        0, 0.11, 0.41, 0.38, 1, 0.07, 0.23, 0, 0.117, 0.043, 0.18, 0.072, 0.19, 0.036, 0, 0.34,
        0.021, 0, 0.08,
      ],
    );
    this.rasp = air(ctx, this.throat, noise, 0.381, 2.1);
    this.wash = air(ctx, bay, noise, 1.48, 0.96);
    this.flutter = air(ctx, this.exhaust.hz, noise, 1.96, 0.64);
    this.flutter.hz.value = 31;
    this.sources = [this.exhaust, this.crank, this.rasp, this.wash, this.flutter];
    this.axle = new Recovery(ctx, front, bay, noise);
  }
  update(h: Flow, e: Axle, rpm: number, boost: number, speed: number, ratio: number, t: number) {
    const load = Math.sqrt(clamp01(h.engineKW / 422));
    const cycle = (rpm / 120) * ratio;
    this.exhaust.hz.setTargetAtTime(cycle, t, 0.013);
    this.crank.hz.setTargetAtTime(cycle, t, 0.013);
    this.exhaust.level.setTargetAtTime(0.09 + 0.19 * load, t, 0.01);
    this.crank.level.setTargetAtTime(
      0.028 + 0.048 * load + 0.028 * clamp01(h.crankKW / 120),
      t,
      0.016,
    );
    this.throat.gain.setTargetAtTime(1.2 + 4 * load, t, 0.02);
    this.rasp.hz.setTargetAtTime(7 * cycle + 235 * ratio, t, 0.012);
    this.rasp.level.setTargetAtTime(0.069 + 0.22 * load, t, 0.012);
    this.wash.hz.setTargetAtTime(2 * cycle + 226 * ratio, t, 0.035);
    this.wash.level.setTargetAtTime(0.09 + 0.19 * load, t, 0.017);
    this.flutter.level.setTargetAtTime(17 + 9 * load, t, 0.02);
    this.axle.update(h, e, boost, speed, ratio, t);
  }
  get voices() {
    return this.sources.length + this.axle.voices;
  }
  dispose() {
    for (const { source } of this.sources) {
      source.stop();
      source.disconnect();
    }
    this.axle.dispose();
  }
}

// Uneven combustion excites the pipe. Mix turbulent pressure into the
// opening-and-closing exhaust rather than boosting the bright harmonics.
export class RacePlus extends Manifold {
  private readonly burst;
  private readonly back;
  private readonly skin;
  private readonly rough;
  constructor(
    ctx: BaseAudioContext,
    front: AudioNode,
    bay: AudioNode,
    rear: AudioNode,
    noise: AudioBuffer,
  ) {
    const flow = ctx.createGain();
    flow.connect(rear);
    const tail = ctx.createBiquadFilter();
    tail.type = 'peaking';
    tail.frequency.value = 1730;
    tail.Q.value = 0.86;
    tail.connect(flow);
    const cover = ctx.createBiquadFilter();
    cover.type = 'lowpass';
    cover.Q.value = -2;
    cover.connect(front);
    super(ctx, cover, bay, tail, noise);
    this.burst = air(ctx, flow.gain, noise, 1.82, 0.78);
    this.rough = air(ctx, flow.gain, noise, 0.81, 1.09);
    this.rough.hz.value = 72;
    this.back = tail;
    this.skin = cover;
  }
  override update(
    h: Flow,
    e: Axle,
    rpm: number,
    boost: number,
    speed: number,
    ratio: number,
    t: number,
  ) {
    super.update(h, e, rpm, boost, speed, ratio, t);
    const v = Math.sqrt(clamp01(h.engineKW / 422));
    this.burst.hz.setTargetAtTime((720 + rpm * 0.091) * ratio, t, 0.013);
    this.burst.level.setTargetAtTime(0.41 + 0.86 * v, t, 0.012);
    this.rough.level.setTargetAtTime(2.1 + 0.47 * (1 - v), t, 0.014);
    this.back.gain.setTargetAtTime(1.5 + 3.6 * v, t, 0.013);
    this.skin.frequency.setTargetAtTime(4150 - 2840 * clamp01(e.regenKW / 156), t, 0.025);
  }
  override get voices() {
    return super.voices + 2;
  }
  override dispose() {
    super.dispose();
    for (const { source } of [this.burst, this.rough]) {
      source.stop();
      source.disconnect();
    }
  }
}
