import { Delay } from './delay';
import { Resonance } from '../../../src/audio/motor/combustion';

// The clip and liner radiate the paired impulse on different time scales.
export class Case extends Delay {
  private rattle;
  private cast;
  private low;
  private skirt = 0;
  private stroke = 1;
  constructor(rate: number) {
    super(rate);
    this.rattle = new Resonance(rate, 2434, 0.00207);
    this.cast = new Resonance(rate, 404, 0.00307);
    this.low = new Resonance(rate, 172, 0.0048);
  }
  protected override coupling(
    a: number,
    fire: number,
    charge: number,
    noise: number,
    speed: number,
  ) {
    if (fire) this.stroke = 0.84 + 0.19 * noise;
    const push = fire * (a < Math.PI ? 1 : -1) * this.stroke;
    const tension = this.low.ring(push) * 0.55 + this.cast.ring(push) * 0.55;
    const gear = this.rattle.ring(fire) * (0.128 + (0.067 * speed) / 8000);
    const effort =
      0.284 * Math.sin(a - 0.78) + 0.256 * Math.sin(3 * a - 0.41) + 0.144 * Math.sin(5 * a - 0.47);
    this.skirt +=
      (((0.21 * Math.sin(2 * a + 0.94) + tension + effort) * (1 + 0.155 * charge) - this.skirt) *
        7900) /
      this.rate;
    return this.skirt + gear;
  }
}
