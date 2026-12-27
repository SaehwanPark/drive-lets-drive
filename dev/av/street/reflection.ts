import type { StreetEngine } from '../../../src/shared/street-engines';
import { Resonance } from '../../../src/audio/motor/combustion';

// Treat the back box as a pair of unequal return paths.
class ReturnPipe {
  private path;
  private offset = 0;
  private filter = 0;
  constructor(rate: number, hz: number) {
    this.path = new Float32Array(Math.round(rate / hz));
  }
  step(x: number, decay: number) {
    this.filter += 0.21 * (this.path[this.offset]! - this.filter);
    this.path[this.offset] = x + this.filter * decay;
    this.offset = (this.offset + 1) % this.path.length;
    return this.filter;
  }
}

export class Reflection {
  private short;
  private long;
  private resonator;
  private rate;
  private six;
  private phase = 0;
  private turbine = 0;
  private thrust = 0;
  private air = 0;
  private speed = 850;
  private spool = 0;
  private seed = 71123;
  private relief = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number, spec: Pick<StreetEngine, 'cylinders'>) {
    const six = (this.six = spec.cylinders === 6);
    this.short = new ReturnPipe(rate, six ? 344 : 419);
    this.long = new ReturnPipe(rate, six ? 125 : 168);
    this.resonator = new Resonance(rate, six ? 737 : 1020, 0.00173);
    this.rate = rate;
  }
  sample(target: number, load: number, charge: number, relief: number) {
    const dt = 1 / this.rate;
    this.speed += (target - this.speed) * 166 * dt;
    this.thrust += (load - this.thrust) * 154 * dt;
    this.relief += (relief - this.relief) * 120 * dt;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const noise = this.seed / 2147483648;
    this.air += (noise - this.air) * dt * 10340;
    const second = this.six ? Math.max(0, Math.min(1, (this.speed - 3400) / 880)) * charge : 0;
    this.spool += (second - this.spool) * dt * 9;
    this.turbine =
      (this.turbine + dt * (834 + this.speed * 0.15 + charge * 565 - this.spool * 326)) % 1;
    const n = this.six ? 6 : 4;
    const prior = this.phase;
    this.phase = (this.phase + (dt * this.speed) / 120) % 1;
    const push = Math.floor(this.phase * n) !== Math.floor(prior * n);
    const c = this.phase * Math.PI * 2 * n;
    const opening = 0.29 + 0.67 * this.thrust;
    const flick = this.resonator.ring((push ? opening : 0) + this.air * 0.078 * this.thrust);
    const main = Math.sin(c + 0.27) + 0.23 * Math.sin(c * 2 - 0.63) + 0.142 * Math.sin(c * 0.5);
    const raw =
      (main + 0.187 * Math.sin(c * 3) + 0.09 * Math.sin(c * 4 + 0.113)) * opening + 0.32 * this.air;
    const drum = this.long.step(raw, 0.39);
    const echo = this.short.step(raw - 0.32 * drum, 0.31 + 0.14 * this.spool);
    this.exhaust = 0.238 * Math.tanh(0.88 * raw + 0.27 * drum - 0.32 * echo);
    this.engine =
      0.22 *
      Math.tanh(
        0.38 * flick +
          0.58 * main * opening +
          this.air * (0.45 * charge + 1.69 * this.relief) +
          charge * 0.109 * Math.sin(2 * Math.PI * this.turbine) +
          this.spool * 0.155 * Math.sin(c * 2 + 0.95),
      );
  }
}
