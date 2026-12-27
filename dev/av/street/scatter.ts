import { Resonance } from '../../../src/audio/motor/combustion';
import type { StreetEngine } from '../../../src/shared/street-engines';

// Follow the two pulse trains to a common outlet. A separate shorter
// return reaches the inlet after reflection from the cabin partition.
export class Scatter {
  private readonly damp;
  private readonly rasp;
  private readonly pop;
  private readonly returnPath;
  private readonly flat;
  private cursor = 0;
  private speed = 880;
  private crank = 0;
  private boost = 0;
  private foot = 0;
  private seed = 41;
  private body = 0;
  private wash = 0;
  private leak = 0;
  private bp = 0;
  private bore = 0;
  private dc = 0;
  private valve = 0;
  engine = 0;
  exhaust = 0;
  constructor(
    private readonly rate: number,
    spec: StreetEngine,
  ) {
    this.flat = spec.cylinders === 6;
    this.damp = new Resonance(rate, this.flat ? 196 : 151, 0.006);
    this.rasp = new Resonance(rate, this.flat ? 843 : 602, 0.002);
    this.pop = new Resonance(rate, this.flat ? 2318 : 1702, 0.00096);
    this.returnPath = new Float32Array(Math.round(rate * (this.flat ? 0.00262 : 0.00436)));
  }
  sample(rpm: number, load: number, charge: number, relief: number) {
    const dt = 1 / this.rate;
    this.speed += (rpm - this.speed) * dt * 170;
    this.foot += (load - this.foot) * dt * 83;
    this.boost += (charge - this.boost) * dt * 34;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const gas = this.seed / 2147483648;
    const old = this.crank;
    this.crank = (old + (this.speed * (this.flat ? 3 : 2) * dt) / 60) % 2;
    const impact =
      Math.floor(this.crank) !== Math.floor(old)
        ? (this.crank < 1 ? 1 : 0.64) * (1 + 0.095 * gas)
        : 0;
    this.valve += impact - this.valve * dt * (this.flat ? 2430 : 1950);
    const early = this.returnPath[this.cursor]!;
    this.returnPath[this.cursor] = this.valve - 0.296 * early;
    if (++this.cursor === this.returnPath.length) this.cursor = 0;
    const lift = 0.3 + 0.64 * this.foot + 0.152 * this.boost;
    this.body += dt * 435 * (this.valve - this.body);
    const tail = this.damp.ring(impact) * 0.419 + this.valve - this.body + 0.57 * early;
    this.bp += dt * 7620 * (tail * lift - this.bp);
    this.dc += dt * 117 * (this.bp - this.dc);
    this.exhaust = 0.233 * Math.tanh(2.43 * (this.bp - this.dc));
    this.wash += dt * 13370 * (gas - this.wash);
    this.leak += dt * 2070 * (this.wash - this.leak);
    this.bore += dt * 173 * (this.valve + early - this.bore);
    const wind =
      (this.wash - this.leak) * (0.06 + 0.253 * this.valve + 0.136 * this.boost + 0.66 * relief);
    const near =
      this.valve + early - this.bore + 0.18 * this.pop.ring(impact) + 0.33 * this.rasp.ring(impact);
    this.engine = 0.216 * Math.tanh(1.85 * (lift * near + wind));
  }
}
