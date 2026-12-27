import { Resonance } from '../../../src/audio/motor/combustion';
import type { StreetEngine } from '../../../src/shared/street-engines';

// Branch A. Each primary returns a little of the previous pressure wave.
// A split exhaust returns the opposite bank later.
export class Runners {
  private angle = 0;
  private rpm = 920;
  private gain = 0;
  private index = 0;
  private cursor = 0;
  private pipe;
  private port;
  private caseWall;
  private body;
  private six;
  private seed = 49;
  private rush = 0;
  engine = 0;
  exhaust = 0;
  constructor(
    private readonly rate: number,
    spec: StreetEngine,
  ) {
    this.six = spec.cylinders === 6;
    this.pipe = new Float32Array(Math.round(rate * (this.six ? 0.00365 : 0.00461)));
    this.port = new Resonance(rate, this.six ? 515 : 840, 0.0021);
    this.caseWall = new Resonance(rate, this.six ? 2025 : 2875, 0.00086);
    this.body = new Resonance(rate, this.six ? 178 : 307, 0.0039);
  }
  sample(target: number, load: number) {
    this.rpm += ((target - this.rpm) * 145) / this.rate;
    this.gain += ((load - this.gain) * 89) / this.rate;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const wind = this.seed / 2147483648;
    this.rush += ((wind - this.rush) * 7140) / this.rate;
    const a = this.angle,
      b = this.angle + this.rpm / (this.rate * (this.six ? 20 : 30));
    this.angle = b >= 1 ? b - 1 : b;
    if (b >= 1) this.index = 1 - this.index;
    const energy = 0.25 + 0.75 * this.gain;
    const lift = this.six ? 0 : Math.min(1, Math.max(0, (this.rpm - 4950) / 500));
    const shot =
      b >= 1 ? energy * (1 + 0.12 * wind) * (1 - this.index * (this.six ? 0.41 : 0.11)) : 0;
    const returned = this.pipe[this.cursor]!;
    this.pipe[this.cursor] = shot - 0.35 * returned;
    this.cursor = (this.cursor + 1) % this.pipe.length;
    const c = 2 * Math.PI * this.angle;
    const plenum = this.port.ring(a < 0.43 && b >= 0.43 ? this.gain : 0);
    this.engine =
      0.2 *
      Math.tanh(
        0.62 * plenum +
          (0.31 + 0.65 * lift) * this.caseWall.ring(shot) +
          this.rush * (0.52 + this.gain) +
          0.36 * energy * Math.sin(c),
      );
    this.exhaust =
      0.196 *
      Math.tanh(
        0.53 * this.body.ring(shot + 0.52 * returned) +
          energy * (0.71 * Math.sin(c) + 0.28 * Math.sin(2 * c + 0.6)) +
          0.26 * returned,
      );
  }
}
