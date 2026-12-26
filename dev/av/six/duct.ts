// A lossy pipe returns a fraction of the last pressure front. Each junction
// has a separate wall loss and travel time estimated at running temperature.
class Tube {
  private readonly samples;
  private index = 0;
  private wall = 0;
  constructor(
    rate: number,
    ms: number,
    private readonly feedback: number,
    private readonly damping: number,
  ) {
    this.samples = new Float32Array(Math.round((rate * ms) / 1000));
  }
  step(p: number) {
    this.wall += (this.samples[this.index]! - this.wall) * this.damping;
    this.samples[this.index] = p + this.wall * this.feedback;
    if (++this.index === this.samples.length) this.index = 0;
    return this.wall;
  }
}
const tau = 2 * Math.PI;
export class Duct {
  readonly a;
  readonly b;
  readonly intake;
  readonly mouth;
  readonly silencer;
  private readonly inv;
  private readonly torque;
  private rpm = 1000;
  private gas = 0;
  private angle = 0;
  private stroke = 0;
  private valve = 0;
  private pulse = 0;
  private hiss = 0;
  private tube = 0;
  private flutter = 0;
  private arc = 0;
  private slow = 0;
  private rough = 0;
  private grain = 0;
  private spin = 0;
  private seed = 747;
  private tailDC = 0;
  private airDC = 0;
  private charge = 0;
  private release = 0;
  exhaust = 0;
  engine = 0;

  constructor(
    rate: number,
    private readonly mid: boolean,
  ) {
    this.inv = 1 / rate;
    this.a = new Tube(rate, mid ? 2.88 : 4.6, -0.55, mid ? 0.43 : 0.26);
    this.b = new Tube(rate, mid ? 3.35 : 4.82, -0.5, mid ? 0.46 : 0.27);
    this.intake = new Tube(rate, mid ? 1.69 : 2.13, 0.54, 0.51);
    this.mouth = new Tube(rate, mid ? 1.11 : 1.43, 0.48, 0.47);
    this.silencer = new Tube(rate, mid ? 6.7 : 11.4, 0.56, 0.25);
    this.torque = mid ? [1.14, 0.68, 1.28, 0.8, 1.05, 0.75] : [1.07, 0.91, 0.98, 0.93, 1.08, 0.95];
  }

  sample(speed: number, load: number, boost: number, vent: number) {
    const dt = this.inv;
    this.rpm += (speed - this.rpm) * dt * 151;
    this.gas += (load - this.gas) * dt * 109;
    this.charge += (boost - this.charge) * dt * 88;
    this.release += (vent - this.release) * dt * 232;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const n = this.seed / 2147483648;
    this.grain += dt * 19300 * (n - this.grain);
    this.rough += dt * 3260 * (this.grain - this.rough);
    this.slow += dt * 260 * (n - this.slow);
    const squall = this.grain - this.rough;
    const t = this.rpm / 8000;
    this.angle += ((dt * this.rpm) / 20) * (1 + this.slow * 0.082 + this.flutter);
    const throttle = 0.29 + 0.71 * this.gas;
    if (this.angle >= 1) {
      this.angle--;
      this.stroke = (this.stroke + 1) % 6;
      this.flutter = n * (0.013 - 0.008 * t);
      const shot = this.torque[this.stroke]! * (1 + 0.17 * n);
      this.pulse = shot * throttle;
      this.valve = shot * (0.19 + this.gas * 0.81);
    }
    const sign = this.stroke % 2;
    const x = this.angle;
    const front = this.pulse * (Math.exp(-x * 13) - Math.exp(-x * 60));
    const jet = (front + 0.11 * this.pulse) * (0.9 + this.rough * 0.84 + this.slow * 0.48);
    const a = this.a.step(sign ? 0 : jet),
      b = this.b.step(sign ? jet : 0);
    const direct = 1.4 * (front - 0.048 * this.pulse);
    const bass = this.silencer.step((a + b) * 0.53 + direct * 0.18);
    const alternation = Math.sin((sign + x) * Math.PI + 0.45);
    const crank =
      0.38 * Math.sin(tau * x) + 0.12 * Math.sin(2 * tau * x + 0.41) + 0.07 * Math.cos(tau * 3 * x);
    const rattle = alternation * (this.mid ? 0.38 : 0.16);
    const back =
      1.06 * a +
      (this.mid ? 0.7 : 0.92) * b +
      direct * 0.58 +
      bass * 0.83 +
      (crank + rattle) * this.pulse;
    this.tube += (back - this.tube) * dt * (this.mid ? 12500 : 6850);

    const high = this.mid ? Math.min(1, Math.max(0, (this.rpm - 5750) / 130)) : 0;
    const open = this.mid ? Math.min(1, Math.max(0, (this.rpm - 4730) / 160)) : 0;
    const lift = x < 0.38 ? 0 : Math.exp(-18 * (x - 0.38));
    const inlet = this.valve * lift * (0.9 + 0.6 * squall);
    const chamber = this.intake.step(inlet * (sign && this.mid ? 0.43 : 1));
    const runner = this.mouth.step(inlet);
    this.hiss += (squall - this.hiss) * dt * 8040;
    this.spin += dt * (1010 + 2180 * this.charge + 8 * this.slow);
    if (this.spin >= 1) this.spin--;
    this.arc += (this.mid ? 1 : 0) * dt * 18 * (high - this.arc);
    const whistle =
      (0.061 + 0.023 * Math.cos(this.spin * 2 * tau)) * Math.sin(this.spin * tau) * this.charge;
    const rush =
      (this.hiss + 0.7 * this.rough) * (this.charge * 0.29 + this.gas * t * 0.31) +
      (squall + this.hiss) * this.release * (0.47 + this.slow) +
      whistle;
    const draw =
      chamber * (0.8 - 0.4 * open) +
      runner * (0.27 + 0.52 * open + 0.49 * this.arc) +
      (inlet - 0.05) * (0.22 + 0.53 * this.arc);
    const output = Math.tanh(1.9 * this.tube);
    const underhood = Math.tanh(
      draw + (0.2 * crank + 0.4 * rattle) * throttle + 0.07 * lift + rush,
    );
    this.tailDC += dt * 193 * (output - this.tailDC);
    this.airDC += dt * 184 * (underhood - this.airDC);
    this.exhaust = 0.221 * (output - this.tailDC);
    this.engine = 0.196 * (underhood - this.airDC);
  }
}
