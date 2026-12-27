import { Resonance } from '../../../src/audio/motor/combustion';
import type { StreetEngine } from '../../../src/shared/street-engines';

// Propagation along a runner, reflected by the muffler on the sedan
// and interrupted as the gearbox takes up load again on the hatch.
export class Baffle {
  private readonly air;
  private readonly back;
  private readonly cone;
  private readonly returnPath;
  private readonly turbo;
  private readonly dt;
  private pos = 0;
  private rate = 850;
  private phi = 0;
  private load = 0;
  private flow = 0;
  private seed = 51;
  private hiss = 0;
  private id = 0;
  engine = 0;
  exhaust = 0;
  constructor(hz: number, spec: StreetEngine) {
    this.dt = 1 / hz;
    this.turbo = spec.induction === 'turbo';
    this.air = new Resonance(hz, this.turbo ? 812 : 587, 0.0031);
    this.back = new Resonance(hz, this.turbo ? 179 : 213, 0.0053);
    this.cone = new Resonance(hz, this.turbo ? 471 : 362, 0.0037);
    this.returnPath = new Float32Array(Math.round(hz * (this.turbo ? 0.0044 : 0.0063)));
  }
  sample(speed: number, load: number, boost: number, lift: number) {
    const dt = this.dt;
    this.rate += (speed - this.rate) * 164 * dt;
    this.load += (load - this.load) * 119 * dt;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const x = this.seed / 2147483648;
    this.hiss += (x - this.hiss) * dt * 13337;
    this.flow += (this.hiss - this.flow) * dt * 2903;
    const pulse = this.phi;
    this.phi += (this.rate * dt) / 30;
    const firing = this.phi >= 1;
    if (firing) {
      this.phi--;
      this.id = (this.id + 1) % 4;
    }
    const impulse = firing
      ? (0.22 + 0.78 * this.load) * (1 + 0.1 * x + (this.id === 1 ? 0.1 : 0))
      : 0;
    const reflected = this.returnPath[this.pos]!;
    this.returnPath[this.pos] = impulse - 0.41 * reflected;
    this.pos = (this.pos + 1) % this.returnPath.length;
    const theta = this.phi * 2 * Math.PI;
    const band = this.air.ring(this.phi >= 0.52 && pulse < 0.52 ? this.load : 0);
    const tone = Math.sin(theta) * (0.2 + 0.71 * this.load);
    this.engine =
      0.233 *
      Math.tanh(
        0.54 * band +
          0.39 * tone +
          0.32 * this.flow +
          (0.1 + 0.38 * boost + 1.1 * lift) * (this.hiss - this.flow),
      );
    this.exhaust =
      0.233 *
      Math.tanh(
        0.62 * this.back.ring(impulse - 0.2 * reflected) +
          0.44 * this.cone.ring(impulse + 0.64 * reflected) +
          0.62 * tone +
          0.092 * this.flow,
      );
  }
}
