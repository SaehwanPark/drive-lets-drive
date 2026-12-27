import { Resonance } from '../../../src/audio/motor/combustion';

// Test whether a coherent shaft with a strong alternating component is
// sufficient to separate the two layouts under matched shaft speed.
export class Orders {
  private phase = 0;
  private whine = 0;
  private velocity = 850;
  private air = 0;
  private seed = 24;
  engine = 0;
  exhaust = 0;
  constructor(
    private readonly rate: number,
    private readonly pressure: boolean,
  ) {}
  sample(speed: number, load: number, charge: number, relief: number) {
    this.velocity += ((speed - this.velocity) * 155) / this.rate;
    this.air += ((load - this.air) * 98) / this.rate;
    this.phase = (this.phase + this.velocity / 120 / this.rate) % 1;
    const q = this.phase * Math.PI * 6;
    const a = this.air;
    const f = Math.sin(q * 2 + 0.09 * Math.sin((q * 2) / 3));
    const ring = Math.sin(q * 4 + 0.3 * Math.sin(q * 2));
    const pipes = Math.sin(q * 3 + 0.12 * Math.sin(q / 3)) + 0.46 * Math.sin(q * 7);
    const voice = 0.2 * Math.sin(q) + f;
    this.whine = (this.whine + (870 + 2290 * charge) / this.rate) % 1;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const turbine =
      Math.sin(this.whine * 2 * Math.PI) * charge * 0.014 +
      ((relief * this.seed) / 2147483648) * 0.085;
    this.engine =
      (0.016 + a * 0.052) * (ring * 0.81 + pipes * 0.45) +
      (this.pressure ? turbine : 0.056 * a * Math.sin(q * 10 + 0.52 * Math.sin(q * 6)));
    this.exhaust =
      (0.054 + a * 0.092) *
      (voice +
        (this.pressure ? 0.63 : 0.25) * Math.sin(q) +
        0.23 * ring +
        (this.pressure ? 0.19 : 0.62) * pipes);
  }
}

// Test independent bank returns and intake coloration without a direct tone.
export class Reflection {
  private phase = 0;
  private event = 0;
  private speed = 930;
  private pedal = 0;
  private seed = 16841;
  private readonly pipe;
  private readonly body;
  private readonly paired;
  private readonly intake;
  private readonly noise;
  engine = 0;
  exhaust = 0;
  constructor(
    private readonly rate: number,
    private readonly pressure: boolean,
  ) {
    this.pipe = new Resonance(rate, pressure ? 184 : 327, 0.0041);
    this.body = new Resonance(rate, pressure ? 354 : 641, 0.0019);
    this.paired = new Resonance(rate, pressure ? 113 : 159, 0.007);
    this.intake = new Resonance(rate, pressure ? 520 : 1042, 0.0026);
    this.noise = new Resonance(rate, pressure ? 2330 : 2850, 0.00071);
  }
  sample(rpm: number, load: number, charge: number, relief: number) {
    this.speed += ((rpm - this.speed) * 210) / this.rate;
    this.pedal += ((load - this.pedal) * 86) / this.rate;
    this.phase += this.speed / 20 / this.rate;
    let pulse = 0;
    if (this.phase >= 1) {
      this.phase -= 1;
      this.event = (this.event + 1) % 6;
      pulse = 0.86 + 0.14 * Math.cos(this.event * 2.2);
    }
    const alt = this.event % 2 ? 1 : -1;
    this.seed = (Math.imul(1103515245, this.seed) + 12345) | 0;
    const air = this.seed / 2147483648;
    const flow = this.pedal;
    const noise = this.noise.ring(
      (0.034 * flow + 0.16 * relief + 0.014 * charge) * air + 0.15 * pulse,
    );
    const intake = this.intake.ring(pulse * (1 + 0.18 * alt));
    this.engine = 0.045 * noise + (0.013 + 0.087 * flow) * intake;
    this.exhaust =
      (0.038 + 0.059 * flow) *
      (this.pipe.ring(pulse) +
        this.body.ring(pulse) * 0.62 +
        this.paired.ring(pulse * alt) * (this.pressure ? 0.9 : 0.27));
  }
}
