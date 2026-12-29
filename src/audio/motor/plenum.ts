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
  private readonly collector;
  private readonly valveCover;
  private readonly opening;
  private readonly fall;
  private readonly exhaustTrail;
  private readonly slew;
  private readonly turbulence;
  private readonly filter;
  private readonly step;
  private readonly balance = [1.08, 0.96, 1.04, 0.92];
  private cylinder = 0;
  private rev = 850;
  private pressure = 1;
  private crack = 0;
  private valveNoise = 0;
  private wall = 0;
  private lift = 0;
  private fastFlow = 0;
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
    // AS1 has a broad exhaust peak near 146 Hz at idle. The remaining
    // modes and decay times are design estimates for this installation.
    this.tail = new Resonance(rate, 149, 0.0068);
    this.collector = new Resonance(rate, 304, 0.0037);
    this.valveCover = new Resonance(rate, 2710, 0.00094);
    this.opening = 1 - Math.exp((-2 * Math.PI * 5100) / rate);
    this.exhaustTrail = Math.exp(-1 / (0.00188 * rate));
    this.fall = Math.exp(-1 / (0.097 * rate));
    this.pipe = new Resonance(rate, 461, 0.0027);
    this.slew = 1 - Math.exp(-1 / (0.005 * rate));
    this.turbulence = 1 - Math.exp((-2 * Math.PI * 2460) / rate);
    this.filter = 1 - Math.exp((-2 * Math.PI * 28) / rate);
    this.step = 1 / (rate * 30);
  }
  sample(target: number, load: number) {
    this.rev += (target - this.rev) * this.slew;
    const closing = this.demand - load;
    this.lift = Math.max(this.lift * this.fall, closing);
    this.demand += (load - this.demand) * this.slew;
    this.open += (Math.min(1, Math.max(0, (this.rev - 4000) / 400)) - this.open) * this.slew * 0.17;
    this.noise = (Math.imul(this.noise, 1664525) + 1013904223) | 0;
    const wind = this.noise / 2147483648;
    this.flow += (wind - this.flow) * this.turbulence;
    this.fastFlow += (wind - this.fastFlow) * this.opening;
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
    const high = Math.min(1, Math.max(0, (this.rev - 3100) / 3300));
    const breath = this.demand * this.pressure;
    const closure = this.lift * high;
    const air = this.fastFlow - this.flow;
    this.valveNoise = inlet ? breath : this.valveNoise * this.exhaustTrail;
    const cover = this.valveCover.ring(close ? (0.27 + 0.35 * wind) * (0.62 + high) : 0);
    const gulp = this.runner.ring(inlet ? breath : 0.022 * this.flow * breath);
    const dual = this.plenum.ring(inlet ? breath * this.open : 0);
    const stem = this.ports.ring(close ? breath * (0.47 + 0.53 * this.open) : 0);
    const tap = this.cam.ring(close ? 0.48 + 0.2 * wind : 0);
    const rush = this.flow * velocity * this.demand * (0.64 + this.open * 0.49);
    const hiss = air * (0.08 + closure * 0.34 + this.valveNoise * (0.32 + 0.47 * this.open));
    const valve = 0.62 * gulp + 0.94 * dual + 0.42 * stem + 0.42 * tap + 0.28 * cover;
    this.engine =
      0.168 *
      Math.tanh(
        valve +
          rush +
          hiss +
          (0.2 + 0.8 * this.demand) *
            (0.246 * Math.sin(crank) + 0.172 * Math.sin(crank * 3 + 0.24)),
      );
    const force = this.pressure * (0.29 + 0.71 * this.demand);
    const pulse = spark ? force : 0;
    // A fast pressure front followed by the return at the collector.
    // Keep the resonant tail on closed throttle, even across a gear cut.
    this.crack = spark ? force : this.crack * this.exhaustTrail;
    this.wall = inlet ? force : this.wall * this.exhaustTrail;
    const rarefaction = close ? -(0.28 + closure * 0.39) * force : 0;
    const junction = this.collector.ring(pulse + rarefaction);
    const echo =
      0.71 * this.tail.ring(pulse) +
      (0.44 + 0.29 * high) * this.pipe.ring(pulse + rarefaction) +
      0.5 * junction;
    const pipe =
      0.68 * Math.sin(crank) + 0.51 * Math.sin(2 * crank + 1.2) + 0.24 * Math.sin(3 * crank + 1.89);
    const rumble = this.crack * (0.28 + 0.31 * this.flow) - this.wall * 0.21;
    const gas = Math.tanh(
      echo +
        rumble +
        force * (0.91 * pipe + 0.16 * this.flow * velocity) +
        closure * (0.24 * this.flow + 0.15 * air),
    );
    this.mean += (gas - this.mean) * this.filter;
    this.exhaust = 0.193 * (gas - this.mean);
  }
}
