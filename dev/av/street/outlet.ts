import { Blowdown } from '../../../src/audio/motor/blowdown';

export class OpenPipe extends Blowdown {
  protected override outlet(c: number) {
    return this.six
      ? 0.188 * Math.sin(c * 0.5 + 0.49) +
          0.136 * Math.sin(c / 3) +
          0.184 * this.second * Math.sin(c * 2 - 0.83)
      : 0.076 * Math.sin(c * 0.5 - 0.3) +
          0.122 * Math.sin(c * 1.5 + 0.84) +
          0.203 * Math.sin(c * 2 - 0.38) +
          0.144 * Math.sin(c * 3 + 0.32) +
          0.099 * Math.sin(c * 5);
  }
}

// Opposing tapers in the midsection. Delay the reflected front by
// its acoustic path length instead of keying it to crank angle.
export class Midpipe extends Blowdown {
  private echo: Float32Array;
  private pos = 0;
  private dark = 0;
  constructor(rate: number, spec: { cylinders: 4 | 6 }) {
    super(rate, spec);
    this.echo = new Float32Array(Math.round(rate * (this.six ? 0.0067 : 0.0041)));
  }
  protected override outlet(c: number) {
    this.dark += 0.254 * (this.echo[this.pos]! - this.dark);
    const blast = Math.sin(c + 0.3) + 0.28 * Math.sin(c * 2 + 0.7) + 0.172 * Math.sin(c * 3);
    this.echo[this.pos] = blast - 0.47 * this.dark;
    this.pos = (this.pos + 1) % this.echo.length;
    return (
      this.dark * (0.43 - 0.192 * this.second) +
      0.123 * Math.sin(c * 0.5) +
      blast * 0.214 -
      0.115 * Math.sin(c * 4)
    );
  }
}
