import { Resonance } from './combustion';
const tau = 2 * Math.PI;

// Pulse pressure is independent at each inlet. The after-pulse has a
// velocity of its own. Preserve the pipe tail when the gear disengages.
export class Gates {
  private readonly port;
  private readonly sleeve;
  private readonly runner;
  private readonly stem;
  private phase = 0;
  private shaft = 0;
  private seed = 71;
  private rpm = 880;
  private demand = 0;
  private lift = 0;
  private boost = 0;
  private inboard = 0;
  private outboard = 0;
  private flow = 0;
  private air = 0;
  private base = 0;
  private scatter = 0;
  private dust = 0;
  private variation = 0;
  private jet = 0;
  private turbulence = 0;
  private body = 0;
  private pressure = 0;
  private dc = 0;
  private tail = 0;
  engine = 0;
  exhaust = 0;

  constructor(private readonly rate: number) {
    this.port = new Resonance(rate, 326, 0.0036);
    this.sleeve = new Resonance(rate, 217, 0.0043);
    this.runner = new Resonance(rate, 814, 0.0025);
    this.stem = new Resonance(rate, 2403, 0.00135);
  }

  sample(rpm: number, load: number, charge: number, relief: number) {
    const dt = 1 / this.rate;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const x = this.seed / 2147483648;
    this.rpm += dt * 216 * (rpm - this.rpm);
    this.demand += dt * 136 * (load - this.demand);
    this.lift += dt * 137 * (relief - this.lift);
    this.boost += dt * 39 * (charge - this.boost);
    this.air += dt * 14120 * (x - this.air);
    this.base += dt * 735 * (x - this.base);
    this.scatter += dt * 37 * (x - this.scatter);
    this.dust += dt * 2120 * (x - this.dust);
    const hiss = this.air - this.base;
    const previous = Math.floor(this.phase);
    this.phase += ((dt * this.rpm) / 30) * (1 + 0.136 * this.scatter);
    const next = Math.floor(this.phase);
    if (this.phase >= 4) this.phase -= 4;
    const fire = previous !== next;
    const outer = next % 2 === 0;
    if (fire) this.variation = x;
    const pulse = fire ? 1 + 0.14 * x : 0;
    this.outboard = this.outboard * (1 - dt * 532) + (outer ? pulse : 0);
    this.inboard = this.inboard * (1 - dt * 777) + (outer ? 0 : 0.77 * pulse);
    const path = this.outboard + this.inboard;
    this.flow += dt * 920 * (path - this.flow);
    const a = tau * this.phase * 0.25;
    const crank =
      Math.sin(4 * a - 0.18) + 0.293 * Math.sin(8 * a - 0.49) + 0.135 * Math.sin(12 * a - 0.76);
    const split = 0.195 * Math.sin(2 * a - 0.38) + 0.118 * Math.sin(6 * a - 0.86);
    const pressure = this.port.ring(pulse) * 0.32 + this.sleeve.ring(pulse) * 0.26;
    const top = this.runner.ring(pulse);
    const v = this.rpm / 8100;
    const energy = 0.39 + 0.52 * this.demand + 0.26 * this.boost;
    const combustion =
      crank * (1 + 0.089 * this.variation) +
      split +
      pressure +
      0.56 * (path - this.flow) +
      0.173 * top;
    this.turbulence +=
      dt *
      9012 *
      ((0.19 + path * 0.68 + this.boost * 0.196) * (this.air - this.dust) - this.turbulence);
    this.pressure += dt * 9483 * (energy * (combustion + this.turbulence) - this.pressure);
    this.dc += dt * 120 * (this.pressure - this.dc);
    this.exhaust = 0.268 * Math.tanh(this.pressure - this.dc);
    this.shaft += dt * (525 + 420 * v + 1550 * this.boost + 394 * this.scatter);
    this.shaft -= Math.floor(this.shaft);
    this.jet += dt * 5229 * (hiss - this.jet);
    const turbo = this.boost * (0.059 + 0.22 * this.base) * Math.sin(tau * this.shaft);
    const rush =
      (this.jet * 0.53 + hiss * 0.47) * (0.15 + 0.08 * v + 0.22 * this.boost + 1.13 * this.lift);
    const head = 0.72 * (crank + split) + 0.37 * top + 0.23 * pressure + 0.24 * path;
    const valve = this.stem.ring(pulse) * (0.18 + 0.16 * v);
    this.body +=
      dt * 13730 * ((0.31 + 0.52 * this.demand) * head + turbo + rush + valve - this.body);
    this.tail += dt * 114 * (this.body - this.tail);
    this.engine = 0.222 * Math.tanh(this.body - this.tail);
  }
}
