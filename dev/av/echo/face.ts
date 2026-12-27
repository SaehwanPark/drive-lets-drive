import type { PassTerrain } from '../../../src/audio/pass/terrain';

// Single specular image path, distance varies with the lateral position.
export class Face {
  readonly input;
  private readonly delay;
  private readonly side;
  private readonly amount;
  private readonly filter;
  constructor(ctx: BaseAudioContext, out: AudioNode) {
    this.input = ctx.createGain();
    this.input.connect(out);
    this.delay = ctx.createDelay(0.08);
    this.delay.delayTime.value = 0.031;
    this.side = ctx.createStereoPanner();
    this.amount = ctx.createGain();
    this.amount.gain.value = 0;
    this.filter = ctx.createBiquadFilter();
    this.filter.type = 'lowpass';
    this.filter.Q.value = -2;
    this.input
      .connect(this.delay)
      .connect(this.filter)
      .connect(this.side)
      .connect(this.amount)
      .connect(out);
  }
  update(p: PassTerrain, t: number) {
    this.delay.delayTime.setTargetAtTime((2 * p.range + 0.48) / 343, t, 0.034);
    this.filter.frequency.setTargetAtTime(p.view === 'cockpit' ? 1740 : 5200, t, 0.022);
    this.side.pan.setTargetAtTime(0.87 * p.side, t, 0.016);
    const cabin = p.view === 'cockpit' ? 0.72 : 1;
    const wet = 0.57 * p.wall + 0.091 * p.trees;
    this.amount.gain.setTargetAtTime(cabin * wet, t, 0.028);
  }
  dispose() {
    this.input.disconnect();
    this.amount.disconnect();
  }
}
