import type { PitFront } from '../../../src/audio/gp-pits';
import type { DriveView } from '../../../src/shared/drive-view';

// Study the arcade as a single reverberant room. A short gated noise
// response follows the facade bearing without sweeping a delay line.
export class Arcade {
  readonly input;
  readonly wet;
  private readonly bearing;
  constructor(
    ctx: BaseAudioContext,
    out: AudioNode,
    private readonly scale: number,
  ) {
    this.input = ctx.createGain();
    this.input.connect(out);
    const impulse = ctx.createBuffer(1, 0.39 * ctx.sampleRate, ctx.sampleRate);
    const x = impulse.getChannelData(0);
    let seed = 87913;
    for (let i = 0; i < x.length; i++) {
      const t = i / ctx.sampleRate;
      seed = (Math.imul(seed, 1664525) + 1013904223) | 0;
      if (t < 0.094) continue;
      x[i] = ((Math.exp(-15 * (t - 0.094)) * seed) / 2147483648) * 0.052;
    }
    const response = ctx.createConvolver();
    response.normalize = false;
    response.buffer = impulse;
    const filter = ctx.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.value = 1220;
    filter.Q.value = 0.78;
    this.bearing = ctx.createStereoPanner();
    this.wet = ctx.createGain();
    this.wet.gain.value = 0;
    this.input
      .connect(filter)
      .connect(response)
      .connect(this.bearing)
      .connect(this.wet)
      .connect(out);
  }
  update(p: PitFront, t: number, view: DriveView) {
    this.bearing.pan.setTargetAtTime(p.pan * 0.71, t, 0.055);
    this.wet.gain.setTargetAtTime(
      this.scale * p.gain * (view === 'cockpit' ? 0.13 : 0.27),
      t,
      0.067,
    );
  }
  dispose() {
    this.input.disconnect();
    this.wet.disconnect();
  }
}
