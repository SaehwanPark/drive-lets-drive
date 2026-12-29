import { Resonance } from './combustion';
import { Gates } from './gates';
const tau = 2 * Math.PI;
// A short junction and a longer return through the outlet. Keep their
// pressure memories across throttle lifts, independently of the inlet sound.
export class TwinScroll extends Gates {
  private readonly box;
  private readonly bypass;
  private vent = 0;
  private readonly short;
  private readonly long;
  private shortIndex = 0;
  private longIndex = 0;
  private angle = 0;
  private force = 0;
  private gate = 0;
  private wind = 0;
  private crackle = 0;
  private plume = 0;
  private turbulenceSeed = 93;
  private gas = 0;
  private speed = 840;
  private breath = 0;
  constructor(private readonly frequency: number) {
    super(frequency);
    // Estimated rear silencer and recirculation hose modes. Both ring
    // across a load cut, but only the front path carries the valve.
    this.box = new Resonance(frequency, 146, 0.0081);
    this.bypass = new Resonance(frequency, 1857, 0.00091);
    this.short = new Float32Array(Math.round(frequency * 0.00092));
    this.long = new Float32Array(Math.round(frequency * 0.00261));
  }
  private staticPressure = 0;
  // At low speed a vented cavity cannot sustain a static pressure offset.
  protected wall(a: number, _load: number, _charge: number) {
    const value =
      0.084 * Math.sin(3 * a - 0.494) +
      0.067 * Math.sin(5 * a - 1.51) +
      0.12 * Math.sin(2 * a + 0.62);
    this.staticPressure += (1154 / this.frequency) * (value - this.staticPressure);
    return 1.19 * (value - this.staticPressure);
  }
  override sample(rpm: number, load: number, charge: number, relief: number) {
    super.sample(rpm, load, charge, relief);
    const dt = 1 / this.frequency;
    this.turbulenceSeed = (Math.imul(this.turbulenceSeed, 214013) + 2531011) | 0;
    const x = this.turbulenceSeed / 2147483648;
    this.speed += dt * 199 * (rpm - this.speed);
    this.wind += dt * 844 * (x - this.wind);
    this.breath += dt * 14199 * (x - this.breath);
    this.gate += dt * 99 * (load - this.gate);
    const j = Math.floor(this.angle * 4);
    this.angle += ((dt * this.speed) / 120) * (1 + 0.056 * this.wind);
    const k = Math.floor(this.angle * 4);
    if (this.angle >= 1) this.angle -= 1;
    const a = this.angle * tau;
    if (j !== k) this.force = 1 + 0.18 * x + 0.18 * Math.cos(a);
    else this.force *= 1 - 3072 * dt;
    const breath = (this.breath - this.wind) * (0.26 + 0.75 * this.force);
    const impulse = this.force * (0.93 + 0.88 * this.breath);
    const short = this.short[this.shortIndex]!,
      long = this.long[this.longIndex]!;
    this.short[this.shortIndex] = impulse + 0.46 * short - 0.28 * long;
    this.long[this.longIndex] = impulse + 0.247 * short - 0.32 * long;
    if (++this.shortIndex === this.short.length) this.shortIndex = 0;
    if (++this.longIndex === this.long.length) this.longIndex = 0;
    this.gas += dt * 490 * (impulse - this.gas);
    const air = (impulse - this.gas) * 0.624 + 0.373 * short - 0.19 * long;
    const flex = this.wall(a, this.gate, charge);
    this.crackle +=
      dt *
      15491 *
      ((0.41 + 0.66 * this.gate + 0.157 * charge) * (air + breath * 0.58) + flex - this.crackle);
    this.plume += dt * 138 * (this.crackle - this.plume);
    const chamber = this.box.ring(
      j !== k ? (0.39 + 0.49 * this.gate + 0.12 * charge) * this.force : 0,
    );
    this.vent += dt * (relief > this.vent ? 182 : 28) * (relief - this.vent);
    const throat = this.bypass.ring((this.breath - this.wind) * this.vent);
    this.exhaust += 0.159 * (this.crackle - this.plume) + 0.037 * chamber;
    this.engine +=
      0.164 * (0.83 * air + flex + breath * (0.301 + 0.434 * this.vent)) + 0.026 * throat;
  }
}
