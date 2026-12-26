import { Modes } from '../../../src/audio/motor/six';

export class Inertia extends Modes {
  private spool = 0;
  private quiet = 0;
  protected override collector(
    common: number,
    split: number,
    rpm: number,
    boost: number,
    dt: number,
  ) {
    this.spool += (boost - this.spool) * dt * (boost > this.spool ? 14 : 2.1);
    this.quiet += (split - this.quiet) * dt * (720 + 2200 * (1 - this.spool));
    const mass = 0.77 * this.spool * Math.min(1, rpm / 4400);
    return common + split * (1 - mass) + this.quiet * mass * 0.49;
  }
}
export { Modes as Collector };
