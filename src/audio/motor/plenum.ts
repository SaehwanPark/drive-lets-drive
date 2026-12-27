import { Resonance } from './combustion';

// Each valve event excites the primary port and the second, gated runner.
// The exhaust, cam cover and airbox are independent damped bodies.
export class Plenum {
  private readonly runner;
  private readonly plenum;
  private readonly ports;
  private readonly cam;
  private readonly tail;
  private readonly pipe;
  private readonly slew;
  private readonly turbulence;
  private readonly filter;
  private readonly step;
  private readonly balance = [1.08, 0.96, 1.04, 0.92];
  private cylinder = 0;
  private rev = 850;
  private pressure = 1;
  private angle = 0;
  private demand = 0;
  private open = 0;
  private flow = 0;
  private noise = 117;
  private mean = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number) {
    this.runner = new Resonance(rate, 574, 0.0028);
    this.plenum = new Resonance(rate, 1230, 0.0021);
    this.ports = new Resonance(rate, 1790, 0.0013);
    this.cam = new Resonance(rate, 3200, 0.00051);
    this.tail = new Resonance(rate, 153, 0.0056);
    this.pipe = new Resonance(rate, 461, 0.0027);
    this.slew = 1 - Math.exp(-1 / (0.005 * rate));
    this.turbulence = 1 - Math.exp((-2 * Math.PI * 2460) / rate);
    this.filter = 1 - Math.exp((-2 * Math.PI * 28) / rate);
    this.step = 1 / (rate * 30);
  }
  sample(target: number, load: number) {
    this.rev += (target - this.rev) * this.slew;
    this.demand += (load - this.demand) * this.slew;
    this.open += (Math.min(1, Math.max(0, (this.rev - 4000) / 400)) - this.open) * this.slew * 0.17;
    this.noise = (Math.imul(this.noise, 1664525) + 1013904223) | 0;
    const wind = this.noise / 2147483648;
    this.flow += (wind - this.flow) * this.turbulence;
    const old = this.angle;
    const current = old + this.rev * this.step;
    const spark = current >= 1;
    this.angle = spark ? current - 1 : current;
    if (spark) {
      this.cylinder = (this.cylinder + 1) & 3;
      this.pressure = this.balance[this.cylinder]! * (1 + wind * (0.15 - 0.093 * this.demand));
    }
    const inlet = old < 0.31 && current >= 0.31;
    const close = old < 0.74 && current >= 0.74;
    const crank = this.angle * Math.PI * 2;
    const velocity = 0.53 - 0.45 * Math.cos(crank - 1.12);
    const breath = this.demand * this.pressure;
    const gulp = this.runner.ring(inlet ? breath : 0.022 * this.flow * breath);
    const dual = this.plenum.ring(inlet ? breath * this.open : 0);
    const stem = this.ports.ring(close ? breath * (0.47 + 0.53 * this.open) : 0);
    const tap = this.cam.ring(close ? 0.48 + 0.2 * wind : 0);
    const rush = this.flow * velocity * this.demand * (0.76 + this.open * 0.84);
    const valve = 0.49 * gulp + 0.71 * dual + 0.31 * stem + 0.54 * tap;
    this.engine =
      0.152 *
      Math.tanh(
        valve +
          rush +
          (0.2 + 0.8 * this.demand) * (0.32 * Math.sin(crank) + 0.135 * Math.sin(crank * 3 + 0.24)),
      );
    const force = this.pressure * (0.29 + 0.71 * this.demand);
    const pulse = spark ? force : 0;
    const echo = 0.43 * this.tail.ring(pulse) + 0.33 * this.pipe.ring(pulse);
    const pipe =
      Math.sin(crank) + 0.42 * Math.sin(2 * crank + 1.2) + 0.19 * Math.sin(3 * crank + 1.89);
    const gas = Math.tanh(echo + force * (0.96 * pipe + 0.135 * this.flow * velocity));
    this.mean += (gas - this.mean) * this.filter;
    this.exhaust = 0.175 * (gas - this.mean);
  }
}
