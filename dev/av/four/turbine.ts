import { Poppet } from '../../../src/audio/motor/six-intake';

// Vane angle saturates with boost. Turbine rush reaches the near
// listener through the cover, the distant one through the silencer.
export class Vanes extends Poppet {
  private volute = 0;
  private film = 0;
  private pipe = 0;
  protected override tract(push: number, inlet: number, hiss: number) {
    super.tract(push, inlet, hiss);
    this.volute += this.inv * 3920 * (hiss - this.volute);
    this.film += this.inv * 14200 * (inlet + this.volute - this.film);
    this.pipe += this.inv * 3140 * (push - this.pipe);
    const air = this.volute * (0.16 + this.bleed * 0.37 + this.charge * 0.23);
    this.engine += air + this.film * 0.094;
    this.exhaust += air * 0.8 + 0.052 * (push - this.pipe);
  }
}
