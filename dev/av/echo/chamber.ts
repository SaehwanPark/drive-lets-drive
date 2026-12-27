import type { PassTerrain } from '../../../src/audio/pass/terrain';
import { SeededRng } from '../../../src/shared/math';

// A diffuse field of fast stone scatter and softer leaf noise.
function scatter(ctx: BaseAudioContext, span: number, seed: number) {
  const ir = ctx.createBuffer(2, Math.ceil(ctx.sampleRate * span), ctx.sampleRate);
  const rng = new SeededRng(seed);
  for (let c = 0; c < 2; c++) {
    const wave = ir.getChannelData(c);
    let sum = 0,
      state = 0;
    for (let i = Math.floor(0.017 * ctx.sampleRate); i < wave.length; i++) {
      const life = Math.exp((-5.9 * (i / ctx.sampleRate - 0.017)) / span);
      state += 0.41 * (rng.range(-1, 1) - state);
      wave[i] = state * life;
      sum += wave[i]! ** 2;
    }
    for (let i = 0; i < wave.length; i++) wave[i] = wave[i]! / Math.sqrt(sum);
  }
  const node = ctx.createConvolver();
  node.normalize = false;
  node.buffer = ir;
  return node;
}
export class Chamber {
  readonly input;
  private readonly low;
  private readonly far;
  private readonly woods;
  private readonly side;
  constructor(ctx: BaseAudioContext, out: AudioNode) {
    this.input = ctx.createGain();
    this.low = ctx.createBiquadFilter();
    this.low.type = 'lowpass';
    this.low.Q.value = -2;
    this.input.connect(this.low).connect(out);
    this.side = ctx.createStereoPanner();
    this.far = ctx.createGain();
    this.far.gain.value = 0;
    this.woods = ctx.createGain();
    this.woods.gain.value = 0;
    this.low
      .connect(scatter(ctx, 0.29, 319))
      .connect(this.side)
      .connect(this.far)
      .connect(out);
    this.low
      .connect(scatter(ctx, 0.132, 413))
      .connect(this.woods)
      .connect(out);
  }
  update(p: PassTerrain, t: number) {
    const cabin = p.view === 'cockpit';
    this.low.frequency.setTargetAtTime(cabin ? 1950 : p.view === 'hood' ? 12500 : 6050, t, 0.029);
    this.far.gain.setTargetAtTime((cabin ? 0.19 : 0.34) * p.wall, t, 0.064);
    this.woods.gain.setTargetAtTime(0.086 * p.trees, t, 0.076);
    this.side.pan.setTargetAtTime(0.74 * p.side, t, 0.056);
  }
  dispose() {
    this.input.disconnect();
    this.low.disconnect();
    this.far.disconnect();
    this.woods.disconnect();
  }
}
