import { RearSix } from '../../../src/audio/motor/rear-six';

// A compressible column at the centre of each bank. Open the connection
// between banks progressively above the torque peak.
export class Columns extends RearSix {
  private readonly pipe;
  private position = 0;
  private wall = 0;
  private side = 0;
  private filter = 0;
  private edge = 0;
  constructor(rate: number, turbo: boolean) {
    super(rate, turbo);
    this.pipe = new Float32Array(Math.round(rate * (turbo ? 0.0033 : 0.0015)));
  }
  protected override tract(push: number, inlet: number, hiss: number) {
    const opening = Math.max(0, Math.min(1, (this.rpm - 3800) / 3400));
    const dt = this.inv;
    const back = this.pipe[this.position]!;
    this.wall += dt * 10600 * (back - this.wall);
    this.side += dt * 6290 * (this.wall - this.side);
    const flow = this.air * (1 - 0.34 * opening);
    this.pipe[this.position] = inlet * (1 + 0.46 * flow) - this.wall * (this.turbo ? 0.39 : 0.67);
    if (++this.position === this.pipe.length) this.position = 0;
    const reflected = this.turbo ? this.side : this.wall + 0.67 * (this.wall - this.side);
    this.filter += dt * (this.turbo ? 4910 : 13300) * (this.engine - this.filter);
    this.edge += dt * (this.turbo ? 5850 : 10200) * (this.exhaust - this.edge);
    const tone = Math.tanh(2.3 * (this.engine + this.exhaust));
    const breath = Math.tanh(2.2 * (reflected + 0.27 * push + 0.041 * hiss));
    const output = this.turbo
      ? 0.088 * breath
      : 0.195 * breath + 0.054 * Math.sin(4 * Math.PI * this.event);
    this.engine = this.filter + output * (0.61 + 0.39 * this.air) + 0.044 * tone;
    this.exhaust = this.edge + 0.71 * output + 0.035 * tone;
  }
}
