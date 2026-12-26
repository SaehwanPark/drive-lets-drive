// Each cylinder excites a bank of modes. The exhaust and intake carry
// independent delays at throttle closure and return to a common shaft.
import { Resonance } from './combustion';
const tau = 2 * Math.PI;
export class Modes {
  private readonly low;
  private readonly box;
  private readonly pipe;
  private readonly short;
  private readonly runner;
  private readonly metal;
  private readonly vent;
  private readonly bank;
  private readonly inv;
  private rpm = 900;
  private flow = 0;
  private fuel = 0;
  private turbo = 0;
  private pressure = 0;
  private cam = 0;
  private shutter = 0;
  private crank = 0;
  private seed = 3601;
  private soft = 0;
  private air = 0;
  private casing = 0;
  private rough = 0;
  private shot = 0;
  private lag = 0;
  private flutter = 0;
  private mean = 0;
  private meanAir = 0;
  private rotor = 0;
  private other = 0;
  private readonly spread = [1.03, 0.93, 1.07, 0.96, 0.88, 1.04];
  engine = 0;
  exhaust = 0;
  constructor(
    rate: number,
    private readonly mid: boolean,
  ) {
    this.inv = 1 / rate;
    this.low = new Resonance(rate, mid ? 119 : 93, 0.012);
    this.box = new Resonance(rate, mid ? 276 : 192, 0.0057);
    this.pipe = new Resonance(rate, mid ? 450 : 346, 0.0031);
    this.short = new Resonance(rate, mid ? 1323 : 872, 0.0016);
    this.runner = new Resonance(rate, mid ? 615 : 538, 0.0027);
    this.metal = new Resonance(rate, mid ? 2944 : 2365, 0.0011);
    this.vent = new Resonance(rate, mid ? 1840 : 1520, 0.00068);
    this.bank = new Resonance(rate, mid ? 212 : 127, 0.0068);
  }
  // Merge the two turbine outlets. The common pressure passes through
  // while the shorter, alternating return loses level into the collector.

  private last = 0;
  private path = 0;
  protected collector(common: number, split: number, rpm: number, _boost: number, dt: number) {
    this.path += (split - this.path) * dt * 870;
    this.last += (this.path - this.last) * dt * 870;
    const open = Math.min(1, Math.max(0, (rpm - 2700) / 2600));
    return common + split * (1 - 0.44 * open) + 0.19 * open * this.last;
  }
  sample(speed: number, load: number, boost: number, vent: number) {
    const dt = this.inv;
    this.rpm += (speed - this.rpm) * dt * 180;
    this.fuel += (load - this.fuel) * dt * 142;
    this.flow += (load - this.flow) * dt * (this.mid ? 57 : 96);
    this.turbo += (boost - this.turbo) * dt * 72;
    this.pressure += (vent - this.pressure) * dt * 135;
    this.cam += ((this.rpm >= 5800 && this.mid ? 1 : 0) - this.cam) * dt * 37;
    this.shutter += ((this.rpm >= 4800 && this.mid ? 1 : 0) - this.shutter) * dt * 44;

    this.seed = (Math.imul(1103515245, this.seed) + 12345) | 0;
    const noise = this.seed / 2147483648;
    this.soft += (noise - this.soft) * dt * 230;
    this.rough += (noise - this.rough) * dt * 3000;
    this.air += (noise - this.air) * dt * 11500;
    const speedRatio = this.rpm / 8000;
    const previous = this.crank;
    const next = this.crank + ((this.rpm * dt) / 20) * (1 + 0.062 * this.soft + this.lag);
    this.crank = next >= 6 ? next - 6 : next;
    const strike = Math.floor(previous) !== Math.floor(next);
    const breath = Math.floor(previous + 0.42) !== Math.floor(next + 0.42);
    const tick = Math.floor(previous + 0.83) !== Math.floor(next + 0.83);
    const odd = Math.floor(this.crank) % 2;
    const balance = odd ? -1 : 1;
    if (strike) {
      this.lag = noise * (0.016 - 0.012 * speedRatio);
      this.flutter = 0.56 * this.flutter + 0.44 * noise;
      this.shot = this.spread[Math.floor(this.crank)]! * (1 + 0.19 * noise + 0.18 * this.flutter);
    }
    const amplitude = this.shot * (0.38 + 0.62 * this.fuel);
    const pulse = strike ? amplitude : 0;
    const burst = breath ? this.shot * (this.mid && odd ? 0.7 : 1) : 0;
    const air = this.air - this.rough;
    const coarse = this.rough - this.soft;
    const tail =
      this.low.ring(pulse) +
      0.66 * this.box.ring(pulse) +
      0.45 * this.pipe.ring(pulse + 0.012 * coarse * this.fuel);
    const uneven = this.bank.ring(pulse * balance);
    const intake = this.runner.ring(burst + 0.011 * coarse);
    const top = this.short.ring(burst + 0.021 * air);
    const valvetrain = this.metal.ring(tick ? 0.68 + noise * 0.32 : 0);
    const ventNoise = this.vent.ring(0.048 * air);
    const angle = tau * this.crank;
    const main =
      Math.sin(angle) + 0.37 * Math.sin(2 * angle - 0.47) + 0.17 * Math.sin(3 * angle + 0.96);
    const half = Math.sin(angle * 0.5 + 0.3) + 0.26 * Math.sin(angle * 1.5);
    const rasp = coarse * (0.45 + 0.33 * Math.sin(angle)) * this.flow;
    const throb = amplitude * (0.5 * main + (this.mid ? 0.38 : 0.135) * half);
    const ex = this.mid
      ? 0.43 * tail + 0.25 * uneven + throb + rasp
      : this.collector(
          0.43 * tail + amplitude * 0.5 * main + rasp,
          0.076 * uneven + amplitude * 0.135 * half,
          this.rpm,
          this.turbo,
          dt,
        );
    const muffled = Math.tanh(ex * (this.mid ? 1.19 : 1.38));
    this.mean += dt * 215 * (muffled - this.mean);
    this.exhaust = 0.217 * (muffled - this.mean);
    this.rotor = (this.rotor + dt * (990 + 2110 * this.turbo + noise * 80)) % 1;
    this.other = (this.other + dt * (1028 + 2214 * this.turbo + noise * 117)) % 1;
    const whir =
      this.turbo *
      (0.057 * Math.sin(tau * this.rotor) + 0.042 * Math.sin(tau * this.other) + air * 0.4);
    const dump =
      this.pressure * (0.48 * air + 0.84 * coarse + ventNoise * 1.53) * (0.87 + this.soft);
    const strain =
      this.flow *
      (0.37 * intake * (1 - 0.36 * this.shutter) +
        top * (0.12 + 0.21 * this.shutter + 0.4 * this.cam));
    const airbox = this.flow * (0.13 + 0.27 * speedRatio + 0.36 * this.cam) * air;
    this.casing +=
      dt * 12450 * (0.21 * throb + 0.14 * valvetrain + strain + airbox + whir + dump - this.casing);
    const front = Math.tanh(this.casing * 1.43);
    this.meanAir += dt * 218 * (front - this.meanAir);
    this.engine = 0.231 * (front - this.meanAir);
  }
}
