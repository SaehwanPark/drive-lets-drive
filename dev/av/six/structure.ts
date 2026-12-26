// Cabin-floor vibration reaches both ears. Direction comes from the
// separate opening through the engine bulkhead and from the window.
export class Structure {
  readonly input;
  private readonly floor;
  private readonly pressure;
  private readonly pan;
  private readonly frequency;
  constructor(ctx: BaseAudioContext, out: AudioNode) {
    this.input = ctx.createGain();
    const floor = ctx.createGain();
    floor.gain.value = 0;
    const body = ctx.createBiquadFilter();
    body.type = 'lowpass';
    body.frequency.value = 275;
    body.Q.value = -2;
    this.input.connect(body).connect(floor).connect(out);
    const low = ctx.createBiquadFilter();
    low.type = 'lowpass';
    low.Q.value = -1;
    const gain = ctx.createGain();
    gain.gain.value = 0;
    const panner = ctx.createStereoPanner();
    this.input.connect(low).connect(gain).connect(panner).connect(out);
    this.pan = panner.pan;
    this.pressure = gain.gain;
    this.floor = floor.gain;
    this.frequency = low.frequency;
  }
  move(x: number, z: number, volume: number, cabin: boolean, tail: boolean, now: number) {
    const d = Math.sqrt(x * x + z * z + 0.29);
    const g = volume / (0.58 + d);
    this.pressure.setTargetAtTime(g * (cabin ? (tail ? 0.081 : 1.24) : 1), now, 0.019);
    this.floor.setTargetAtTime(cabin ? g * (tail ? 0.43 : 0.16) : 0, now, 0.029);
    this.pan.setTargetAtTime((x / d) * (cabin ? 0.79 : 1), now, 0.016);
    const opening = cabin ? (tail ? 1820 : z > 0 ? 5580 : 4520) : 11700;
    this.frequency.setTargetAtTime(opening / (1 + d * 0.019), now, 0.032);
  }
  dispose() {
    this.input.disconnect();
  }
}
