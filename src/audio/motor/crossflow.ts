import { Resonance } from './combustion';

const tau = 2 * Math.PI;
// A transverse four. Short runners continue to ring during overrun. The
// long lobe opens only under load. The next exhaust valve still opens on
// the same angle even if the rocker pin moves during that intake event.
export class Crossflow {
  private readonly bottom;
  private readonly runner;
  private readonly chamber;
  private readonly valve;
  private readonly fork;
  private readonly resonator;
  private readonly step;
  private readonly event = [0.92, 1.07, 1.04, 0.97];
  private angle = 0;
  private gas = 0;
  private high = false;
  private pin = 0;
  private lobe = 0;
  private speed = 860;
  private seed = 28945;
  private puff = 1;
  private wind = 0;
  private wobble = 0;
  private pulse = 0;
  private mean = 0;
  private chase = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number) {
    this.bottom = new Resonance(rate, 161, 0.0049);
    this.runner = new Resonance(rate, 677, 0.00245);
    this.chamber = new Resonance(rate, 1515, 0.00197);
    this.valve = new Resonance(rate, 3150, 0.00077);
    this.fork = new Resonance(rate, 935, 0.00147);
    this.resonator = new Resonance(rate, 411, 0.0036);
    this.step = 1 / rate;
  }
  sample(target: number, demand: number) {
    const dt = this.step;
    this.speed += (target - this.speed) * dt * 156;
    this.gas += (demand - this.gas) * dt * 112;
    this.chase += (this.gas - this.chase) * dt * 11;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const x = this.seed / 2147483648;
    this.wind += (x - this.wind) * dt * 12760;
    this.wobble += (this.wind - this.wobble) * dt * 355;
    // Hysteresis is audible on release and prevents chatter near a shift.
    if (this.high) {
      if (this.speed < 4890 || this.gas < 0.35) this.high = false;
    } else if (this.speed > 5190 && this.gas > 0.54) this.high = true;
    this.pin += (Number(this.high) - this.pin) * dt * 37;
    const a = this.angle;
    const b = a + ((this.speed * dt) / 30) * (1 + 0.062 * this.wobble);
    this.angle = b >= 4 ? b - 4 : b;
    const fire = Math.floor(a) !== Math.floor(b);
    const inlet = Math.floor(a + 0.67) !== Math.floor(b + 0.67);
    const close = Math.floor(a + 0.15) !== Math.floor(b + 0.15);
    if (inlet) this.lobe = this.pin;
    const level = 0.237 + 0.763 * this.gas;
    if (fire) {
      this.puff = this.event[Math.floor(this.angle)]! * (1 + x * (0.235 - 0.116 * this.gas));
      this.pulse = 0.42 * this.pulse + 0.58 * x;
    }
    const wave = tau * this.angle;
    const pumping = 1 - 0.39 * Math.cos(wave - 1.34);
    const surge = this.wind - this.wobble;
    const gulp = pumping * this.gas * this.puff;
    const open = this.runner.ring(inlet ? this.gas * this.puff : 0.05 * surge * gulp);
    const top = this.chamber.ring(inlet ? this.lobe * gulp : 0);
    const tick = this.valve.ring(close ? (0.52 + 0.48 * this.lobe) * (0.87 + 0.24 * x) : 0);
    const mass =
      Math.sin(wave) + 0.37 * Math.sin(2 * wave + 0.7) + 0.076 * Math.sin(0.5 * wave + 0.85);
    const flow = surge * gulp * (0.45 + 0.54 * this.lobe);
    this.engine =
      0.19 *
      Math.tanh(
        (0.58 - 0.34 * this.lobe) * open +
          0.89 * top +
          0.41 * tick +
          flow +
          (0.38 * mass + 0.155 * Math.sin(3 * wave + 0.2)) * level,
      );
    const body = fire ? this.puff * level : 0;
    const shell = this.bottom.ring(body);
    const collector = this.resonator.ring(body + 0.035 * surge * gulp);
    const rasp = this.fork.ring(body * (0.36 + 0.41 * this.lobe) + 0.09 * surge * gulp);
    const edge = Math.max(0, this.chase - this.gas);
    const knock = fire && x > 0.32 ? x * edge * 0.68 : 0;
    const gas = Math.tanh(
      (0.97 + 0.11 * this.pulse) * mass * level +
        0.29 * shell +
        0.23 * collector +
        0.27 * rasp +
        (0.04 + 0.24 * gulp) * this.wind +
        knock,
    );
    this.mean += (gas - this.mean) * dt * 155;
    this.exhaust = 0.175 * (gas - this.mean);
  }
}
