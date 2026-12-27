import { Resonance } from '../../../src/audio/motor/combustion';
import type { StreetEngine } from '../../../src/shared/street-engines';
import { Opposed } from './opposed';

// Cavity reflections. Compare a long tail return in the tunnel with
// a short one behind the cockpit, without time stretching either bank.
export class Volute {
  private readonly tone;
  private readonly six;
  private readonly pipe;
  private readonly case;
  private readonly air;
  private phase = 0;
  private energy = 0;
  private last = 0;
  private cursor = 0;
  engine = 0;
  exhaust = 0;
  constructor(
    private readonly rate: number,
    spec: StreetEngine,
  ) {
    this.tone = new Opposed(rate, spec);
    this.six = spec.cylinders === 6;
    this.pipe = new Float32Array(Math.round(rate * (this.six ? 0.00178 : 0.00494)));
    this.case = new Resonance(rate, this.six ? 657 : 383, 0.00242);
    this.air = new Resonance(rate, this.six ? 2021 : 1274, 0.00165);
  }
  sample(rpm: number, load: number, boost: number, relief: number) {
    this.tone.sample(rpm, load, boost, relief);
    const dt = 1 / this.rate;
    this.energy += dt * 54 * (load - this.energy);
    const old = this.phase;
    this.phase = (old + (rpm * dt * (this.six ? 3 : 2)) / 60) % 1;
    const tick = this.phase < old ? 0.21 + 0.79 * this.energy : 0;
    const returning = this.pipe[this.cursor]!;
    this.pipe[this.cursor] = this.tone.exhaust - 0.34 * returning;
    if (++this.cursor === this.pipe.length) this.cursor = 0;
    this.last += dt * 11170 * (returning - this.last);
    this.engine =
      this.tone.engine * 0.801 + 0.061 * this.case.ring(tick) + 0.04 * this.air.ring(tick);
    this.exhaust = this.tone.exhaust + 0.49 * this.last;
  }
}
