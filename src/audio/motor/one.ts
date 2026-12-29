import { clamp01 } from '../../shared/math';
import { rotor, air } from './electric';
import { camTeeth, gearCase, RearShift, v6Exhaust } from './spur-drive';
import { Recovery, type Flow, type Axle } from './recovery';

const pressure = v6Exhaust();
const cam = gearCase();

export class Manifold {
  private readonly shift = new RearShift();
  private readonly tappets;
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
    this.exhaust = rotor(ctx, this.throat, pressure.sine, pressure.cosine);
    this.crank = rotor(ctx, bay, cam);
    this.rasp = air(ctx, this.throat, noise, 0.381, 2.1);
    this.wash = air(ctx, bay, noise, 1.48, 1.03);
    // Gate broadband case rattle with the shaft, including when there
    // is no positive engine power reported at idle or on the overrun.
    this.tappets = ctx.createGain();
    this.tappets.gain.value = 0;
    this.crank.source.connect(this.tappets).connect(this.wash.level);
    this.flutter = air(ctx, this.exhaust.hz, noise, 1.96, 0.64);
    this.flutter.hz.value = 31;
    this.sources = [this.exhaust, this.crank, this.rasp, this.wash, this.flutter];
    this.axle = new Recovery(ctx, front, bay, noise);
  }
  update(
    h: Flow,
    e: Axle,
    rpm: number,
    boost: number,
    speed: number,
    ratio: number,
    t: number,
    gear = 0,
  ) {
    this.shift.update(gear, t);
    const { unload, blip } = this.shift;
    const load = Math.sqrt(clamp01(h.engineKW / 422));
    const assist = clamp01(h.crankKW / 120);
    const idle = clamp01((2610 - rpm) / 1360);
    const high = clamp01((rpm - 6280) / 4120);
    const cycle = (rpm / 120) * ratio;
    const open = 1 - 0.76 * unload;
    this.exhaust.hz.setTargetAtTime(cycle, t, 0.009);
    this.crank.hz.setTargetAtTime(cycle, t, 0.009);
    this.exhaust.level.setTargetAtTime(
      open * (0.108 + 0.207 * load + 0.115 * blip),
      t,
      unload ? 0.005 : 0.013,
    );
    this.crank.level.setTargetAtTime(
      0.043 + 0.038 * load + 0.039 * assist + 0.022 * idle + 0.035 * blip,
      t,
      0.012,
    );
    this.throat.gain.setTargetAtTime(0.8 + 3.2 * load + 0.84 * blip, t, 0.019);
    this.rasp.hz.setTargetAtTime(11.8 * cycle + 232 * ratio, t, 0.011);
    this.rasp.level.setTargetAtTime(open * (0.066 + 0.187 * load + 0.09 * blip), t, 0.012);
    this.wash.hz.setTargetAtTime(486 * ratio + 0.58 * camTeeth * cycle, t, 0.022);
    this.wash.level.setTargetAtTime(0.043 + 0.052 * load + 0.13 * blip + 0.042 * unload, t, 0.014);
    this.tappets.gain.setTargetAtTime(0.19 + 0.27 * idle + 0.094 * high + 0.1 * assist, t, 0.022);
    this.flutter.level.setTargetAtTime(9 + 12 * load + 11 * idle, t, 0.02);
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
    this.tappets.disconnect();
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
    gear = 0,
  ) {
    super.update(h, e, rpm, boost, speed, ratio, t, gear);
    const v = Math.sqrt(clamp01(h.engineKW / 422));
    this.burst.hz.setTargetAtTime((720 + rpm * 0.091) * ratio, t, 0.013);
    this.burst.level.setTargetAtTime(0.41 + 0.86 * v, t, 0.012);
    this.rough.level.setTargetAtTime(1.45 + 1.18 * clamp01((4120 - rpm) / 2810), t, 0.014);
    this.back.gain.setTargetAtTime(1.3 + 2.6 * v, t, 0.013);
    this.skin.frequency.setTargetAtTime(4660 - 2490 * clamp01(e.regenKW / 240), t, 0.025);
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
