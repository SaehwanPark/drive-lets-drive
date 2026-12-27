import type { PassTerrain } from '../../../src/audio/pass/terrain';

// Each ear receives a separate dispersed image of the passing car.
// Keep the projected azimuth in the direct sound and in the reflection.
export class Granite {
  readonly input;
  private readonly tone;
  private readonly body;
  private readonly paths;
  private readonly join;
  constructor(ctx: BaseAudioContext, out: AudioNode) {
    this.input = ctx.createGain();
    this.input.channelCountMode = 'explicit';
    this.input.channelCount = 2;
    this.tone = ctx.createBiquadFilter();
    this.tone.type = 'highshelf';
    this.tone.frequency.value = 1270;
    this.body = ctx.createBiquadFilter();
    this.body.type = 'peaking';
    this.body.Q.value = 0.86;
    this.input.connect(this.tone).connect(this.body).connect(out);
    const split = ctx.createChannelSplitter(2);
    this.join = ctx.createChannelMerger(2);
    const air = ctx.createBiquadFilter();
    air.type = 'highpass';
    air.frequency.value = 860;
    this.body.connect(air).connect(split);
    this.paths = [-1, 1].map((ear, i) => {
      const tap = ctx.createDelay(0.09);
      tap.delayTime.value = 0.031;
      const level = ctx.createGain();
      level.gain.value = 0;
      split.connect(tap, i).connect(level).connect(this.join, 0, i);
      return { ear, tap, level };
    });
    this.join.connect(out);
  }
  update(p: PassTerrain, t: number) {
    const cabin = p.view === 'cockpit',
      hood = p.view === 'hood';
    this.tone.gain.setTargetAtTime((cabin ? -9.4 : hood ? 3.6 : -1.45) - 2.4 * p.trees, t, 0.024);
    this.body.frequency.setTargetAtTime(cabin ? 260 : hood ? 1520 : 498, t, 0.029);
    this.body.gain.setTargetAtTime(cabin ? 3.2 : hood ? 2.8 : 1.65, t, 0.024);
    for (const { ear, tap, level } of this.paths) {
      const offset = ear * p.side;
      const path = 2 * p.range + 0.52 - 0.48 * offset;
      tap.delayTime.setTargetAtTime(path / 343, t, 0.04);
      level.gain.setTargetAtTime(
        (cabin ? 0.19 : 0.32) * (1 + offset * 0.49) * p.wall + 0.11 * p.trees,
        t,
        0.025,
      );
    }
  }
  dispose() {
    this.input.disconnect();
    this.join.disconnect();
    this.body.disconnect();
  }
}
