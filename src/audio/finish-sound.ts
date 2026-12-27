import type { Feedback } from '../shared/circuit/finish';
const tau = 2 * Math.PI;

function imprint(
  ctx: BaseAudioContext,
  out: AudioNode,
  tag: 'fabric' | 'catch' | 'brass' | 'ratchet',
) {
  const audio = ctx.createBuffer(
    2,
    Math.floor(ctx.sampleRate * (tag === 'brass' ? 0.71 : 0.43)),
    ctx.sampleRate,
  );
  const unit = 48000 / ctx.sampleRate;
  for (let ear = 0; ear < 2; ear++) {
    const channel = audio.getChannelData(ear);
    let seed = 291 + ear * 407,
      air = 0,
      low = 0,
      bass = 0;
    for (let i = 0; i < audio.length; i++) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      const t = i / ctx.sampleRate,
        n = seed / 2147483648 - 1;
      air += (n - air) * (0.31 * unit);
      low += (air - low) * (0.085 * unit);
      bass += (low - bass) * (0.019 * unit);
      const strike = Math.min(1, 860 * t);
      let value: number;
      if (tag === 'brass') {
        // Inharmonic modes of a thin stamped cup after a short metal click.
        const r = t * tau * (1 + 0.00072 * ear);
        value =
          strike *
          (0.12 * Math.sin(r * 1139) * Math.exp(-7 * t) +
            0.093 * Math.sin(r * 1723) * Math.exp(-10 * t) +
            0.052 * Math.sin(r * 3467) * Math.exp(-19 * t) +
            (0.34 * air + 0.32 * bass) * Math.exp(-49 * t));
      } else if (tag === 'fabric') {
        const progress = Math.min(1, t / 0.24);
        const pan = ear ? 0.46 + 0.54 * progress : 1 - 0.6 * progress;
        const gust = Math.exp(-88 * (t - 0.128) ** 2);
        const crease =
          Math.exp(-2200 * (t - 0.109) ** 2) + 0.71 * Math.exp(-1750 * (t - 0.174) ** 2);
        value =
          pan *
          Math.min(t * 28, 1) *
          (0.95 * gust * bass + 0.47 * crease * (air - low) + 0.47 * gust * low);
      } else if (tag === 'catch') {
        value =
          strike *
          (0.41 * Math.sin(tau * t * (72 + 225 * Math.exp(-50 * t))) * Math.exp(-17 * t) +
            0.15 * Math.sin(tau * t * 395) * Math.exp(-60 * t) +
            0.58 * low * Math.exp(-22 * t) +
            0.34 * n * Math.exp(-203 * t));
      } else {
        const r = Math.max(0, t - 0.031 - ear * 0.0013);
        value =
          strike *
          (0.25 * air * Math.exp(-133 * t) +
            0.34 * Math.sin(tau * 434 * t) * Math.exp(-102 * t) +
            0.25 * Math.sin(tau * 639 * r) * Math.exp(-132 * r) +
            (r > 0 ? 0.43 * low * Math.exp(-55 * r) : 0));
      }
      channel[i] = value * Math.min(1, (audio.length - i) / (0.024 * ctx.sampleRate));
    }
  }
  const response = ctx.createConvolver();
  response.normalize = false;
  response.buffer = audio;
  const trigger = ctx.createConstantSource();
  trigger.offset.value = 0;
  trigger.connect(response).connect(out);
  trigger.start();
  return trigger.offset;
}
function hit(input: AudioParam, at: number, strength: number, dt: number) {
  input.setValueAtTime(strength, at);
  input.setValueAtTime(0, at + dt);
}

export class FinishSound {
  private readonly fabric;
  private readonly catch;
  private readonly cup;
  private readonly latch;
  private readonly bus;
  private handoff: AudioScheduledSourceNode | undefined;
  private readonly dt;
  private awardedAt = -1;
  constructor(
    private readonly ctx: BaseAudioContext,
    output: AudioNode,
  ) {
    const bus = ctx.createGain();
    this.bus = bus;
    bus.connect(output);
    this.dt = 1 / ctx.sampleRate;
    this.fabric = imprint(ctx, bus, 'fabric');
    this.catch = imprint(ctx, bus, 'catch');
    this.cup = imprint(ctx, bus, 'brass');
    this.latch = imprint(ctx, bus, 'ratchet');
  }
  volume(value: number) {
    this.bus.gain.setTargetAtTime(value, this.ctx.currentTime, 0.006);
  }
  clear() {
    const now = this.ctx.currentTime;
    this.handoff?.stop(now);
    this.handoff = undefined;
    for (const p of [this.fabric, this.catch, this.cup, this.latch])
      p.cancelScheduledValues(now).setValueAtTime(0, now);
    this.awardedAt = -1;
    this.bus.gain.cancelScheduledValues(now);
    this.volume(0);
  }
  play(kind: Feedback, level: number, start = this.ctx.currentTime) {
    const t = start + 0.009,
      dt = this.dt;
    this.bus.gain.setTargetAtTime(level, t, 0.003);
    if (kind === 'handoff') {
      this.handoff = handoffSound(this.ctx, this.bus, t);
      return;
    }
    if (kind === 'award') {
      hit(this.cup, Math.max(t, this.awardedAt), 0.94, dt);
      return;
    }
    if (kind === 'pass') {
      hit(this.fabric, t, 0.81, dt);
      hit(this.latch, t + 0.089, 0.54, dt);
      return;
    }
    this.awardedAt = t + 0.223;
    if (kind === 'win' || kind === 'finish') {
      hit(this.fabric, t, kind === 'win' ? 1.08 : 0.76, dt);
      hit(this.catch, t + 0.108, 0.81, dt);
      if (kind === 'win') hit(this.latch, t + 0.164, 0.88, dt);
    } else if (kind === 'tie') {
      hit(this.latch, t, 0.86, dt);
      hit(this.latch, t + 0.12, 0.86, dt);
    } else {
      hit(this.catch, t, 0.89, dt);
      hit(this.latch, t + 0.031, kind === 'fault' ? 0.76 : 0.32, dt);
      if (kind === 'fault') hit(this.catch, t + 0.1, 0.46, dt);
    }
  }
}

function handoffSound(ctx: BaseAudioContext, bus: AudioNode, t: number) {
  // One rising pulse, centred so it cannot be mistaken for a side warning.
  const pulse = ctx.createOscillator();
  const envelope = ctx.createGain();
  pulse.frequency.setValueAtTime(720, t).exponentialRampToValueAtTime(1460, t + 0.086);
  envelope.gain
    .setValueAtTime(0, t)
    .linearRampToValueAtTime(0.27, t + 0.006)
    .exponentialRampToValueAtTime(0.1, t + 0.075)
    .exponentialRampToValueAtTime(0.0001, t + 0.16);
  pulse.connect(envelope).connect(bus);
  pulse.start(t);
  pulse.stop(t + 0.16);
  return pulse;
}
