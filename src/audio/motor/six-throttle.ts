import { Resonance } from './combustion';

const tau = 2 * Math.PI;
const ramp = (x: number) => Math.min(1, Math.max(0, x));

// Six short inlet tracts, two switched resonance volumes and an alternate
// bank every 120°. Port lengths, valve schedules and damping are estimates.
// This voice is driven entirely by the existing speed and load envelopes.
export class SixThrottle {
  engine = 0;
  exhaust = 0;
  private readonly step;
  private readonly follow;
  private readonly gate;
  private readonly noise;
  private readonly air;
  private readonly dc;
  private readonly long;
  private readonly middle;
  private readonly short;
  private readonly tappet;
  private readonly head;
  private readonly port;
  private readonly sump;
  private readonly sumpMode;
  private readonly left;
  private readonly right;
  private readonly can;
  private readonly weights = [1.01, 0.984, 0.953, 1.05, 1.028, 0.948];
  private speed = 850;
  private fill = 0;
  private low = 0;
  private high = 0;
  private phase = 0;
  private index = 0;
  private charge = 1;
  private seed = 3996102;
  private flow = 0;
  private breath = 0;
  private average = 0;
  private idle = 0;
  private pressure = 0;
  private centre = 0;

  constructor(rate: number) {
    this.step = 1 / (20 * rate);
    const pole = (hz: number) => 1 - Math.exp((-tau * hz) / rate);
    this.follow = pole(49);
    this.gate = pole(6.5);
    this.noise = pole(5290);
    this.air = pole(1590);
    this.dc = pole(34);
    this.long = new Resonance(rate, 385, 0.00226);
    this.middle = new Resonance(rate, 674, 0.00145);
    this.short = new Resonance(rate, 1230, 0.00102);
    this.tappet = new Resonance(rate, 3763, 0.00061);
    this.head = new Resonance(rate, 2382, 0.00081);
    this.port = new Resonance(rate, 574, 0.00116);
    this.sumpMode = new Resonance(rate, 172, 0.00429);
    this.sump = new Resonance(rate, 114, 0.00461);
    this.left = new Resonance(rate, 1574, 0.00124);
    this.right = new Resonance(rate, 1637, 0.00121);
    this.can = new Resonance(rate, 234, 0.00257);
  }

  sample(rpm: number, demand: number) {
    this.speed += this.follow * (rpm - this.speed);
    this.fill += this.follow * (demand - this.fill);
    const rev = ramp((this.speed - 1500) / 7500);
    const gas = this.fill;
    const open = ramp(2.7 * gas - 0.15);
    this.low += this.gate * (open * ramp((this.speed - 4210) / 880) - this.low);
    this.high += this.gate * (open * ramp((this.speed - 6680) / 740) - this.high);
    this.seed = (Math.imul(1664525, this.seed) + 1013904223) | 0;
    const scatter = this.seed / 2147483648;
    this.flow += this.noise * (scatter - this.flow);
    this.breath += this.air * (this.flow - this.breath);
    this.average += this.dc * (this.breath - this.average);
    const hiss = this.flow - this.breath,
      rush = this.breath - this.average;
    const before = this.phase;
    this.phase += this.speed * this.step * (1 + this.idle * (0.012 - rev * 0.009));
    let firing = 0;
    if (this.phase >= 1) {
      this.phase -= 1;
      this.index = (this.index + 1) % 6;
      this.idle = scatter;
      this.charge = this.weights[this.index]! * (1 + scatter * (0.135 - 0.069 * gas));
      firing = this.charge;
    }
    // Stagger the valve events relative to combustion. The pressure waves
    // decay continuously, even when their butterfly is closed.
    const induction = before < 0.27 && this.phase >= 0.27 ? this.charge : 0;
    const close = before < 0.816 && this.phase >= 0.816 ? 1 + scatter * 0.29 : 0;
    const gulp = induction + 0.049 * rush * gas;
    const intake =
      this.long.ring(gulp) * (1 - this.low) +
      this.middle.ring(gulp) * (this.low - this.high) +
      this.short.ring(gulp) * this.high;
    const cam = this.tappet.ring(close);
    const knock = this.head.ring(firing);
    const pulse = tau * this.phase;
    const half = Math.PI * (this.index + this.phase);
    const base = Math.sin(pulse);
    const row = Math.sin(half - 0.87);
    const first = Math.sin(2 * pulse - 0.56);
    const buzz = Math.sin(4 * pulse + 0.34);
    const pump = (0.5 + 0.5 * gas) * this.charge;
    const idle = 1 - ramp((this.speed - 1040) / 960);
    const draw = gas * (1 + 0.53 * base) * (0.225 * rush + 0.082 * hiss);
    const torque = 0.038 * row + 0.072 * base + 0.033 * first + 0.038 * rev * buzz;
    const crank =
      pump * torque +
      idle * (0.117 * this.sumpMode.ring(firing) + 0.041 * first) +
      0.181 * (0.32 + 0.68 * gas) * intake +
      (0.097 + 0.052 * rev + 0.059 * idle) * knock +
      (0.065 + 0.056 * rev) * cam +
      draw;
    this.pressure += this.dc * (crank - this.pressure);
    this.engine = 0.35 * Math.tanh((crank - this.pressure) / 0.35);

    // A slight difference in collector tuning survives the central box.
    // A pair of close outlets radiates from the centre of the rear apron.
    const delta = before < 0.132 && this.phase >= 0.132 ? this.charge : 0;
    const metal =
      this.left.ring(this.index % 2 === 0 ? delta : 0) +
      this.right.ring(this.index % 2 !== 0 ? delta : 0);
    const growl = this.sump.ring(firing);
    const body = this.can.ring(firing);
    const edge = this.port.ring(firing);
    const snarl =
      (0.143 + 0.183 * idle) * growl + 0.143 * body + 0.155 * edge + (0.126 + 0.154 * rev) * metal;
    const pipe = 0.055 * row + 0.123 * base + 0.067 * first + 0.038 * rev * buzz;
    const residual = (1 - gas) * (0.071 * growl + 0.067 * rush);
    const exit = pump * (pipe + snarl + 0.191 * rush + 0.092 * hiss * rev) + residual;
    this.centre += this.dc * (exit - this.centre);
    this.exhaust = 0.485 * Math.tanh((exit - this.centre) / 0.485);
  }
}
