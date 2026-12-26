// Direct pressure falls with distance. Loss through the cabin is applied
// separately to the two pickup positions.
export class Direct {
  readonly input;
  private readonly gain;
  private readonly pan;
  private readonly filter;
  constructor(ctx: BaseAudioContext, out: AudioNode) {
    const pan = ctx.createStereoPanner();
    const filter = ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.Q.value = -0.7;
    this.input = ctx.createGain();
    this.input.gain.value = 0;
    this.gain = this.input.gain;
    this.input.connect(filter).connect(pan).connect(out);
    this.pan = pan.pan;
    this.filter = filter.frequency;
  }
  move(x: number, z: number, volume: number, cabin: boolean, tail: boolean, now: number) {
    const d = Math.sqrt(x * x + z * z + 0.29);
    const loss = cabin ? (tail ? 0.41 : z > 0 ? 1.17 : 0.78) : 1;
    this.filter.setTargetAtTime(
      (cabin ? (tail ? 1240 : z > 0 ? 4720 : 2900) : 10400) / (1 + d * 0.014),
      now,
      0.032,
    );
    this.pan.setTargetAtTime(x / d, now, 0.012);
    this.gain.setTargetAtTime((volume * loss) / (d + 0.56), now, 0.022);
  }
  dispose() {
    this.input.disconnect();
  }
}
