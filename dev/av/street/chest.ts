import type { StreetEngine } from '../../../src/shared/street-engines';

// Audible orders through a closed cabin or an open hatch. The texture
// broadens when air is recirculated on the way off boost.
export class Chest {
  private speed = 880;
  private open = 0;
  private rotor = 0;
  private theta = 0;
  private throat = 0;
  private spray = 0;
  private noise = 599;
  private turbo;
  engine = 0;
  exhaust = 0;
  constructor(
    private hz: number,
    spec: StreetEngine,
  ) {
    this.turbo = spec.induction === 'turbo';
  }
  sample(speed: number, load: number, boost: number, relief: number) {
    const dt = 1 / this.hz;
    this.speed += dt * 117 * (speed - this.speed);
    this.open += dt * 90 * (load - this.open);
    this.noise = (Math.imul(this.noise, 48271) + 815) | 0;
    const white = this.noise / 2147483648;
    this.throat += dt * 1967 * (white - this.throat);
    this.spray += dt * 11411 * (white - this.spray);
    this.rotor = (this.rotor + dt * (842 + boost * 1304)) % 1;
    this.theta = (this.theta + (dt * this.speed) / 120) % 1;
    const p = 2 * Math.PI * this.theta;
    const gas = this.open;
    const pitch = 4 * p + 0.031 * this.throat;
    const cut = this.turbo ? 0.2 + boost : 0.1 + gas * 0.7;
    this.engine =
      0.204 *
      Math.tanh(
        (0.23 + 0.72 * gas) *
          (0.35 * Math.sin(pitch) +
            0.41 * Math.sin(3 * pitch) +
            0.316 * Math.sin(5 * pitch + 0.42)) +
          cut * (0.196 * Math.sin(7 * pitch) + 0.29 * this.spray) +
          (0.146 * boost * Math.sin(2 * Math.PI * this.rotor) +
            2.1 * relief * (this.spray - this.throat)),
      );
    this.exhaust =
      0.189 *
      Math.tanh(
        (0.19 + gas * 0.82) *
          (0.11 * Math.sin(p) +
            0.21 * Math.sin(2 * p) +
            0.882 * Math.sin(pitch) +
            0.43 * Math.sin(2 * pitch + 1.14) +
            0.19 * Math.sin(3 * pitch - 0.61)) +
          0.41 * this.throat,
      );
  }
}
