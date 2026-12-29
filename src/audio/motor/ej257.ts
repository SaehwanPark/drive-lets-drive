import { Resonance } from './combustion';

// 2019 US EJ257. One event per half-turn. Both right-bank firings
// precede both left-bank firings. Longer cross-sump runners deliver
// the left pulses later to the same turbine. Delays and modes estimated.
export class EJ257 {
  engine = 0;
  exhaust = 0;
  private phase = 0;
  private firing = 3;
  private pressure = 0;
  private seed = 259911;
  private flow = 0;
  private wind = 0;
  private turbo = 0;
  private engineMean = 0;
  private pipeMean = 0;
  private plume = 0;
  private index = 0;
  private rpm = 950;
  private readonly delta;
  private readonly smooth;
  private readonly air;
  private readonly rush;
  private readonly filter;
  private readonly highPass;
  private readonly manifold;
  private readonly knuckle;
  private readonly valve;
  private readonly box;
  private readonly inlet;
  private readonly crossover;
  private readonly mid;
  private readonly tip;
  private readonly rear;
  private readonly tape;
  private readonly delay;
  private readonly order = [1, 0.972, 0.957, 1.013];

  constructor(rate: number) {
    this.delta = 1 / (30 * rate);
    this.smooth = 1 - Math.exp(-1 / (0.006 * rate));
    const pole = (hz: number) => 1 - Math.exp((-Math.PI * 2 * hz) / rate);
    this.air = pole(695);
    this.rush = pole(3920);
    this.filter = pole(962);
    this.highPass = pole(19);
    this.knuckle = new Resonance(rate, 647, 0.00145);
    this.valve = new Resonance(rate, 2163, 0.00084);
    this.box = new Resonance(rate, 203, 0.00284);
    this.inlet = new Resonance(rate, 332, 0.00255);
    this.manifold = new Resonance(rate, 901, 0.00134);
    this.crossover = new Resonance(rate, 126, 0.00689);
    this.mid = new Resonance(rate, 248, 0.00362);
    this.tip = new Resonance(rate, 521, 0.00186);
    this.rear = new Resonance(rate, 83, 0.00961);
    // A common run to the two silencers plus the individual primary.
    // Delay the pulses, not the clock. Tails outlive shifts and lift.
    this.delay = [0.00117, 0.00091, 0.00311, 0.00282].map((x) => Math.round((0.00731 + x) * rate));
    this.tape = new Float32Array(1 + Math.max(...this.delay));
  }

  sample(rpm: number, load: number, charge: number, relief: number) {
    this.rpm += (rpm - this.rpm) * this.smooth;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const jitter = this.seed / 2147483648;
    this.flow += this.air * (jitter - this.flow);
    this.wind += this.rush * (jitter - this.wind);
    const previous = this.phase;
    const phase = previous + this.rpm * this.delta;
    const fire = phase >= 1;
    this.phase = fire ? phase - 1 : phase;
    const heat = Math.min(1, this.rpm / 6600);
    if (fire) {
      this.firing = (this.firing + 1) & 3;
      this.pressure =
        (0.286 + 0.543 * load + 0.171 * charge) *
        this.order[this.firing]! *
        (1 + jitter * (0.162 - 0.072 * load));
    }
    const pulse = fire ? this.pressure : 0;
    const close = previous < 0.437 && phase >= 0.437;
    const open = previous < 0.736 && phase >= 0.736;
    const left = (this.firing & 2) !== 0;
    if (open) {
      const tap = (this.index + this.delay[this.firing]!) % this.tape.length;
      this.tape[tap] = this.tape[tap]! + this.pressure * (left ? 0.907 : 1.012);
    }
    const out = this.tape[this.index]!;
    this.tape[this.index] = 0;
    this.index = (this.index + 1) % this.tape.length;

    const knock = this.knuckle.ring(pulse * (left ? 0.87 : 1));
    const ticking = this.valve.ring(close ? 0.36 + jitter * 0.184 : 0);
    const thrum = this.box.ring(pulse);
    const inhale = this.inlet.ring((open ? this.pressure * 0.72 : 0) + this.flow * load * 0.021);
    const whistle = this.manifold.ring(this.wind * (0.061 * charge + 0.13 * relief));
    const angle = this.phase * 2 * Math.PI;
    const shaft =
      Math.sin(angle) + 0.27 * Math.sin(2 * angle + 0.31) + 0.19 * Math.sin(3 * angle + 0.762);
    const band = this.wind - this.flow;
    const press =
      0.358 * thrum +
      0.443 * knock +
      0.29 * ticking +
      0.427 * inhale +
      0.297 * this.pressure * shaft +
      whistle +
      band * (0.086 * load + 0.245 * charge + 0.743 * relief);
    const cut = this.crossover.ring(out);
    const chest = this.mid.ring(out);
    const rasp = this.tip.ring(out * (1 + this.flow * 0.62));
    const hollow = this.rear.ring(out);
    const wave = 0.551 * cut + 0.44 * chest + 0.289 * rasp + 0.344 * hollow;
    this.turbo += this.filter * (wave - this.turbo);
    this.plume = out > 0 ? out : this.plume * (1 - 0.162 * this.smooth);
    const rough =
      (this.turbo + 0.289 * rasp * heat) * (1 + 0.227 * this.flow) +
      this.flow * this.plume * (0.115 + 0.167 * load);

    const front = Math.tanh(1.17 * press);
    const rear = Math.tanh(1.59 * rough);
    this.engineMean += this.highPass * (front - this.engineMean);
    this.pipeMean += this.highPass * (rear - this.pipeMean);
    this.engine = 0.231 * (front - this.engineMean);
    this.exhaust = 0.213 * (rear - this.pipeMean);
  }
}
