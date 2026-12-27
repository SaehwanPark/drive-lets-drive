import type { VehicleSnapshot } from '../shared/types';
import type { NpcRenderBuffer } from '../shared/phase2-types';
import { StreetPosition, type CitySpace } from './city-acoustics';

// Keep the dry channel and its wall returns under the same user fader.
export class WindowReturn {
  readonly inlet;
  readonly wet;
  private readonly taps;
  private readonly ceiling;
  constructor(
    ctx: BaseAudioContext,
    out: AudioNode,
    private readonly amount: number,
  ) {
    this.inlet = ctx.createGain();
    this.inlet.connect(out);
    this.wet = ctx.createGain();
    this.wet.connect(out);
    const cut = ctx.createBiquadFilter();
    cut.type = 'highpass';
    cut.frequency.value = 189;
    this.inlet.connect(cut);
    // Early return from the underside of the steelwork. A separate
    // path from the side walls keeps the roof overhead on both approaches.
    const steel = ctx.createBiquadFilter(),
      over = ctx.createDelay(0.1);
    steel.type = 'peaking';
    steel.frequency.value = 937;
    steel.Q.value = 1.31;
    steel.gain.value = 3.8;
    over.delayTime.value = (2 * 6.65) / 343;
    this.ceiling = ctx.createGain();
    this.ceiling.gain.value = 0;
    cut.connect(steel).connect(over).connect(this.ceiling).connect(this.wet);
    this.taps = [0, 1].map(() => {
      const tone = ctx.createBiquadFilter(),
        path = ctx.createDelay(0.27),
        wall = ctx.createGain(),
        pan = ctx.createStereoPanner();
      tone.type = 'lowpass';
      tone.frequency.value = 2700;
      path.delayTime.value = 0.117;
      wall.gain.value = 0;
      cut.connect(tone).connect(path).connect(wall).connect(pan).connect(this.wet);
      return { tone, path, wall, pan };
    });
  }
  update(p: StreetPosition, t: number) {
    this.ceiling.gain.setTargetAtTime(p.deck * this.amount * (0.74 + 0.53 * p.rib), t, 0.032);
    for (let i = 0; i < 2; i++) {
      const tap = this.taps[i]!,
        range = p.range[i]!;
      tap.wall.gain.setTargetAtTime(p.level[i]! * this.amount, t, 0.082);
      if (!p.level[i]) continue;
      tap.path.delayTime.setTargetAtTime((2 * range) / 343, t, 0.138);
      tap.pan.pan.setTargetAtTime(0.82 * p.side[i]!, t, 0.055);
      tap.tone.frequency.setTargetAtTime(4700 - range * 91, t, 0.14);
    }
  }
  silence(t: number) {
    this.ceiling.gain.setTargetAtTime(0, t, 0.008);
    for (const tap of this.taps) tap.wall.gain.setTargetAtTime(0, t, 0.013);
  }
  dispose() {
    this.inlet.disconnect();
    this.wet.disconnect();
  }
}

function texture(ctx: BaseAudioContext, source: AudioNode, out: AudioNode, hz: number, q: number) {
  const cut = ctx.createBiquadFilter(),
    gain = ctx.createGain(),
    pan = ctx.createStereoPanner();
  cut.type = 'bandpass';
  cut.frequency.value = hz;
  cut.Q.value = q;
  gain.gain.value = 0;
  source.connect(cut).connect(gain).connect(pan).connect(out);
  return { level: gain.gain, hz: cut.frequency, pan: pan.pan };
}

export class StreetSound {
  readonly position = new StreetPosition();
  readonly noise;
  readonly engine;
  readonly traffic;
  private readonly relay;
  private readonly wake;
  private active = false;
  constructor(ctx: BaseAudioContext, motor: AudioNode, others: AudioNode) {
    this.engine = new WindowReturn(ctx, motor, 0.22);
    this.traffic = new WindowReturn(ctx, others, 0.34);
    // The existing stereo traffic bed also excites tyres and switch contacts.
    this.noise = ctx.createGain();
    this.noise.channelCount = 1;
    this.noise.channelCountMode = 'explicit';
    this.relay = texture(ctx, this.noise, others, 1462, 1.12);
    this.wake = texture(ctx, this.noise, this.traffic.inlet, 920, 0.59);
  }
  update(
    v: Readonly<VehicleSnapshot>,
    t: number,
    space?: CitySpace,
    cars?: Readonly<NpcRenderBuffer>,
    back = false,
  ) {
    if (!space) {
      if (this.active) this.silence(t);
      return;
    }
    this.active = true;
    const p = this.position;
    p.follow(space, v, cars, back);
    this.engine.update(p, t);
    this.traffic.update(p, t);
    this.wake.level.setTargetAtTime(p.pass * 0.247, t, 0.048);
    if (p.pass) {
      this.wake.pan.setTargetAtTime(0.93 * p.pan, t, 0.031);
      this.wake.hz.setTargetAtTime(430 + Math.min(970, p.speed * 36), t, 0.065);
    }
    if (p.click) {
      this.relay.pan.setValueAtTime(p.switchSide * 0.81, t);
      this.relay.level.setTargetAtTime(0.184 * p.click, t, 0.001);
      this.relay.level.setTargetAtTime(0, t + 0.006, 0.012);
    }
  }
  silence(t: number) {
    this.active = false;
    this.position.reset();
    this.engine.silence(t);
    this.traffic.silence(t);
    this.relay.level.cancelScheduledValues(t);
    this.relay.level.setTargetAtTime(0, t, 0.004);
    this.wake.level.setTargetAtTime(0, t, 0.011);
  }
  dispose() {
    this.engine.dispose();
    this.traffic.dispose();
    this.noise.disconnect();
  }
}
