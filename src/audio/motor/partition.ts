// A closed bulkhead absorbs the tail while the driver's head remains
// within the near field of the block.
export class Partition {
  readonly input;
  private readonly pan;
  private readonly frequency;
  constructor(
    ctx: BaseAudioContext,
    out: AudioNode,
    private readonly boot = false,
    private readonly open = false,
  ) {
    this.input = ctx.createGain();
    this.input.gain.value = 0;
    const low = ctx.createBiquadFilter();
    low.type = 'lowpass';
    low.Q.value = -1;
    const stereo = ctx.createStereoPanner();
    this.input.connect(low).connect(stereo).connect(out);
    this.pan = stereo.pan;
    this.frequency = low.frequency;
  }
  move(
    x: number,
    z: number,
    volume: number,
    cabin: boolean,
    tail: boolean,
    now: number,
    directional = false,
    screened = false,
    bend = 0,
  ) {
    const d = Math.sqrt(x * x + z * z + 0.41);
    // With the roof stowed, more of the short exhaust path reaches
    // the listener over the glass, including the trailing edge on lift.
    const loss = cabin ? (tail ? (this.open ? 0.37 : 0.145) : z > 0 ? 1.36 : 1.21) : 1;
    const aperture = cabin ? d + 0.31 : d;
    // The camera cuts immediately. Ease the pressure at the window
    // before exposing the high end of the outlet behind the car.
    this.input.gain.setTargetAtTime((loss * volume) / (d + 0.5), now, 0.021 + bend * 0.032);
    this.pan.setTargetAtTime(x / aperture, now, 0.014);
    const freeField = directional
      ? (screened ? 5020 : 12400) * (1 - 0.54 * Math.max(0, z / d))
      : 12400;
    const cabinCutoff = this.open
      ? tail
        ? 3540
        : 8250
      : this.boot
        ? tail
          ? 760
          : 3150
        : tail
          ? 1130
          : z > 0
            ? 6460
            : 4720;
    this.frequency.setTargetAtTime(
      (cabin ? cabinCutoff : freeField) / (1 + d * 0.017),
      now,
      0.026 + bend * (tail ? 0.082 : 0.055),
    );
  }
  dispose() {
    this.input.disconnect();
  }
}
