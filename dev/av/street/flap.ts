import type { StreetEngine } from '../../../src/shared/street-engines';
import { Opposing } from './original';
import { Resonance } from '../../../src/audio/motor/combustion';

// Short bursts at the valve event, opposing cones in the silencer.
export class Flap {
  private readonly base;
  private readonly six;
  private readonly left;
  private readonly right;
  private cycle = 0;
  private seed = 43;
  private level = 0;
  private low = 0;
  engine = 0;
  exhaust = 0;
  constructor(
    private readonly rate: number,
    spec: StreetEngine,
  ) {
    this.base = new Opposing(rate, spec);
    this.six = spec.cylinders === 6;
    this.left = new Resonance(rate, this.six ? 985 : 761, 0.00229);
    this.right = new Resonance(rate, this.six ? 1622 : 1487, 0.00174);
  }
  sample(rpm: number, load: number, boost: number, relief: number) {
    this.base.sample(rpm, load, boost, relief);
    const old = this.cycle;
    this.cycle = (old + (rpm * (this.six ? 3 : 2)) / this.rate / 60) % 2;
    this.seed = (Math.imul(this.seed, 1103515245) + 12345) | 0;
    const gas = this.seed / 2147483648;
    this.low += ((gas - this.low) * 4380) / this.rate;
    const impact = Math.floor(old) !== Math.floor(this.cycle);
    this.level += ((load - this.level) * 94) / this.rate;
    const drive = (this.level + 0.39) * (0.56 + 0.17 * gas);
    const call = this.left.ring(impact && old < 1 ? drive : 0);
    const reply = this.right.ring(impact && old > 1 ? drive : 0);
    this.engine =
      0.84 * this.base.engine + 0.11 * (call + reply) + 0.033 * drive * (gas - this.low);
    this.exhaust = 0.87 * this.base.exhaust + 0.127 * call - 0.059 * reply;
  }
}
