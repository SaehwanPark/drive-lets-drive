import { Resonance } from './combustion';
import type { StreetEngine } from '../../shared/street-engines';

// Gas flow drives the compressor separately from the crank. Model the
// short misfire-like snort as charge travelling through a hot manifold,
// with no added sample on the game clock.
export class Spool {
  private dt;
  private hot;
  private duct;
  private muffler;
  private jacket;
  private caseWall;
  private seed = 14073;
  private turn = 0;
  private rpm = 850;
  private drive = 0;
  private rest = 0;
  private rotor = 0;
  private hiss = 0;
  private noise = 0;
  private air = 0;
  private valve = 0;
  private fluence = 0;
  private irregular = 0;
  private lift = 0;
  private scroll = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number, spec?: Pick<StreetEngine, 'induction'>) {
    this.dt = 1 / rate;
    this.hot = spec?.induction !== 'natural';
    this.duct = new Resonance(rate, this.hot ? 671 : 412, 0.00246);
    this.muffler = new Resonance(rate, this.hot ? 202 : 177, 0.0047);
    this.caseWall = new Resonance(rate, this.hot ? 1098 : 901, 0.00181);
    this.jacket = new Resonance(rate, this.hot ? 351 : 262, 0.00364);
  }
  // Stagger the contributions of the two rear silencer chambers.
  protected inlet(c: number) {
    return 0.84 * Math.sin(c) + 0.174 * Math.sin(2 * c - 0.89) + 0.09 * Math.sin(c * 1.5);
  }
  protected outlet(c: number) {
    return (
      0.088 * Math.sin(0.5 * c) +
      0.37 * Math.sin(c * 2 + 0.2) +
      0.18 * Math.sin(c * 3 + 0.4) +
      0.18 * Math.sin(c * 3.5) +
      0.13 * Math.sin(c * 5)
    );
  }
  sample(speed: number, demand: number, charge: number, release: number) {
    const dt = this.dt;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const wind = this.seed / 2147483648;
    this.rpm += dt * (this.hot ? 179 : 107) * (speed - this.rpm);
    this.drive += dt * 145 * (demand - this.drive);
    this.rest += dt * 17 * (this.drive - this.rest);
    this.hiss += dt * 14350 * (wind - this.hiss);
    this.noise += dt * 5854 * (this.hiss - this.noise);
    this.air += dt * 1102 * (this.noise - this.air);
    this.lift += dt * 113 * (release - this.lift);
    this.scroll += dt * 31 * (charge - this.scroll);
    this.rotor = (this.rotor + dt * (762 + 0.12 * this.rpm + 659 * this.scroll)) % 1;
    const prev = this.turn;
    this.turn = (this.turn + ((dt * this.rpm) / 120) * (1 + this.irregular * 0.014)) % 1;
    const cycle = this.turn * 4;
    const hit = Math.floor(prev * 4) !== Math.floor(cycle);
    if (hit) {
      this.irregular = 0.62 * this.irregular + 0.38 * wind;
      this.fluence = (0.26 + 0.74 * this.drive) * (1 + 0.254 * wind);
    }
    const c = cycle * Math.PI * 2;
    const swirl = 0.55 + 0.32 * Math.sin(c - 1);
    const pressure = Math.max(0, this.rest - this.drive);
    const pop = hit ? this.fluence + pressure * (this.hot ? 1.9 : 0.44) * (0.7 + wind) : 0;
    this.valve += dt * 96 * ((this.drive + 0.42 * this.scroll) * swirl - this.valve);
    const intake = this.duct.ring(this.valve * (0.092 * this.noise + pop * 0.7));
    const block = this.caseWall.ring(0.26 * pop + this.hiss * 0.041);
    const releaseAir = (this.lift * 1.78 + 0.42 * this.scroll) * (this.hiss - this.air);
    const turbine = Math.sin(2 * Math.PI * this.rotor) * (0.135 * this.scroll + 0.022 * this.lift);
    const note = this.inlet(c);
    const suction = (this.noise - this.air) * (0.13 + this.valve) * swirl;
    this.engine =
      0.217 *
      Math.tanh(
        0.77 * intake + 0.48 * block + 0.46 * note * this.fluence + suction + releaseAir + turbine,
      );
    const body = this.muffler.ring(pop + 0.044 * this.air);
    const knock = this.jacket.ring(0.5 * pop + 0.054 * this.noise * pressure);
    const bark = this.outlet(c);
    const rough = (0.41 + 0.29 * this.rest) * this.air + (0.13 + pressure) * this.noise;
    this.exhaust =
      0.237 * Math.tanh(0.34 * body + 0.45 * knock + this.fluence * (0.88 * note + bark) + rough);
  }
}
