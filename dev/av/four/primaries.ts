import { Resonance } from '../../../src/audio/motor/combustion';

// Route each pulse through one of the two secondary tubes before combining.
export class Primaries {
  private readonly head;
  private readonly bell;
  private readonly primary;
  private readonly secondary;
  private rpm = 900;
  private demand = 0;
  private tick = 0;
  private clock = 0;
  private swirl = 0;
  private seed = 813;
  engine = 0;
  exhaust = 0;
  constructor(private rate: number) {
    this.head = new Resonance(rate, 2310, 0.0013);
    this.bell = new Resonance(rate, 945, 0.0017);
    this.primary = new Resonance(rate, 470, 0.0031);
    this.secondary = new Resonance(rate, 288, 0.0048);
  }
  sample(target: number, load: number) {
    this.rpm += ((target - this.rpm) * 150) / this.rate;
    this.demand += ((load - this.demand) * 136) / this.rate;
    this.seed = (Math.imul(this.seed, 1103515245) + 12345) | 0;
    this.swirl += (this.seed / 2147483648 - this.swirl) * 0.23;
    const old = this.tick;
    this.tick += this.rpm / (30 * this.rate);
    const fire = this.tick >= 1;
    if (fire) {
      this.tick -= 1;
      this.clock = (this.clock + 1) & 3;
    }
    const fireAngle = 2 * Math.PI * this.tick;
    const pressure =
      (0.28 + 0.72 * this.demand) *
      (1 + 0.059 * (this.clock % 2 === 0 ? 1 : -1) + this.swirl * 0.046);
    const advance = ((this.clock % 2 === 0 ? 0 : 0.00029) * this.rpm) / 30;
    const event = this.tick >= advance && (fire || old < advance);
    const inlet = this.bell.ring((old < 0.56 && this.tick >= 0.56 ? 1 : 0) * this.demand);
    const valve = this.head.ring(
      (old < 0.28 && this.tick >= 0.28 ? 1 : 0) * (0.52 + pressure * 0.15),
    );
    const note = 0.09 * Math.sin(2 * fireAngle) + 0.25 * Math.sin(4 * fireAngle + 0.8);
    this.engine =
      0.154 *
      Math.tanh(
        inlet * 0.52 +
          valve * 0.65 +
          pressure * note +
          this.demand * this.swirl * (0.53 + 0.31 * Math.cos(fireAngle)),
      );
    this.exhaust =
      0.178 *
      Math.tanh(
        0.42 * this.primary.ring(event ? pressure : 0) +
          0.45 * this.secondary.ring(fire ? pressure : 0) +
          pressure * (Math.sin(fireAngle) + 0.39 * Math.sin(2 * fireAngle + 0.83)),
      );
  }
}
