import { Poppet } from './six-intake';
import { Resonance } from './combustion';

// Thin-wall titanium resonances outlast each pressure front. Keep the
// rotor independent of crank speed through the lift.
export class Titanium extends Poppet {
  private readonly shim;
  private readonly tube;
  private speedRatio = 0;
  private spool = 0;
  private flutterPhase = 0;
  constructor(rate: number, turbo: boolean) {
    super(rate, turbo);
    this.shim = new Resonance(rate, 3050, 0.0007);
    this.tube = new Resonance(rate, 1840, 0.0011);
  }
  protected override tract(push: number, inlet: number, hiss: number) {
    super.tract(push, inlet, hiss);
    const dt = this.inv;
    this.speedRatio += (this.charge - this.speedRatio) * dt * 19;
    const spin = 0.12 + 0.88 * this.speedRatio;
    this.spool += dt * (1210 + 1690 * spin + 260 * hiss);
    this.spool -= Math.floor(this.spool);
    this.flutterPhase += dt * (27 + 24 * spin);
    this.flutterPhase -= Math.floor(this.flutterPhase);
    const whirr = Math.sin(2 * Math.PI * this.spool);
    const edge = this.tube.ring(push + 0.027 * hiss);
    const lash = this.shim.ring(inlet + 0.052 * hiss);
    this.engine +=
      0.012 * lash +
      0.006 * whirr * spin +
      this.bleed * hiss * 0.031 * (1 + 0.34 * Math.sin(this.flutterPhase * 2 * Math.PI));
    this.exhaust += 0.012 * edge + 0.017 * hiss * (0.33 + this.air);
  }
}
