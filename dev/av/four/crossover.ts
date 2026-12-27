import { Resonance } from '../../../src/audio/motor/combustion';

// Round trip pressure and a sign change at the open boundary.
class Duct {
  private samples;
  private index = 0;
  private memory = 0;
  constructor(rate: number, length: number) {
    this.samples = new Float32Array(Math.max(2, Math.round((rate * 2 * length) / 351)));
  }
  sample(incoming: number, reflection: number) {
    this.memory += (this.samples[this.index]! - this.memory) * 0.52;
    this.samples[this.index] = incoming + reflection * this.memory;
    if (++this.index === this.samples.length) this.index = 0;
    return this.memory;
  }
}

export class Crossover {
  private long;
  private short;
  private lower;
  private rim;
  private throttle = 0;
  private rpm = 850;
  private clock = 0;
  private signal = 0;
  private seed = 167;
  private air = 0;
  private bypass = 0;
  engine = 0;
  exhaust = 0;
  constructor(private rate: number) {
    this.long = new Duct(rate, 0.327);
    this.short = new Duct(rate, 0.231);
    this.rim = new Resonance(rate, 2800, 0.001);
    this.lower = new Resonance(rate, 188, 0.0031);
  }
  sample(target: number, load: number) {
    this.throttle += ((load - this.throttle) * 144) / this.rate;
    this.rpm += ((target - this.rpm) * 218) / this.rate;
    const last = this.clock;
    const next = last + this.rpm / (120 * this.rate);
    this.clock = next >= 1 ? next - 1 : next;
    const cam = this.clock * 2 * Math.PI;
    const phi = cam * 4;
    const fire = Math.floor(4 * last) !== Math.floor(4 * next);
    const vent = Math.floor(4 * last + 0.35) !== Math.floor(4 * next + 0.35);
    this.seed = (Math.imul(this.seed, 1103515245) + 12345) | 0;
    this.air += (this.seed / 2147483648 - this.air) * 0.36;
    const mix = Math.min(1, Math.max(0, (this.rpm - 4000) / 400));
    this.bypass += ((mix * mix * (3 - 2 * mix) - this.bypass) * 45) / this.rate;
    const draw = Math.max(0, -Math.sin(phi)) * (1 + 0.63 * this.air) * this.throttle;
    const a = this.long.sample(draw, -0.74);
    const b = this.short.sample(draw * this.bypass, 0.55 - this.bypass * 1.21);
    const breath = a + 0.91 * b + 0.37 * draw;
    this.signal += ((breath - this.signal) * 205) / this.rate;
    const tap = this.rim.ring(vent ? 0.44 + this.air * 0.16 : 0);
    this.engine =
      0.17 *
      Math.tanh(
        0.62 * (breath - this.signal) +
          tap * 0.35 +
          this.throttle * (0.18 * Math.sin(3 * phi + 0.51) + 0.31 * this.air),
      );
    const amplitude =
      (0.28 + 0.72 * this.throttle) * (1 + 0.087 * Math.cos(cam) + 0.11 * Math.sin(cam * 2));
    const collector = this.lower.ring(fire ? amplitude : 0);
    const gas =
      amplitude *
      (Math.sin(phi) +
        0.42 * Math.sin(2 * phi + 0.4) +
        0.16 * Math.sin(5 * phi + 0.61) +
        this.air * 0.093);
    this.exhaust = 0.169 * Math.tanh(gas + collector * 0.37);
  }
}
