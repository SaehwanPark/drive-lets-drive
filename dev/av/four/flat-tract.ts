import { Resonance } from '../../../src/audio/motor/combustion';

// Independent short and long tracts. The longer return crosses over,
// while charge bleeds through the turbine plenum before reaching the outlet.
class Tract {
  private at = 0;
  private readonly line;
  private wall = 0;
  constructor(
    rate: number,
    metres: number,
    private readonly echo: number,
  ) {
    this.line = new Float32Array(Math.round((rate * metres * 2) / 490));
  }
  run(x: number) {
    const back = this.line[this.at]!;
    this.wall += 0.41 * (back - this.wall);
    this.line[this.at] = x - this.echo * this.wall;
    if (++this.at === this.line.length) this.at = 0;
    return this.wall;
  }
}
export class Tracts {
  private readonly port;
  private readonly box;
  private readonly pipe;
  private readonly duct;
  private readonly branch;
  private readonly tip;
  private phase = 0;
  private seed = 210931;
  private dust = 0;
  private rough = 0;
  private drift = 0;
  private charge = 0;
  private release = 0;
  private throttle = 0;
  private rpm = 850;
  private blade = 0;
  private out = 0;
  private mean = 0;
  private casing = 0;
  private edge = 0;
  private burst = 0;
  engine = 0;
  exhaust = 0;
  constructor(
    private readonly rate: number,
    private readonly turbo: boolean,
  ) {
    this.port = new Tract(rate, turbo ? 0.49 : 0.32, 0.56);
    this.duct = new Tract(rate, turbo ? 0.77 : 0.54, 0.48);
    this.branch = new Tract(rate, turbo ? 1.13 : 0.83, 0.55);
    this.box = new Resonance(rate, turbo ? 508 : 1293, 0.00153);
    this.tip = new Resonance(rate, turbo ? 287 : 477, 0.0026);
    this.pipe = new Resonance(rate, turbo ? 116 : 183, 0.0046);
  }
  sample(speed: number, load: number, boost: number, relief: number) {
    const dt = 1 / this.rate;
    this.rpm += (speed - this.rpm) * dt * 180;
    this.throttle += (load - this.throttle) * dt * 105;
    this.charge += (boost - this.charge) * dt * 84;
    this.release += (relief - this.release) * dt * 135;
    this.seed = (Math.imul(1664525, this.seed) + 1013904223) | 0;
    const random = this.seed / 2147483648;
    this.dust += 16100 * dt * (random - this.dust);
    this.rough += 1850 * dt * (this.dust - this.rough);
    const n = this.rpm / 9000;
    const next = this.phase + (this.rpm / 20) * dt * (1 + this.drift + 0.08 * this.rough);
    const strike = Math.floor(next) !== Math.floor(this.phase);
    if (strike) {
      this.drift = random * (0.025 - 0.018 * n);
      this.burst = 1 + 0.25 * random + 0.21 * Math.cos(next * 2.094);
    }
    this.phase = next % 6;
    const f = 2 * Math.PI * this.phase;
    const impact = strike ? this.burst : 0;
    const side = Math.floor(this.phase) % 2 === 0 ? 1 : -1;
    const high = Math.min(1, Math.max(0, (this.rpm - 4500) / 2800));
    const rotary =
      Math.sin(f) +
      0.6 * Math.sin(f * 2 - 0.67) +
      0.32 * Math.sin(f * 0.5) +
      0.19 * Math.sin(f * 1.5);
    const valve = this.port.run(impact + this.dust * 0.058);
    const wave = this.duct.run(impact) + 0.56 * this.branch.run(side * impact);
    const vent = this.dust - this.rough;
    this.blade = (this.blade + (995 + 1830 * this.charge + 250 * this.rough) * dt) % 1;
    const mechanical = this.box.ring(valve - 0.3 * impact + vent * 0.041);
    const tip = this.tip.ring(impact * 0.52 + wave);
    const pipes = this.pipe.ring(0.67 * impact + 0.2 * impact * side + wave * 0.7);
    const air = this.turbo
      ? this.charge * Math.sin(Math.PI * 2 * this.blade) * 0.137 +
        this.release * (0.78 * vent + 0.26 * this.rough)
      : this.throttle * high * 0.21 * Math.sin(f * 5);
    this.casing +=
      dt *
      15320 *
      (mechanical * (0.088 + this.throttle * 0.27) +
        air +
        this.throttle * (0.37 * vent + 0.86 * valve) +
        0.27 * rotary -
        this.casing);
    this.engine = 0.234 * Math.tanh(this.casing);
    const returnPulse =
      (0.45 + this.throttle * 0.55) *
      (rotary * 0.75 + 0.36 * pipes + 0.45 * tip + 0.25 * wave + 0.18 * this.rough);
    this.out += (returnPulse - this.out) * dt * (this.turbo ? 5500 : 10800);
    this.edge += dt * 125 * (this.out - this.edge);
    this.mean += dt * 20 * (this.edge - this.mean);
    this.exhaust = 0.31 * Math.tanh(this.out - this.edge + 0.36 * (this.edge - this.mean));
  }
}
