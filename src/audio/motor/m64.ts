import { Resonance } from './combustion';
import { M64Exhaust } from './m64-exhaust';

const tau = 2 * Math.PI;
const sequence = [1, 6, 2, 4, 3, 5];
const strength = [1.018, 0.979, 1.023, 0.973, 1.01, 0.991];

// The selected Swiss 964 has the single-belt fan and the sports flywheel.
// Use the manual 964's 1.60 ratio and twelve blades as a working estimate
// for M64/03. The uninsulated bulkhead also carries the light gear chatter.
export class M64 {
  engine = 0;
  exhaust = 0;
  private readonly pipes;
  private readonly rate;
  private readonly fin;
  private readonly rocker;
  private readonly backlash;
  private readonly mounts;
  private readonly plenum;
  private readonly bridge;
  private readonly runner;
  private readonly chamber;
  private readonly throttle;
  private readonly transition;
  private readonly rush;
  private readonly breeze;
  private readonly bearing;
  private readonly highPass;
  private fan = 0;
  private crank = 0;
  private index = 5;
  private gas = 0;
  private rpm = 950;
  private flap = 0;
  private breath = 0;
  private wind = 0;
  private air = 0;
  private drift = 0;
  private last = 0;
  private hit = 0;
  private seed = 964360;
  private rattle = 0;
  private volume = 0;
  private mean = 0;
  private endMean = 0;
  constructor(rate: number) {
    this.rate = rate;
    this.pipes = new M64Exhaust(rate);
    const pole = (hz: number) => 1 - Math.exp((-tau * hz) / rate);
    this.throttle = pole(31);
    this.transition = pole(4.3);
    this.rush = pole(1110);
    this.breeze = pole(5460);
    this.bearing = pole(76);
    this.highPass = pole(22);
    this.rocker = new Resonance(rate, 2241, 0.00084);
    this.backlash = new Resonance(rate, 1357, 0.00104);
    this.fin = new Resonance(rate, 3497, 0.00056);
    this.mounts = new Resonance(rate, 97, 0.00817);
    this.chamber = new Resonance(rate, 773, 0.00206);
    this.plenum = new Resonance(rate, 207, 0.00489);
    this.bridge = new Resonance(rate, 342, 0.00303);
    this.runner = new Resonance(rate, 587, 0.00261);
  }
  sample(target: number, load: number) {
    this.rpm += this.throttle * (target - this.rpm);
    this.gas += this.throttle * (load - this.gas);
    this.volume += this.transition * (this.gas - this.volume);
    const heat = Math.min(1, this.rpm / 6800);
    // Approximate changeover of the two-stage resonance tract.
    this.flap += this.transition * (Math.min(1, Math.max(0, (this.rpm - 4590) / 650)) - this.flap);
    this.seed = (Math.imul(1664525, this.seed) + 1013904223) | 0;
    const random = this.seed / 2147483648;
    this.wind += this.rush * (random - this.wind);
    this.air += this.breeze * (random - this.air);
    this.drift += this.bearing * (this.wind - this.drift);

    const turn = this.rpm / (60 * this.rate);
    const old = this.crank;
    const next = old + 3 * turn * (1 + 0.012 * this.drift);
    const fire = next >= 1;
    this.crank = fire ? next - 1 : next;
    const idle = Math.max(0, 1 - (this.rpm - 950) / 895) * (1 - this.gas);
    if (fire) {
      this.index = (this.index + 1) % 6;
      const cylinder = sequence[this.index]!;
      // Twin plugs light one charge. Six events every two crank turns.
      this.hit =
        strength[cylinder - 1]! *
        (0.312 + 0.688 * this.gas) *
        (1 + (0.099 + 0.126 * idle) * random);
      this.rattle = idle * (0.144 + 0.8 * random) + 0.21 * Math.max(0, this.last - this.hit);
      this.last = this.hit;
    }
    if (old < 0.864 && next >= 0.864) {
      const residual = Math.max(0, this.volume - this.gas) * (0.28 + 0.3 * random);
      this.pipes.fire(sequence[this.index]!, this.hit + residual, heat, random);
    }
    const close = old < 0.617 && next >= 0.617;
    const tap = old < 0.29 && next >= 0.29;
    const charge = fire ? this.hit : 0;
    const induction = close ? this.hit : 0;
    const body = this.mounts.ring(charge);
    const bore = this.chamber.ring(charge);
    const knock = this.backlash.ring(tap ? this.rattle : 0);
    const valves = this.rocker.ring(tap ? 0.227 + 0.09 * random + 0.21 * this.gas : 0);
    const fast = this.air - this.wind;
    const slow = this.wind - this.drift;
    const fin = this.fin.ring((fire ? 0.196 + 0.24 * random : 0) + 0.08 * heat * fast);
    this.breath += this.rush * (this.gas * slow - this.breath);
    const long = this.plenum.ring(induction + 0.061 * this.breath);
    const short = this.runner.ring(induction + 0.124 * this.breath);
    const line = this.bridge.ring(charge + 0.052 * this.breath);
    const intake =
      (0.384 - 0.224 * this.flap) * long + 0.396 * line + (0.187 + 0.316 * this.flap) * short;
    // Shaft, blade passage, belt noise and turbulent air have separate
    // envelopes. The blower keeps moving on closed-throttle overrun.
    this.fan += turn * 1.6;
    if (this.fan >= 1) this.fan--;
    const angle = tau * this.fan;
    const shaft = Math.sin(angle);
    const fan =
      (0.053 + 0.16 * heat) *
      (0.45 * shaft +
        (0.411 + 0.123 * shaft) * Math.sin(12 * angle + 0.29 * this.drift) +
        1.83 * fast +
        0.96 * slow);
    const metal =
      (0.174 + 0.155 * idle) * body + 0.298 * bore + 0.239 * knock + 0.279 * valves + 0.339 * fin;
    const block = Math.tanh(1.21 * (intake + metal + fan + 0.31 * this.breath));
    const end = Math.tanh(1.18 * this.pipes.tick(heat, slow));
    this.mean += this.highPass * (block - this.mean);
    this.endMean += this.highPass * (end - this.endMean);
    this.engine = 0.206 * (block - this.mean);
    this.exhaust = 0.24 * (end - this.endMean);
  }
}
