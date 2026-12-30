import type { MotorSpec } from './spec';

const closed = { tailGain: 0.145, tailHz: 1130, behindHz: 6460, aheadHz: 4720 };
// The closed lightweight has bare carpet over the wheel tubs. More of
// the fan and crossover reach the driver than through an insulated seat.
type Housing = MotorSpec['id'] | 'one' | 'evo';
const partitions: Partial<Record<Housing, typeof closed>> = {
  // Thin rear bulkhead, a roof intake and a floor battery ahead of the seats.
  // Short, high pipes behind a sealed seat and an exposed transaxle.
  evo: { tailGain: 0.203, tailHz: 2110, behindHz: 6950, aheadHz: 5340 },
  one: { tailGain: 0.218, tailHz: 2430, behindHz: 7280, aheadHz: 5660 },
  ff_exec: { tailGain: 0.145, tailHz: 760, behindHz: 3150, aheadHz: 3150 },
  rr_targa: { tailGain: 0.37, tailHz: 3540, behindHz: 8250, aheadHz: 8250 },
  // Cage, thin glazing and an enclosed shelf above the turbo pair.
  gt2: { tailGain: 0.254, tailHz: 2480, behindHz: 7810, aheadHz: 6950 },
  // The shelf screens the central outlets, with the inlets just behind the cage.
  gt3: { tailGain: 0.26, tailHz: 2540, behindHz: 8340, aheadHz: 6950 },
  rr_classic: { tailGain: 0.214, tailHz: 2190, behindHz: 7330, aheadHz: 7330 },
};

// A closed bulkhead absorbs the tail while the driver's head remains
// within the near field of the block.
export class Partition {
  readonly input;
  private readonly pan;
  private readonly frequency;
  private readonly panel;
  constructor(ctx: BaseAudioContext, out: AudioNode, id?: Housing) {
    this.panel = (id && partitions[id]) || closed;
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
    const { tailGain, tailHz, behindHz, aheadHz } = this.panel;
    const loss = cabin ? (tail ? tailGain : z > 0 ? 1.36 : 1.21) : 1;
    const aperture = cabin ? d + 0.31 : d;
    // The camera cuts immediately. Ease the pressure at the window
    // before exposing the high end of the outlet behind the car.
    this.input.gain.setTargetAtTime((loss * volume) / (d + 0.5), now, 0.021 + bend * 0.032);
    this.pan.setTargetAtTime(x / aperture, now, 0.014);
    const freeField = directional
      ? (screened ? 5020 : 12400) * (1 - 0.54 * Math.max(0, z / d))
      : 12400;
    const cabinCutoff = tail ? tailHz : z > 0 ? behindHz : aheadHz;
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
