import type { PassTerrain } from './terrain';

// Separate the steady lateral pressure difference from the time of flight.
// A comb notch in the firing order cannot swap a stone wall to the other side.
export abstract class Stone {
  readonly input;
  private readonly tone;
  protected readonly body;
  private readonly left;
  private readonly right;
  private readonly join;
  protected readonly early;
  private readonly direction;
  protected readonly presence;
  private readonly scatter;
  constructor(
    ctx: BaseAudioContext,
    out: AudioNode,
    private readonly local = true,
  ) {
    this.input = ctx.createGain();
    this.input.channelCountMode = 'explicit';
    this.input.channelCount = 2;
    this.tone = ctx.createBiquadFilter();
    this.tone.type = 'highshelf';
    this.tone.frequency.value = 1270;
    this.body = ctx.createBiquadFilter();
    this.body.type = 'peaking';
    this.body.Q.value = 0.86;
    const split = ctx.createChannelSplitter(2);
    this.join = ctx.createChannelMerger(2);
    this.input.connect(this.tone).connect(this.body).connect(split);
    this.left = ctx.createGain();
    this.right = ctx.createGain();
    split.connect(this.left, 0).connect(this.join, 0, 0);
    split.connect(this.right, 1).connect(this.join, 0, 1);
    this.join.connect(out);

    // Only the reflected path is mono. Preserve block/tail separation and
    // a passing car's existing Doppler, direct pan and level.
    this.early = ctx.createDelay(0.09);
    this.early.channelCount = 1;
    this.early.channelCountMode = 'explicit';
    this.early.delayTime.value = 0.031;
    const air = ctx.createBiquadFilter();
    air.type = 'highpass';
    air.frequency.value = local ? 740 : 1560;
    air.Q.value = -2;
    this.scatter = ctx.createBiquadFilter();
    this.scatter.type = 'lowpass';
    this.scatter.Q.value = -3;
    this.direction = ctx.createStereoPanner();
    this.presence = ctx.createGain();
    this.presence.gain.value = 0;
    this.body
      .connect(air)
      .connect(this.early)
      .connect(this.scatter)
      .connect(this.direction)
      .connect(this.presence)
      .connect(out);
  }
  update(p: PassTerrain, t: number, bend = 0) {
    const cabin = p.view === 'cockpit',
      hood = p.view === 'hood';
    const treble = (cabin ? -9.4 : hood ? 3.6 : -1.45) - 2.4 * p.trees;
    const distanceLoss = cabin || hood ? 0 : 2.9 * bend;
    this.tone.gain.setTargetAtTime(treble - distanceLoss, t, 0.024 + 0.094 * bend);
    this.body.frequency.setTargetAtTime(cabin ? 260 : hood ? 1520 : 498, t, 0.029 + 0.026 * bend);
    this.body.gain.setTargetAtTime(cabin ? 3.2 : hood ? 2.8 : 1.65, t, 0.024);
    const reach = 0.82 + 0.18 * Math.min(1.4, 5.27 / p.range);
    const bias = this.local ? (cabin ? 0.158 : 0.187) * p.wall * p.side * reach : 0;
    this.left.gain.setTargetAtTime(1 - bias, t, 0.023);
    this.right.gain.setTargetAtTime(1 + bias, t, 0.023);
    this.scatter.frequency.setTargetAtTime(cabin ? 1860 : 5300 - 2350 * p.trees, t, 0.026);
    this.direction.pan.setTargetAtTime(0.91 * p.side * p.wall, t, 0.02);
    this.reflect(p, t);
  }
  protected abstract reflect(p: PassTerrain, t: number): void;
  dispose() {
    this.input.disconnect();
    this.join.disconnect();
    this.presence.disconnect();
  }
}

// The tree rows are independent taps. A fading wall must not pitch down
// into the trees as its reflection disappears.
export class Scatter extends Stone {
  private readonly rows;
  constructor(ctx: BaseAudioContext, out: AudioNode, local = true) {
    super(ctx, out, local);
    const sound = ctx.createBiquadFilter();
    sound.type = 'bandpass';
    sound.frequency.value = 1420;
    sound.Q.value = 0.85;
    this.body.connect(sound);
    this.rows = [-1, 1].map((sign) => {
      const delay = ctx.createDelay(0.09);
      const gain = ctx.createGain(),
        ear = ctx.createStereoPanner();
      delay.delayTime.value = 0.039;
      gain.gain.value = 0;
      delay.channelCountMode = 'explicit';
      delay.channelCount = 1;
      sound.connect(delay).connect(ear).connect(gain).connect(out);
      return { delay, gain, ear, sign };
    });
  }
  protected reflect(p: PassTerrain, t: number) {
    const reach = 0.82 + 0.18 * Math.min(1.4, 5.27 / p.stone);
    this.early.delayTime.setTargetAtTime((2 * p.stone) / 343, t, 0.038);
    this.presence.gain.setTargetAtTime(
      (p.view === 'cockpit' ? 0.23 : 0.39) * p.wall * reach,
      t,
      0.029,
    );
    for (let i = 0; i < this.rows.length; i++) {
      const row = this.rows[i]!;
      const range = row.sign < 0 ? p.leftRange : p.rightRange;
      row.delay.delayTime.setTargetAtTime((2 * range) / 343, t, 0.038);
      row.ear.pan.setTargetAtTime(0.72 * row.sign * p.orientation, t, 0.02);
      row.gain.gain.setTargetAtTime(((0.073 * p.trees + 0.21 * p.town) * 6.7) / range, t, 0.029);
    }
  }
  override dispose() {
    for (const { gain } of this.rows) gain.disconnect();
    super.dispose();
  }
}
