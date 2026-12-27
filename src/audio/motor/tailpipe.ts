import { Resonance } from './combustion';
import { Crossflow } from './crossflow';
import { Impeller } from './impeller';

// Exhaust flow exciting the shell. The last pressure pulse carries on
// through the silencer as fresh charge disappears on overrun.
class Tailpipe {
  private readonly box;
  private readonly cone;
  private readonly tip;
  private readonly dt;
  private seed = 277;
  private rush = 0;
  private wool = 0;
  private load = 0;
  private memory = 0;
  private next = 0;
  private light = 0;
  private roll = 0;
  engine = 0;
  exhaust = 0;
  constructor(
    rate: number,
    private readonly source: Crossflow | Impeller,
    private readonly flat: boolean,
  ) {
    this.dt = 1 / rate;
    this.box = new Resonance(rate, flat ? 143 : 227, 0.0061);
    this.cone = new Resonance(rate, flat ? 342 : 532, 0.0027);
    this.tip = new Resonance(rate, flat ? 755 : 1147, 0.00172);
  }
  sample(rpm: number, demand: number) {
    const dt = this.dt;
    this.seed = (Math.imul(214013, this.seed) + 2531011) | 0;
    const x = this.seed / 2147483648;
    this.load += dt * 131 * (demand - this.load);
    this.memory += dt * 8 * (this.load - this.memory);
    this.rush += dt * 7610 * (x - this.rush);
    this.wool += dt * 1760 * (this.rush - this.wool);
    this.next += (dt * rpm) / (this.flat ? 20 : 30);
    let pop = 0;
    if (this.next >= 1) {
      this.next--;
      this.light = 0.6 * this.light + 0.4 * x;
      pop = x * (0.15 + 0.4 * this.load);
      if (x > 0.55) pop += (this.memory - this.load) * 0.91;
    }
    this.roll += dt * 130 * (this.light - this.roll);
    const stream = (0.12 + this.load * 0.88) * (this.rush - this.wool);
    const grit =
      0.44 * this.box.ring(pop + 0.12 * stream) +
      0.38 * this.cone.ring(pop + 0.13 * stream) +
      0.32 * this.tip.ring(pop + 0.21 * stream);
    this.source.sample(rpm * (1 + 0.026 * this.roll), demand);
    this.engine = this.source.engine * (0.88 + 0.15 * this.roll) + 0.034 * stream;
    this.exhaust =
      0.42 *
      Math.tanh(
        (this.source.exhaust * (0.83 + 0.24 * this.roll) + 0.136 * grit + 0.15 * stream) / 0.42,
      );
  }
}
export class HatchFour extends Tailpipe {
  constructor(rate: number) {
    super(rate, new Crossflow(rate), false);
  }
}
export class AirSix extends Tailpipe {
  constructor(rate: number) {
    super(rate, new Impeller(rate), true);
  }
}
