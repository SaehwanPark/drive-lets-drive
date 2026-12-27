import { Resonance } from '../../../src/audio/motor/combustion';

// Variable area: a short second tract meets the main stream above the middle of the range.
export class PortWindow {
  private readonly intake;
  private readonly throat;
  private readonly cover;
  private readonly collector;
  private readonly adapt;
  private rev = 900;
  private phase = 0;
  private valve = 0;
  private fill = 0;
  private seed = 127;
  private flow = 0;
  engine = 0;
  exhaust = 0;
  constructor(private rate: number) {
    this.intake = new Resonance(rate, 760, 0.0026);
    this.throat = new Resonance(rate, 1420, 0.0017);
    this.cover = new Resonance(rate, 3090, 0.00074);
    this.collector = new Resonance(rate, 171, 0.004);
    this.adapt = 1 - Math.exp(-1 / (0.006 * rate));
  }
  sample(rpm: number, load: number) {
    this.rev += (rpm - this.rev) * this.adapt;
    this.fill += (load - this.fill) * this.adapt;
    const access = Math.min(1, Math.max(0, (this.rev - 4000) / 400));
    this.valve += (access - this.valve) * this.adapt * 0.24;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    this.flow += (this.seed / 2147483648 - this.flow) * 0.3;
    const previous = this.phase;
    let next = previous + this.rev / (30 * this.rate);
    const fire = next >= 1;
    if (fire) next -= 1;
    this.phase = next;
    const a = next * 2 * Math.PI;
    const intake = previous < 0.26 && next >= 0.26;
    const click = previous < 0.88 && next >= 0.88;
    const window = 0.5 - 0.5 * Math.cos(a - 0.4);
    const pressure = 0.29 + 0.71 * this.fill;
    const main = this.intake.ring(intake ? this.fill : 0);
    const second = this.throat.ring(intake ? this.valve * this.fill : 0);
    const tappet = this.cover.ring(click ? 0.61 + this.flow : 0);
    this.engine =
      0.14 *
      Math.tanh(
        0.65 * main +
          0.71 * second +
          0.55 * tappet +
          window * this.flow * this.fill * (0.45 + this.valve) +
          pressure * 0.29 * Math.sin(3 * a),
      );
    const pulse = this.collector.ring(fire ? pressure : 0);
    this.exhaust =
      0.184 *
      Math.tanh(
        0.41 * pulse +
          pressure * (Math.sin(a) + 0.31 * Math.sin(2 * a + 0.83) + 0.11 * Math.sin(4 * a)),
      );
  }
}
