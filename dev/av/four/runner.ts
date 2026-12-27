import { Delay } from './delay';

// Intake flow changes sign across the two banks at each pair of port openings.
// Thermal noise is shaped by gap, then loses the high edge in the plenum.
export class Runner extends Delay {
  private stem = 0;
  private velocity = 0;
  private pressure = 0;
  private click = 0;
  private flutter = 0;
  protected override coupling(a: number, fire: number, charge: number, noise: number, rpm: number) {
    const dt = 1 / this.rate;
    this.stem += dt * 1040 * (Math.tanh(3.2 * Math.sin(a + 0.15)) - this.stem);
    this.click = fire ? fire * (0.82 + noise * 0.18) : this.click * (1 - 1390 * dt);
    this.flutter += (noise - this.flutter) * dt * 690;
    this.air += dt * 16800 * (noise - this.air);
    const jet = (this.air - this.flutter) * (0.158 + 0.614 * this.click + 0.227 * charge);
    const pulse =
      0.27 * Math.sin(2 * a + 0.37) +
      0.464 * this.stem * Math.sin(4 * a - 0.48) +
      0.117 * Math.sin(3 * a - 0.62) +
      0.258 * Math.sin(a + 0.623);
    const mode = 2 * Math.PI * 413 * dt;
    this.velocity += mode * (pulse - this.pressure - 0.689 * this.velocity);
    this.pressure += mode * this.velocity;
    return 0.64 * pulse + 0.41 * this.pressure + jet * (0.47 + rpm / 12700) + this.click * 0.47;
  }
}
