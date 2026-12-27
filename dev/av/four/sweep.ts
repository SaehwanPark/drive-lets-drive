const tau = 2 * Math.PI;
export class Sweep {
  private theta = 0;
  private shaft = 0;
  private air = 0;
  private fast = 0;
  private seed = 1;
  private charge = 0;
  private level = 0;
  engine = 0;
  exhaust = 0;
  constructor(private readonly rate: number) {}
  sample(rpm: number, load: number, boost: number, relief: number) {
    const dt = 1 / this.rate;
    this.theta += (tau * rpm * dt) / 120;
    if (this.theta >= tau) this.theta -= tau;
    this.charge += (boost - this.charge) * dt * 37;
    this.level += (load - this.level) * dt * 123;
    this.shaft += tau * dt * (617 + rpm * 0.089 + 1135 * this.charge);
    if (this.shaft >= tau) this.shaft -= tau;
    this.seed = (Math.imul(this.seed, 214013) + 2531011) | 0;
    const x = this.seed / 2147483648;
    this.fast += (x - this.fast) * dt * 16987;
    this.air += (x - this.air) * dt * 1734;
    const a = this.theta;
    const core = Math.sin(4 * a) + 0.26 * Math.sin(8 * a - 0.82) + 0.156 * Math.sin(12 * a + 0.31);
    const path =
      0.194 * Math.sin(2 * a + 0.537) + 0.087 * Math.sin(6 * a - 0.09) + 0.057 * Math.sin(a - 0.21);
    const throat = (this.fast - this.air) * (0.14 + this.charge * 0.28 + relief * 0.86);
    this.exhaust =
      0.28 * Math.tanh((0.47 + 0.38 * this.level + 0.21 * this.charge) * (core + path));
    this.engine =
      0.21 *
      Math.tanh(
        (0.35 + 0.51 * this.level) * (core + path + 0.13 * Math.sin(16 * a)) +
          throat +
          this.charge * 0.077 * Math.sin(this.shaft),
      );
  }
}
