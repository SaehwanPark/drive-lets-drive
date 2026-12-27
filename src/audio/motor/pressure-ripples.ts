import { Resonance } from './combustion';
import { Poppet } from './six-intake';
import { Titanium } from './titanium';

function voice(rate: number, turbo: boolean) {
  return turbo ? new Titanium(rate, true) : new Poppet(rate, false);
}

// Pressure ripple under steady load, driven by successive combustion
// events rather than by a fixed recording loop. Unburnt fuel clears
// quickly on the overrun. Only a small amount excites the muffler.
export class PressureRipples {
  private readonly dry;
  private readonly tube;
  private readonly box;
  private readonly airbox;
  private readonly dt;
  private seed = 31250;
  private piston = 0;
  private last = 0;
  private fill = 0;
  private edge = 0;
  private rough = 0;
  private vent = 0;
  private cavity = 0;
  private pulse = 0;
  private shake = 0;
  engine = 0;
  exhaust = 0;
  constructor(
    rate: number,
    private readonly turbo: boolean,
  ) {
    this.dt = 1 / rate;
    this.dry = voice(rate, turbo);
    this.tube = new Resonance(rate, turbo ? 358 : 544, 0.0023);
    this.box = new Resonance(rate, turbo ? 128 : 168, 0.0055);
    this.airbox = new Resonance(rate, turbo ? 846 : 1170, 0.00165);
  }
  sample(rpm: number, load: number, charge: number, release: number) {
    const dt = this.dt;
    this.fill += dt * 86 * (load - this.fill);
    this.edge += dt * 10 * (this.fill - this.edge);
    this.seed = (Math.imul(this.seed, 22695477) + 1) | 0;
    const noise = this.seed / 2147483648;
    this.rough += dt * 370 * (noise - this.rough);
    this.vent += dt * 6460 * (noise - this.vent);
    this.cavity += dt * 2550 * (this.vent - this.cavity);
    const hiss = this.vent - this.cavity;
    const stream = this.cavity - this.rough;
    this.piston += (rpm * dt) / 20;
    let strike = 0;
    if (this.piston >= 1) {
      this.piston -= 1;
      this.last = 0.53 * this.last + 0.47 * noise;
      this.pulse = 0.61 * this.pulse + 0.39 * this.last;
      strike = noise * (0.37 + 0.63 * this.fill);
      if (this.edge > this.fill + 0.1 && noise > 0.46) strike += (this.edge - this.fill) * 1.13;
    }
    this.shake += dt * 272 * (this.pulse - this.shake);
    this.dry.sample(rpm * (1 + 0.021 * this.shake), load, charge, release);
    const hot = 0.23 + 0.77 * this.fill;
    const gas = (this.turbo ? 0.84 : 1.12) * hot * stream;
    const tail = this.tube.ring(strike + gas * 0.36) + 0.78 * this.box.ring(strike + gas * 0.12);
    const metal = this.airbox.ring(strike * 0.64 + 0.22 * hiss);
    const air = this.turbo ? 0.075 : 0.121;
    this.engine = this.dry.engine * (0.84 + 0.29 * this.shake) + air * (0.36 * metal + hot * hiss);
    this.exhaust =
      0.52 *
      Math.tanh((this.dry.exhaust * (0.88 + 0.43 * this.shake) + 0.062 * tail + 0.18 * gas) / 0.52);
  }
}
