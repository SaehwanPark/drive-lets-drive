import { RearSix } from './rear-six';
import { Resonance } from './combustion';

// The body transfers the crank to the cabin through the mounts and
// shields the driver from the rear turbines. The atmospheric six has a
// much shorter path from the valve edge through the individual horns.
export class Poppet extends RearSix {
  private flange = 0;
  private plenum = 0;
  private casing = 0;
  private bell = 0;
  private readonly mouth;
  private readonly core;
  private readonly cone;
  constructor(rate: number, turbo: boolean) {
    super(rate, turbo);
    this.mouth = new Resonance(rate, 1470, 0.0014);
    this.core = new Resonance(rate, 663, 0.00182);
    this.cone = new Resonance(rate, 2310, 0.0011);
  }
  protected override tract(push: number, inlet: number, hiss: number) {
    const a = this.event * 2 * Math.PI;
    const open = 0.39 + this.air * 0.61;
    const dt = this.inv;
    this.flange += dt * 12400 * (this.exhaust - this.flange);
    const drive = Math.sin(a) + 0.38 * Math.sin(a * 2 + 0.49) + 0.18 * Math.sin(1.5 * a - 0.27);
    if (this.turbo) {
      this.plenum += dt * 3410 * (this.engine - this.plenum);
      this.casing += dt * 6860 * (this.exhaust - this.casing);
      const low = this.core.ring(push);
      this.engine =
        this.plenum +
        open * 0.061 * (drive + 0.061 * Math.sin(0.5 * a)) +
        0.01 * low +
        0.022 * this.bleed * hiss;
      this.exhaust = this.casing + open * 0.051 * (drive + 0.154 * Math.sin(0.5 * a)) + 0.018 * low;
      return;
    }
    const high = Math.max(0, Math.min(1, (this.rpm - 4600) / 1050));
    const short = Math.max(0, Math.min(1, (this.rpm - 6500) / 950));
    const mid = this.core.ring(push);
    const valve = this.mouth.ring(inlet + 0.022 * hiss);
    const edge = this.cone.ring(push + 0.023 * hiss);
    const path = (1 - high) * mid + high * (1 - short) * valve + short * edge;
    this.plenum += dt * 8710 * (this.engine - this.plenum);
    const breathe = 0.34 * path + 0.21 * hiss;
    this.bell += dt * 96 * (0.34 * path - this.bell);
    const throat =
      Math.sin(3 * a + 0.31) + 0.92 * Math.sin(4 * a + 0.26) + 0.71 * Math.sin(5 * a + 0.67);
    const sharp = 0.057 * throat + 0.029 * Math.sin(a * 1.5 - 0.27);
    this.engine = this.plenum + open * (sharp + 0.14 * (breathe - this.bell));
    this.exhaust = this.flange + open * (1.58 * sharp + 0.079 * breathe);
  }
}
