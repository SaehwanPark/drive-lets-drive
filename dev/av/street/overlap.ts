import type { StreetEngine } from '../../../src/shared/street-engines';
import { Resonance } from '../../../src/audio/motor/combustion';
// A slowly moving overlap in the intake and an even exhaust choir.
export class Overlap {
  private dt;
  private six;
  private airbox;
  private sump;
  private breath = 0;
  private trim = 0;
  private turn = 0;
  private rotor = 0;
  private boost = 0;
  private release = 0;
  private depth = 0;
  private phase = 0;
  private rpm = 850;
  private abrupt = 0;
  private seed = 9457;
  engine = 0;
  exhaust = 0;
  constructor(rate: number, spec: Pick<StreetEngine, 'cylinders'>) {
    this.six = spec.cylinders === 6;
    this.dt = 1 / rate;
    this.airbox = new Resonance(rate, this.six ? 608 : 782, 0.00187);
    this.sump = new Resonance(rate, this.six ? 272 : 359, 0.005);
  }
  sample(target: number, load: number, charge: number, relief: number) {
    const dt = this.dt;
    this.rpm += (target - this.rpm) * dt * 149;
    this.depth += (load - this.depth) * dt * 103;
    this.boost += (charge - this.boost) * dt * 15;
    this.release += (relief - this.release) * dt * 94;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const noise = this.seed / 2147483648;
    this.breath += (noise - this.breath) * dt * 14650;
    this.trim += (this.breath - this.trim) * dt * 2352;
    const gate = this.six ? Math.max(0, Math.min(1, (this.rpm - 3690) / 620)) * this.boost : 0;
    this.abrupt += (gate - this.abrupt) * dt * 7;
    this.rotor = (this.rotor + dt * (846 + 0.09 * this.rpm + 696 * this.boost)) % 1;
    this.phase = (this.phase + dt * (512 + 0.21 * this.rpm + 253 * this.abrupt)) % 1;
    this.turn = (this.turn + (dt * this.rpm) / 120) % 1;
    const turn = 2 * Math.PI * this.turn;
    const c = turn * (this.six ? 6 : 4);
    const breath = this.breath - this.trim;
    const q = 0.317 + 0.585 * this.depth + 0.121 * this.boost;
    const swirl = 0.39 + 0.29 * Math.sin(c + 0.74);
    const smooth =
      Math.sin(c - 0.56 + 0.12 * this.abrupt) +
      0.17 * Math.sin(c * 2 - 0.65) +
      0.12 * Math.sin(turn * 2);
    const intake = this.airbox.ring(breath * 0.071 * swirl + 0.012 * Math.sin(c * 4 - 0.13));
    const rumble = this.sump.ring(0.0056 * Math.sin(c) + 0.0037 * Math.sin(c * 2 + 0.4));
    const turbo =
      0.093 * Math.sin(2 * Math.PI * this.rotor) * this.boost +
      0.064 * Math.sin(2 * Math.PI * this.phase) * this.abrupt;
    this.engine =
      0.208 *
      Math.tanh(
        0.42 * intake +
          q * (smooth * 0.57 + 0.11 * Math.sin(3 * c + 0.24) + 0.12 * Math.sin(1.5 * c)) +
          turbo +
          breath * (this.depth * swirl * 0.8 + this.release * 1.29),
      );
    const b = 0.118 + 0.52 * (this.six ? this.abrupt : this.depth);
    this.exhaust =
      0.23 *
      Math.tanh(
        q *
          (smooth +
            0.54 * rumble +
            b * 0.59 * Math.sin(c * 2 + 0.4) +
            0.18 * Math.sin(c * 3 - 0.6) +
            0.13 * Math.sin(c / 2)) +
          this.trim * (0.29 + 0.43 * this.depth),
      );
  }
}
