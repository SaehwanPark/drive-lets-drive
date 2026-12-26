// Keep the direct path while letting the first reflection arrive on the
// opposite side. The short cabin and road returns have distinct damping.
export class Reflected {
  readonly input;
  private readonly arrival;
  private readonly pan;
  private readonly mirror;
  private readonly filter;
  private readonly reflected;
  private readonly distance;
  private set = false;
  constructor(ctx: BaseAudioContext, out: AudioNode) {
    this.input = ctx.createGain();
    this.input.gain.value = 0;
    const time = ctx.createDelay(0.3),
      direct = ctx.createStereoPanner();
    const low = ctx.createBiquadFilter();
    low.type = 'lowpass';
    low.Q.value = -0.4;
    this.input.connect(time).connect(low).connect(direct).connect(out);
    const echo = ctx.createDelay(0.06);
    const returnGain = ctx.createGain();
    const glass = ctx.createBiquadFilter();
    glass.type = 'lowpass';
    glass.frequency.value = 2240;
    const mirror = ctx.createStereoPanner();
    low.connect(echo).connect(glass).connect(returnGain).connect(mirror).connect(out);
    this.arrival = time.delayTime;
    this.distance = echo.delayTime;
    this.pan = direct.pan;
    this.mirror = mirror.pan;
    this.filter = low.frequency;
    this.reflected = returnGain.gain;
  }
  move(x: number, z: number, volume: number, cabin: boolean, tail: boolean, now: number) {
    const d = Math.sqrt(x * x + z * z + 0.31);
    const loss = cabin ? (tail ? 0.44 : z > 0 ? 1.18 : 0.8) : 0.96;
    const side = x / d;
    const path = Math.min(0.29, d / 343);
    const bounce = cabin ? (z > 0 ? 0.0041 : 0.0067) : 0.014;
    if (this.set) {
      this.arrival.setTargetAtTime(path, now, 0.061);
      this.distance.setTargetAtTime(bounce, now, 0.046);
    } else {
      this.arrival.setValueAtTime(path, now);
      this.distance.setValueAtTime(bounce, now);
      this.set = true;
    }
    this.input.gain.setTargetAtTime((volume * loss) / (0.61 + d), now, 0.023);
    this.pan.setTargetAtTime(side, now, 0.016);
    this.mirror.setTargetAtTime(-0.74 * side, now, 0.016);
    this.filter.setTargetAtTime(
      (cabin ? (tail ? 1520 : z > 0 ? 4950 : 3110) : 12000) / (1 + 0.023 * d),
      now,
      0.023,
    );
    this.reflected.setTargetAtTime(cabin ? 0.37 : 0.16, now, 0.019);
  }
  dispose() {
    this.input.disconnect();
  }
}
