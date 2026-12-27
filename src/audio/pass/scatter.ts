import type { PassTerrain } from './terrain';

// Separate the steady lateral pressure difference from the time of flight.
// A comb notch in the firing order cannot swap a stone wall to the other side.
export class Scatter {
  readonly input;
  private readonly tone;
  private readonly body;
  private readonly left;
  private readonly right;
  private readonly join;
  private readonly early;
  private readonly direction;
  private readonly presence;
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
  update(p: PassTerrain, t: number) {
    const cabin = p.view === 'cockpit',
      hood = p.view === 'hood';
    this.tone.gain.setTargetAtTime((cabin ? -9.4 : hood ? 3.6 : -1.45) - 2.4 * p.trees, t, 0.024);
    this.body.frequency.setTargetAtTime(cabin ? 260 : hood ? 1520 : 498, t, 0.029);
    this.body.gain.setTargetAtTime(cabin ? 3.2 : hood ? 2.8 : 1.65, t, 0.024);
    const reach = 0.82 + 0.18 * Math.min(1.4, 5.27 / p.range);
    const bias = this.local ? (cabin ? 0.158 : 0.187) * p.wall * p.side * reach : 0;
    this.left.gain.setTargetAtTime(1 - bias, t, 0.023);
    this.right.gain.setTargetAtTime(1 + bias, t, 0.023);
    this.scatter.frequency.setTargetAtTime(cabin ? 1860 : 5300 - 2350 * p.trees, t, 0.026);
    this.early.delayTime.setTargetAtTime((2 * p.range) / 343, t, 0.038);
    this.direction.pan.setTargetAtTime(0.91 * p.side, t, 0.02);
    const level = (cabin ? 0.23 : 0.39) * p.wall * reach + 0.098 * p.trees;
    this.presence.gain.setTargetAtTime(level, t, 0.029);
  }
  dispose() {
    this.input.disconnect();
    this.join.disconnect();
    this.presence.disconnect();
  }
}
