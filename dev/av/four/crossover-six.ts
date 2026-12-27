import { RearSix } from '../../../src/audio/motor/rear-six';
import { Resonance } from '../../../src/audio/motor/combustion';

// Compare the bulkhead and the crossover of the two three-cylinder outlets.
export class CrossoverSix extends RearSix {
  private readonly left;
  private readonly right;
  private bulkhead = 0;
  private lip = 0;
  private fan = 0;
  constructor(rate: number, turbo: boolean) {
    super(rate, turbo);
    this.left = new Resonance(rate, turbo ? 242 : 532, 0.0032);
    this.right = new Resonance(rate, turbo ? 267 : 561, 0.0029);
  }
  protected override tract(push: number, inlet: number, hiss: number) {
    const odd = Math.floor(this.event) % 2;
    const u = this.left.ring(odd ? push : inlet * 0.16);
    const v = this.right.ring(odd ? inlet * 0.16 : push);
    const gain = 0.32 + 0.68 * this.air;
    this.bulkhead +=
      this.inv *
      (this.turbo ? 4380 : 9070) *
      (this.engine + 0.048 * gain * (u + v) - this.bulkhead);
    this.lip += this.inv * 5210 * (this.exhaust - this.lip);
    this.fan += this.inv * 3200 * (hiss - this.fan);
    this.engine =
      0.87 * this.bulkhead + (this.turbo ? 0.038 * this.bleed : 0.053 * gain) * (hiss - this.fan);
    this.exhaust = this.turbo
      ? this.lip + gain * 0.015 * (u - v)
      : this.exhaust + 0.038 * gain * Math.tanh((u + v) * 2.37) + 0.36 * (this.exhaust - this.lip);
  }
}
