import { Resonance } from './combustion';
import type { StreetEngine } from '../../shared/street-engines';

// Two pairs of primary runners and a shared collector. Pressure along
// the long path persists for a few cycles after the throttle has shut.
export class Collector {
  private readonly intake;
  private readonly shell;
  private readonly mid;
  private readonly resonator;
  private readonly stem;
  private readonly paired;
  private readonly turbo;
  private readonly dt;
  private cylinder = 0;
  private crank = 0;
  private speed = 850;
  private flow = 0;
  private fast = 0;
  private open = 0;
  private residual = 0;
  private energy = 0;
  private rotor = 0;
  private grit = 11707;
  private bias = 0;
  private pressure = 0;
  private pos = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number, spec?: Pick<StreetEngine, 'induction'>) {
    this.turbo = spec?.induction === 'turbo';
    this.dt = 1 / rate;
    this.intake = new Resonance(rate, this.turbo ? 846 : 496, 0.00224);
    this.shell = new Resonance(rate, this.turbo ? 184 : 132, 0.0046);
    this.mid = new Resonance(rate, this.turbo ? 331 : 249, 0.0041);
    this.resonator = new Resonance(rate, this.turbo ? 662 : 441, 0.00274);
    this.stem = new Resonance(rate, this.turbo ? 1979 : 1406, 0.00117);
    this.paired = new Float32Array(Math.round(rate * (this.turbo ? 0.0037 : 0.00615)));
  }
  sample(rpm: number, load: number, boost: number, relief: number) {
    const dt = this.dt;
    this.grit = (Math.imul(this.grit, 214013) + 2531011) | 0;
    const air = this.grit / 2147483648;
    this.speed += dt * 125 * (rpm - this.speed);
    this.fast += dt * 11290 * (air - this.fast);
    this.flow += dt * 1960 * (this.fast - this.flow);
    this.open += dt * (this.turbo ? 167 : 72) * (load - this.open);
    this.residual += dt * 12 * (this.open - this.residual);
    const coast = Math.max(0, this.residual - this.open);
    const prev = this.crank;
    this.crank += ((this.speed * dt) / 30) * (1 + 0.009 * this.bias);
    const hit = this.crank >= 1;
    if (hit) {
      this.crank--;
      this.cylinder = (this.cylinder + 1) & 3;
      this.bias = 0.49 * this.bias + 0.51 * air;
      this.energy =
        (0.245 + 0.755 * this.open) * (1 + air * 0.148 + (this.cylinder === 2 ? 0.065 : -0.041));
    }
    const c = this.crank * Math.PI * 2;
    const airSpeed = this.open * (0.7 - 0.34 * Math.cos(c - 0.28));
    const scavenged = this.paired[this.pos]!;
    const puff = this.turbo && air > 0.14 ? coast * 1.51 : coast * 0.56;
    const shot = hit ? this.energy + puff : 0;
    this.paired[this.pos] = shot - 0.28 * scavenged;
    this.pos = (this.pos + 1) % this.paired.length;
    const bark = this.shell.ring(shot + 0.25 * scavenged + 0.023 * this.flow);
    const lower = this.mid.ring(0.72 * shot - 0.37 * scavenged + 0.021 * this.flow);
    const edge = this.resonator.ring(
      shot + 0.45 * scavenged + 0.063 * (coast + airSpeed) * this.flow,
    );
    const gate = prev < 0.31 && this.crank >= 0.31;
    const mouth = this.intake.ring(gate ? this.energy : 0.084 * this.flow * airSpeed);
    const stems = this.stem.ring(
      prev < 0.79 && this.crank >= 0.79 ? 0.157 + 0.22 * this.energy : 0.058 * airSpeed * this.fast,
    );
    this.rotor = (this.rotor + dt * (985 + boost * 1180)) % 1;
    this.pressure += dt * 55 * (relief - this.pressure);
    const hiss = (this.fast - this.flow) * (0.78 * this.pressure + boost * 0.19);
    const turbine = 0.071 * boost * Math.sin(this.rotor * 2 * Math.PI);
    const order = this.energy * Math.sin(c + 0.29);
    this.engine =
      0.231 *
      Math.tanh(
        0.51 * mouth +
          0.4 * stems +
          0.45 * order +
          0.39 * airSpeed * this.fast +
          0.16 * this.flow +
          turbine +
          hiss,
      );
    this.exhaust =
      0.223 *
      Math.tanh(
        0.37 * bark +
          0.46 * lower +
          0.34 * edge +
          0.84 * order +
          (0.39 + 0.34 * this.energy) * this.flow +
          0.18 * this.energy * Math.sin(c * 2),
      );
  }
}
