import { Banks } from './banks';
import type { StreetEngine } from '../../../src/shared/street-engines';

// Alternate treatment: let the ends of a branch reflect out of phase.
export class Pressure {
  private readonly base;
  private readonly forward;
  private readonly backward;
  private readonly rear;
  private at = 0;
  private speed = 0;
  private pressure = 0;
  private noise = 0;
  private seed = 37;
  engine = 0;
  exhaust = 0;
  constructor(
    private readonly rate: number,
    spec: StreetEngine,
  ) {
    this.base = new Banks(rate, spec);
    this.rear = spec.cylinders === 6;
    const n = Math.round(rate * (this.rear ? 0.00186 : 0.00445));
    this.forward = new Float32Array(n);
    this.backward = new Float32Array(n);
  }
  sample(rpm: number, load: number, boost: number, relief: number) {
    const v = this.base;
    v.sample(rpm, load, boost, relief);
    this.seed = (Math.imul(1664525, this.seed) + 1013904223) | 0;
    const gas = this.seed / 2147483648;
    const out = this.forward[this.at]!;
    const back = this.backward[this.at]!;
    this.noise += ((gas - this.noise) * 4334) / this.rate;
    this.speed += ((out - this.speed) * 16540) / this.rate;
    this.pressure += ((back - this.pressure) * 10865) / this.rate;
    this.forward[this.at] = v.exhaust + 0.42 * this.pressure + 0.182 * this.noise * (load + 0.25);
    this.backward[this.at] = -0.68 * this.speed;
    if (++this.at === this.forward.length) this.at = 0;
    this.engine = 0.86 * v.engine + 0.473 * this.pressure + 0.086 * relief * (gas - this.noise);
    this.exhaust = v.exhaust + 0.704 * this.speed;
  }
}
