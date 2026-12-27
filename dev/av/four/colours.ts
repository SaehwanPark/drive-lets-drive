import { Poppet } from '../../../src/audio/motor/six-intake';
import { Titanium } from '../../../src/audio/motor/titanium';

function voice(rate: number, turbo: boolean) {
  return turbo ? new Titanium(rate, true) : new Poppet(rate, false);
}

// Treat the shells as two non-linear microphones with different
// mechanical cutoffs. No speed modulation or pressure injection.
export class Shells {
  private readonly dry;
  private seed = 431;
  private plate = 0;
  private mid = 0;
  private low = 0;
  private metal = 0;
  private flow = 0;
  private readonly dt;
  engine = 0;
  exhaust = 0;
  constructor(rate: number, turbo: boolean) {
    this.dt = 1 / rate;
    this.dry = voice(rate, turbo);
  }
  sample(rpm: number, load: number, charge: number, release: number) {
    this.dry.sample(rpm, load, charge, release);
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const grain = this.seed / 2147483648;
    this.mid += this.dt * 4500 * (grain - this.mid);
    this.low += this.dt * 740 * (this.mid - this.low);
    this.flow += this.dt * 84 * (load - this.flow);
    const t = this.dry.exhaust;
    this.plate += this.dt * 6410 * (t - this.plate);
    this.metal += this.dt * 11500 * (this.dry.engine - this.metal);
    const shake = 0.1 + Math.abs(t);
    this.engine = 0.28 * Math.tanh(this.metal * 3.9 + 0.2 * this.flow * this.mid);
    this.exhaust =
      0.37 * Math.tanh(2.8 * (t + 0.79 * (t - this.plate) + shake * (this.mid - this.low)));
  }
}
