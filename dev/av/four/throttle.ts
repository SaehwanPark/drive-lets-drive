import { RearSix } from '../../../src/audio/motor/rear-six';
import { Resonance } from '../../../src/audio/motor/combustion';

// Opening individual trumpets shortens the intake. The pressure edge
// follows the valvetrain rather than the shared manifold pressure.
export class Throttle extends RearSix {
  private readonly open;
  private readonly closed;
  private skin = 0;
  private film = 0;
  private fast = 0;
  private whistle = 0;
  constructor(rate: number, turbo: boolean) {
    super(rate, turbo);
    this.open = new Resonance(rate, turbo ? 1850 : 1620, 0.00143);
    this.closed = new Resonance(rate, turbo ? 720 : 834, 0.00226);
  }
  protected override tract(push: number, inlet: number, hiss: number) {
    const q = this.event * Math.PI * 2;
    const dt = this.inv;
    this.skin += dt * 7560 * (this.engine - this.skin);
    this.film += dt * 13280 * (this.exhaust - this.film);
    const lift = 0.32 + 0.68 * this.air;
    const flare = this.open.ring(inlet + 0.024 * hiss);
    const back = this.closed.ring(push);
    this.engine = this.skin;
    this.exhaust = this.film;
    if (this.turbo) {
      this.whistle += dt * (970 + 2150 * this.charge + 271 * hiss);
      this.whistle -= Math.floor(this.whistle);
      const tone = Math.sin(2 * Math.PI * this.whistle);
      this.engine += 0.012 * (0.22 + this.charge) * tone + 0.014 * this.bleed * flare;
      this.exhaust +=
        0.035 * lift * (Math.sin(q) + 0.27 * Math.sin(q * 0.5) + 0.23 * Math.sin(q * 1.5));
      return;
    }
    const short = Math.max(0, Math.min(1, (this.rpm - 5000) / 2100));
    this.fast += dt * 53 * (short - this.fast);
    const head =
      Math.sin(q * 3 + 0.11) + 0.75 * Math.sin(q * 4 + 0.44) + 0.54 * Math.sin(q * 5 + 0.82);
    this.engine +=
      lift * (0.043 * head + 0.059 * (this.fast * flare + (1 - this.fast) * back) + 0.06 * hiss);
    this.exhaust += lift * (0.054 * head + 0.02 * Math.sin(q * 1.5));
  }
}
