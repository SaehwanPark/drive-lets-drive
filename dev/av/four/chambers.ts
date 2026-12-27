import { Resonance } from '../../../src/audio/motor/combustion';

export class Chambers {
  private cycle = 0;
  private inner = 0;
  private outer = 0;
  private jet = 0;
  private seed = 1;
  private readonly feed;
  private readonly bore;
  private readonly manifold;
  private readonly top;
  private pressure = 0;
  private mean = 0;
  engine = 0;
  exhaust = 0;
  constructor(private readonly rate: number) {
    this.feed = new Resonance(rate, 170, 0.005);
    this.bore = new Resonance(rate, 274, 0.0045);
    this.manifold = new Resonance(rate, 647, 0.003);
    this.top = new Resonance(rate, 2330, 0.0015);
  }
  sample(rpm: number, load: number, boost: number, relief: number) {
    const dt = 1 / this.rate;
    const a = Math.floor(this.cycle);
    this.cycle += (rpm * dt) / 30;
    const b = Math.floor(this.cycle);
    if (this.cycle >= 4) this.cycle -= 4;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const x = this.seed / 2147483648;
    this.jet += (x - this.jet) * 13670 * dt;
    const fire = a !== b ? 1 + 0.062 * x : 0;
    this.outer = this.outer * (1 - dt * 382) + (b % 2 === 0 ? fire : 0);
    this.inner = this.inner * (1 - dt * 653) + (b % 2 ? 0.916 * fire : 0);
    const burst = this.inner + this.outer;
    const ring = this.feed.ring(fire) + 0.46 * this.bore.ring(fire);
    this.pressure += dt * 4620 * (burst + 0.52 * ring - this.pressure);
    this.mean += dt * 119 * (this.pressure - this.mean);
    this.exhaust = 0.302 * Math.tanh((this.pressure - this.mean) * (0.74 + load + 0.46 * boost));
    const noise = this.jet * (0.12 + 0.095 * boost + 0.84 * relief);
    this.engine =
      0.23 *
      Math.tanh(
        (0.32 + 0.68 * load) *
          (0.47 * this.manifold.ring(fire) + 0.31 * ring + 0.26 * this.top.ring(fire)) +
          noise,
      );
  }
}
