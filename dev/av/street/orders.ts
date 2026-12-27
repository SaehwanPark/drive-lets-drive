import type { StreetEngine } from '../../../src/shared/street-engines';
const tau = 2 * Math.PI;
// Branch B. Mechanical components with continuous crank and fan phase,
// and demand-dependent changes to valve overlap.
export class Orders {
  private turns = 0;
  private fan = 0;
  private angular = 900;
  private throttle = 0;
  private lift = 0;
  private noise = 699;
  private air = 0;
  private flat;
  engine = 0;
  exhaust = 0;
  constructor(
    private readonly rate: number,
    spec: StreetEngine,
  ) {
    this.flat = spec.engine === 'boxer6';
  }
  sample(command: number, pedal: number) {
    const dt = 1 / this.rate;
    this.angular += (command - this.angular) * dt * 123;
    this.throttle += (pedal - this.throttle) * dt * 97;
    this.lift += dt * 38 * ((this.angular > 5150 && this.throttle > 0.53 ? 1 : 0) - this.lift);
    this.noise = (Math.imul(this.noise, 1103515245) + 12345) | 0;
    const hiss = this.noise / 2147483648;
    this.air += (hiss - this.air) * dt * 10560;
    const delta = (this.angular * dt) / 60;
    this.turns = (this.turns + delta) % 2;
    this.fan = (this.fan + 19.2 * delta) % 1;
    const crank = tau * this.turns;
    const f = crank * (this.flat ? 3 : 2);
    const bottom = Math.sin(f) + 0.41 * Math.sin(2 * f + 0.91) + 0.15 * Math.sin(3 * f + 2.18);
    const half = this.flat
      ? 0.34 * Math.sin(f / 2 + 0.8) + 0.23 * Math.sin(1.5 * f)
      : 0.064 * Math.sin(crank + 0.88);
    const power = 0.25 + 0.75 * this.throttle;
    const velocity = this.angular / 6900;
    const air = this.air * (0.31 + 0.66 * this.throttle) * (1 - 0.6 * Math.sin(f));
    const mechanism = this.flat
      ? velocity * (0.24 * Math.sin(this.fan * tau) + 1.15 * this.air) +
        0.25 * Math.sin(2 * f - 0.91)
      : (0.21 + 0.36 * this.lift) * (Math.sin(4 * f + 0.8) + 0.48 * Math.sin(7 * f) + 0.65 * hiss);
    this.engine = 0.164 * Math.tanh(air + power * (0.41 * bottom + half) + mechanism);
    this.exhaust = 0.186 * Math.tanh((bottom + half) * power + 0.19 * air);
  }
}
