import { Resonance } from '../../../src/audio/motor/combustion';

// Fan shroud excited by individual vanes, against a pair of short
// collector delay lines terminated at a common silencer.
export class Shroud {
  private rpm = 860;
  private gas = 0;
  private last = 1;
  private turns = 0;
  private fan = 0;
  private inlet;
  private grille;
  private drum;
  private steel;
  private rail;
  private tap = 0;
  private seed = 988;
  private swirl = 0;
  engine = 0;
  exhaust = 0;
  constructor(private rate: number) {
    this.inlet = new Resonance(rate, 772, 0.0018);
    this.grille = new Resonance(rate, 1663, 0.00121);
    this.drum = new Resonance(rate, 250, 0.0032);
    this.steel = new Resonance(rate, 2945, 0.00066);
    this.rail = new Float32Array(Math.round(rate * 0.0072));
  }
  sample(rpm: number, pressure: number) {
    const dt = 1 / this.rate;
    this.rpm += (rpm - this.rpm) * dt * 127;
    this.gas += (pressure - this.gas) * dt * 91;
    this.seed = (Math.imul(1664525, this.seed) + 1013904223) | 0;
    const noise = this.seed / 2147483648;
    this.swirl += dt * 9420 * (noise - this.swirl);
    const du = (this.rpm * dt) / 60;
    const n = this.turns + du * 3;
    const fire = Math.floor(n) !== Math.floor(this.turns);
    this.turns = n % 6;
    const i = Math.floor(this.turns);
    if (fire) this.last = 1 + 0.13 * noise;
    const v = this.fan + du * 19.2;
    this.fan = v % 1;
    const blade = v >= 1 ? 0.48 + 0.36 * noise : 0;
    const speed = this.rpm / 7600;
    const fan = this.grille.ring((blade + 0.22 * this.swirl) * speed);
    const throat = fire ? this.last * (0.19 + 0.81 * this.gas) : 0;
    const cast = this.steel.ring(fire ? 0.6 + 0.28 * noise : 0);
    const run = this.inlet.ring(throat + this.gas * 0.093 * this.swirl);
    const a = 2 * Math.PI * this.turns;
    const shaft = Math.sin(a) + 0.31 * Math.cos(0.5 * a - 0.7) + 0.46 * Math.sin(2 * a - 0.7);
    this.engine =
      0.19 *
      Math.tanh(
        0.48 * fan +
          0.31 * cast +
          0.58 * run +
          speed * this.swirl +
          0.51 * shaft * (0.31 + 0.69 * this.gas),
      );
    const j = this.tap;
    const echo = this.rail[j]!;
    const pair = this.rail[(j + Math.floor(this.rail.length * 0.31)) % this.rail.length]!;
    this.rail[j] = throat * (i % 2 ? 0.67 : 1) - 0.37 * echo + 0.23 * pair;
    this.tap = (j + 1) % this.rail.length;
    const wall = this.drum.ring(0.31 * throat + 0.72 * echo + 0.26 * pair);
    this.exhaust =
      0.205 *
      Math.tanh((0.29 + 0.71 * this.gas) * (shaft + 0.32 * this.swirl) + 0.47 * wall + 0.28 * echo);
  }
}
