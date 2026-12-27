import type { StreetEngine } from '../../../src/shared/street-engines';

// Each bank breathes once for every two firing intervals. Runner length
// changes the phase of the inlet relative to the lip at the back.
export class Opposed {
  private cycle = 0;
  private speed = 850;
  private pedal = 0;
  private air = 0;
  private rotor = 0;
  private drift = 0;
  private slow = 0;
  private seed = 89;
  private flow = 0;
  private throat = 0;
  private tail = 0;
  private readonly six;
  engine = 0;
  exhaust = 0;
  constructor(
    private readonly rate: number,
    spec: StreetEngine,
  ) {
    this.six = spec.cylinders === 6;
  }
  sample(rpm: number, load: number, charge: number, relief: number) {
    const dt = 1 / this.rate;
    this.speed += dt * 187 * (rpm - this.speed);
    this.pedal += dt * 129 * (load - this.pedal);
    this.air += dt * 23 * (charge - this.air);
    this.seed = (Math.imul(1664525, this.seed) + 1013904223) | 0;
    const gas = this.seed / 2147483648;
    this.drift += dt * 414 * (gas - this.drift);
    this.flow += dt * 16330 * (gas - this.flow);
    this.slow += dt * 3440 * (this.flow - this.slow);
    const n = this.six ? 3 : 2;
    this.cycle = (this.cycle + (this.speed * dt) / 120) % 1;
    const phi = 2 * Math.PI * this.cycle;
    const b = n * phi;
    const a = b * 2 + 0.036 * this.drift;
    const v = this.speed / 7400;
    const inlet = Math.sin(a - 0.98) + 0.364 * Math.sin(b - 0.29) + 0.216 * Math.sin(3 * b + 0.43);
    const free =
      Math.sin(a) +
      0.309 * Math.sin(b - 0.45) +
      0.19 * Math.sin(3 * b + 0.27) +
      (this.six ? 0.539 : 0.411) * Math.sin(2 * a - 0.873) +
      0.158 * Math.sin(3 * a - 0.641);
    const bias = this.six ? 0 : 0.048 * (Math.sin(3 * phi) + Math.sin(5 * phi - 0.4));
    const lift = 0.346 + 0.62 * this.pedal + 0.162 * this.air;
    const wall = Math.sin(4 * a - 0.392) + 0.631 * Math.sin(5 * a + 0.451);
    const power = free + bias + (0.025 + 0.096 * v) * wall;
    this.tail += dt * 11749 * (lift * power - this.tail);
    this.exhaust = 0.252 * Math.tanh(0.94 * this.tail);
    this.rotor = (this.rotor + dt * (921 + 1293 * this.air + 423 * v + 347 * this.drift)) % 1;
    const blade = this.air * 0.083 * Math.sin(2 * Math.PI * this.rotor);
    const breath = (this.flow - this.slow) * (0.139 + 0.222 * v + 0.069 * this.air + 0.84 * relief);
    this.throat += dt * 17603 * (lift * (inlet + 0.27 * power) + breath + blade - this.throat);
    this.engine = 0.219 * Math.tanh(1.17 * this.throat);
  }
}
