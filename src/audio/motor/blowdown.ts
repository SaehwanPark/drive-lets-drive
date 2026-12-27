import { Resonance } from './combustion';
import type { StreetEngine } from '../../shared/street-engines';

// A single turbine attenuates each pulse. With a secondary turbine,
// the second exhaust bank is progressively unloaded as its gate opens.
export class Blowdown {
  private dt;
  protected six;
  private can;
  private valve;
  private pipe;
  private caseMode;
  private runners;
  private rpm = 850;
  private load = 0;
  private seed = 5739;
  private turn = 0;
  private velocity = 0;
  private flutter = 0;
  private flow = 0;
  protected pressure = 0;
  protected second = 0;
  private firstRotor = 0;
  private nextRotor = 0;
  protected surge = 0;
  private wind = 0;
  private rush = 0;
  private gas = 0;
  private draft = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number, spec: Pick<StreetEngine, 'cylinders'>) {
    this.dt = 1 / rate;
    const six = (this.six = spec.cylinders === 6);
    this.pipe = new Resonance(rate, six ? 228 : 337, six ? 0.0047 : 0.0033);
    this.caseMode = new Resonance(rate, six ? 815 : 1280, 0.0014);
    this.can = new Resonance(rate, six ? 111 : 188, six ? 0.0075 : 0.0047);
    this.runners = new Resonance(rate, six ? 459 : 625, 0.0022);
    this.valve = new Resonance(rate, six ? 1774 : 2230, 0.00086);
  }
  sample(target: number, demand: number, charge: number, relief: number) {
    const dt = this.dt;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const u = this.seed / 2147483648;
    this.rpm += (target - this.rpm) * dt * 167;
    this.load += (demand - this.load) * dt * 160;
    this.flow += (this.load - this.flow) * dt * 17;
    this.pressure += (charge - this.pressure) * dt * 36;
    this.surge += (relief - this.surge) * dt * 116;
    this.wind += (u - this.wind) * dt * 16200;
    this.rush += (this.wind - this.rush) * dt * 6610;
    this.gas += (this.rush - this.gas) * dt * 2354;
    const gate = this.six ? Math.max(0, Math.min(1, (this.rpm - 3520) / 778)) * this.pressure : 0;
    this.second += (gate - this.second) * dt * (gate > this.second ? 13 : 6.5);
    const hz = 745 + this.rpm * (this.six ? 0.088 : 0.137) + this.pressure * (this.six ? 562 : 836);
    this.firstRotor = (this.firstRotor + dt * (hz - this.second * 160 + this.rush * 56)) % 1;
    this.nextRotor = (this.nextRotor + dt * (0.79 * hz + this.second * 291 + this.wind * 56)) % 1;
    const cylinders = this.six ? 6 : 4;
    const before = this.turn;
    this.turn = (this.turn + ((dt * this.rpm) / 120) * (1 + 0.012 * this.flutter)) % 1;
    const step = this.turn * cylinders;
    const stroke = Math.floor(step);
    const fire = stroke !== Math.floor(before * cylinders);
    if (fire) {
      this.flutter = 0.67 * this.flutter + 0.33 * u;
      const split = this.six ? (1 - this.second * 0.7) * 0.102 : 0.038;
      this.velocity =
        (0.27 + 0.76 * this.load) *
        (1 + u * (this.six ? 0.086 : 0.178) + (stroke % 2 ? split : -split));
    }
    const c = step * Math.PI * 2;
    const lift = Math.max(0, this.flow - this.load);
    const impulse = fire ? this.velocity + lift * (this.six ? 0.9 : 1.62) * (0.96 + u) : 0;
    const air = this.wind - this.gas;
    const suction = 0.56 + 0.28 * Math.sin(c + 0.87);
    this.draft += dt * 770 * (this.velocity * suction - this.draft);
    const caseWall = this.caseMode.ring(impulse * 0.72 + 0.041 * this.rush);
    const poppet = this.valve.ring(impulse * 0.32 + air * 0.051 * this.draft);
    const throat = this.runners.ring(impulse + 0.125 * this.rush * this.draft);
    const turbine =
      Math.sin(2 * Math.PI * this.firstRotor) * this.pressure * (0.112 - 0.039 * this.second) +
      Math.sin(2 * Math.PI * this.nextRotor) * 0.081 * this.second;
    const core = Math.sin(c - 0.19) + 0.144 * Math.sin(c * 2 + 0.36);
    const inlet =
      air * (0.162 * this.pressure + 0.27 * this.draft + 1.33 * this.surge) +
      (this.rush - this.gas) * (0.25 + this.second) * suction;
    this.engine =
      0.226 *
      Math.tanh(
        0.35 * caseWall +
          0.43 * poppet +
          0.43 * throat +
          0.58 * core * this.velocity +
          inlet +
          turbine,
      );
    const can = this.can.ring(impulse + 0.071 * this.gas);
    const pipe = this.pipe.ring(impulse * 0.87 + this.gas * 0.046);
    const beat = this.outlet(c);
    const tail =
      can * (this.six ? 0.76 : 0.32) +
      pipe * (this.six ? 0.36 : 0.57) +
      this.gas * (0.44 + lift) +
      this.rush * (0.084 + 0.21 * lift);
    this.exhaust = 0.246 * Math.tanh(tail + this.velocity * (0.93 * core + beat));
  }
  protected outlet(c: number) {
    if (this.six)
      return (
        0.062 * Math.sin(c * 0.5 + 0.49) +
        (0.193 - 0.061 * this.second) * Math.sin(c / 3 - 0.47) +
        (0.081 + 0.137 * this.second) * Math.sin(c * 2 - 0.83) +
        0.097 * Math.sin(c * 1.5 + 0.7) +
        0.074 * Math.sin(c * 3)
      );
    return (
      0.068 * Math.sin(c * 0.5 - 0.3) +
      0.055 * Math.sin(1.5 * c + 0.84) +
      0.133 * Math.sin(2 * c - 0.38) +
      (0.183 + 0.089 * this.pressure) * Math.sin(3 * c + 0.32) +
      0.121 * Math.sin(4 * c + 0.41) +
      (0.071 + 0.09 * this.surge) * Math.sin(5 * c)
    );
  }
}
