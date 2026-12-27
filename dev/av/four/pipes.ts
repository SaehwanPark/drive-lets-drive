import { Resonance } from '../../../src/audio/motor/combustion';

// Two adjacent pulses on the short bank, then two on the long bank.
// This study sends only the remote bank through a length of extra pipe.
export class Pipes {
  private crank = 0;
  private remote = 0;
  private readonly bank;
  private readonly chamber;
  private readonly top;
  private readonly manifold;
  private readonly filter;
  private tone = 0;
  private seed = 13;
  private turbo = 0;
  private lift = 0;
  private fuel = 0;
  private hiss = 0;
  private mean = 0;
  exhaust = 0;
  engine = 0;
  constructor(private readonly rate: number) {
    this.bank = new Float32Array(Math.round(rate * 0.00156));
    this.chamber = new Resonance(rate, 96, 0.0093);
    this.manifold = new Resonance(rate, 232, 0.0047);
    this.top = new Resonance(rate, 468, 0.0028);
    this.filter = new Resonance(rate, 690, 0.0024);
  }
  sample(rpm: number, load: number, boost: number, relief: number) {
    const dt = 1 / this.rate;
    const before = Math.floor(this.crank);
    this.crank += (rpm * dt) / 30;
    const step = Math.floor(this.crank);
    if (this.crank >= 4) this.crank -= 4;
    const entered = step !== before;
    this.fuel += (load - this.fuel) * dt * 91;
    this.turbo += (boost - this.turbo) * dt * 39;
    this.lift += (relief - this.lift) * dt * 118;
    const delayed = this.bank[this.remote]!;
    this.bank[this.remote] = entered && before >= 2 ? 0.71 : 0;
    if (++this.remote === this.bank.length) this.remote = 0;
    const jet = (entered && before < 2 ? 1 : 0) + delayed;
    const pushed =
      this.chamber.ring(jet) * 0.61 + this.manifold.ring(jet) * 0.332 + this.top.ring(jet) * 0.22;
    this.mean += (pushed - this.mean) * dt * 136;
    this.exhaust =
      0.245 * Math.tanh((pushed - this.mean) * (0.64 + 1.02 * this.fuel + 0.41 * this.turbo));
    this.seed = (Math.imul(1664525, this.seed) + 1013904223) | 0;
    this.hiss += (this.seed / 2147483648 - this.hiss) * dt * 13800;
    this.tone += (600 + 1806 * this.turbo) * dt;
    if (this.tone >= 1) this.tone--;
    const intake = this.filter.ring(entered ? 1 : 0) * (0.052 + 0.093 * this.fuel);
    this.engine =
      intake +
      this.hiss * (0.006 + 0.109 * this.lift + 0.035 * this.fuel) +
      0.013 * this.turbo * Math.sin(2 * Math.PI * this.tone);
  }
}
