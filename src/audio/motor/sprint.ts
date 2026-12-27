import { clamp01 } from '../../shared/math';
import { air, rotor } from './electric';
import type { Flow, Axle } from './recovery';

// This axle has no crank motor and no electrical compressor. Below the
// boost threshold the bearings still spin, but there is no traction tone.
export class FrontGenerator {
  private readonly shaft;
  private readonly current;
  private readonly pump;
  private readonly flow;
  private readonly ring;
  private readonly group;
  constructor(ctx: BaseAudioContext, front: AudioNode, bay: AudioNode, noise: AudioBuffer) {
    this.shaft = rotor(ctx, front, [0, 0.136, 0.219, 0.086, 1, 0.104, 0.171, 0, 0.213]);
    this.current = rotor(ctx, front, [0, 0.18, 1, 0, 0.48, 0.09, 0.16, 0.116, 0.39]);
    this.pump = air(ctx, front, noise, 0.12, 2.46);
    this.flow = air(ctx, bay, noise, 0.64, 1.31);
    this.ring = air(ctx, bay, noise, 0.51, 7.8);
    this.group = [this.shaft, this.current, this.pump, this.flow, this.ring];
  }
  update(h: Flow, e: Axle, boost: number, speed: number, ratio: number, t: number) {
    const rpm = Math.abs(e.motorRpm);
    const rate = (rpm / 60) * ratio;
    const motoring = Math.sqrt(clamp01(h.frontKW / 323.62));
    const regen = Math.sqrt(clamp01(e.regenKW / 360));
    const generator = clamp01(h.generatorKW / 50);
    const roll = clamp01((speed - 0.12) / 2.9);
    const spool = clamp01(boost * 0.86 + 0.14 * generator);
    this.shaft.hz.setTargetAtTime(rate, t, 0.011);
    this.current.hz.setTargetAtTime(rate, t, 0.011);
    this.shaft.level.setTargetAtTime(roll * (0.014 + 0.034 * motoring + 0.008 * regen), t, 0.016);
    this.current.level.setTargetAtTime(roll * 0.027 * regen, t, 0.014);
    this.pump.hz.setTargetAtTime(194 * ratio + rate * 1.14, t, 0.028);
    this.pump.level.setTargetAtTime(roll * (0.055 + 0.12 * regen + 0.034 * motoring), t, 0.026);
    this.ring.hz.setTargetAtTime((695 + 1380 * spool) * ratio, t, 0.064);
    this.ring.level.setTargetAtTime(0.044 * boost + 0.143 * generator, t, 0.048);
    this.flow.hz.setTargetAtTime((481 + 961 * spool) * ratio, t, 0.027);
    this.flow.level.setTargetAtTime(0.104 * spool + 0.096 * generator, t, 0.019);
  }
  get voices() {
    return this.group.length;
  }
  dispose() {
    for (const { source } of this.group) {
      source.stop();
      source.disconnect();
    }
  }
}

export class BankPair {
  private readonly rear;
  private readonly case;
  private readonly rush;
  private readonly collector;
  private readonly scatter;
  private readonly depth;
  private readonly axle;
  private readonly group;
  constructor(
    ctx: BaseAudioContext,
    front: AudioNode,
    bay: AudioNode,
    rear: AudioNode,
    noise: AudioBuffer,
  ) {
    const pressure = ctx.createGain();
    pressure.connect(rear);
    this.collector = ctx.createBiquadFilter();
    this.collector.type = 'peaking';
    this.collector.Q.value = 1.52;
    this.collector.connect(pressure);
    // Two firing events per turn with unequal paths to the collector.
    // The period is two crank turns so individual cylinders can differ.
    this.rear = rotor(
      ctx,
      this.collector,
      [
        0, 0.053, 0.443, 0.114, 1, 0.076, 0.217, 0.103, 0.458, 0.024, 0.158, 0.047, 0.289, 0, 0.084,
        0.024, 0.218, 0, 0.163, 0.03, 0.078, 0, 0.091, 0.013, 0.118,
      ],
    );
    this.case = rotor(
      ctx,
      bay,
      [
        0, 0.081, 0.29, 0.164, 1, 0.064, 0.22, 0.031, 0.49, 0.053, 0.307, 0.038, 0.196, 0.072,
        0.115, 0.023, 0.325,
      ],
    );
    this.rush = air(ctx, this.collector, noise, 1.895, 1.83);
    this.scatter = air(ctx, this.rear.hz, noise, 1.627, 0.87);
    this.scatter.hz.value = 33;
    this.depth = air(ctx, pressure.gain, noise, 2.477, 1.2);
    this.axle = new FrontGenerator(ctx, front, bay, noise);
    this.group = [this.rear, this.case, this.rush, this.scatter, this.depth];
  }
  update(h: Flow, e: Axle, rpm: number, boost: number, speed: number, ratio: number, t: number) {
    const load = Math.sqrt(clamp01(h.engineKW / 529.56));
    const hz = (rpm / 120) * ratio;
    this.rear.hz.setTargetAtTime(hz, t, 0.011);
    this.case.hz.setTargetAtTime(hz, t, 0.011);
    this.rear.level.setTargetAtTime(0.096 + load * 0.191, t, 0.009);
    this.case.level.setTargetAtTime(0.03 + load * 0.041, t, 0.013);
    this.rush.hz.setTargetAtTime(175 * ratio + 6.14 * hz, t, 0.018);
    this.rush.level.setTargetAtTime(0.048 + load * 0.213, t, 0.008);
    this.scatter.level.setTargetAtTime(14 + load * 11, t, 0.016);
    this.depth.hz.setTargetAtTime(105 * ratio + 2.3 * hz, t, 0.02);
    this.depth.level.setTargetAtTime(2.1 - 0.53 * load, t, 0.04);
    this.collector.frequency.setTargetAtTime(327 * ratio + hz * 0.22, t, 0.041);
    this.collector.gain.setTargetAtTime(1.1 + load * 3.1, t, 0.027);
    this.axle.update(h, e, boost, speed, ratio, t);
  }
  get voices() {
    return this.group.length + this.axle.voices;
  }
  dispose() {
    for (const { source } of this.group) {
      source.stop();
      source.disconnect();
    }
    this.axle.dispose();
  }
}

// Close the acoustic opening over the higher winding orders as the
// mechanical braking path takes the load.
export class Sprint extends BankPair {
  private readonly cover;
  private readonly tap;
  constructor(
    ctx: BaseAudioContext,
    front: AudioNode,
    bay: AudioNode,
    rear: AudioNode,
    noise: AudioBuffer,
  ) {
    const shutter = ctx.createBiquadFilter();
    shutter.type = 'lowpass';
    shutter.Q.value = -3.2;
    shutter.connect(front);
    super(ctx, shutter, bay, rear, noise);
    this.cover = shutter;
    this.tap = air(ctx, bay, noise, 1.12, 0.784);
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
    const charge = Math.sqrt(clamp01(e.regenKW / 360));
    this.cover.frequency.setTargetAtTime(4100 - charge * 3370, t, 0.013);
    this.tap.hz.setTargetAtTime(324 * ratio + speed * 5, t, 0.032);
    this.tap.level.setTargetAtTime(0.147 * charge, t, 0.021);
  }
  override get voices() {
    return super.voices + 1;
  }
  override dispose() {
    super.dispose();
    this.tap.source.stop();
    this.tap.source.disconnect();
  }
}
