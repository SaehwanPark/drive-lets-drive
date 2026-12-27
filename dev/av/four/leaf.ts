import { Gates } from '../../../src/audio/motor/gates';
import { Resonance } from '../../../src/audio/motor/combustion';
const tau = 2 * Math.PI;

export class Leaf extends Gates {
  private phase2 = 0;
  private pipe = 0;
  private level2 = 0;
  private skew = 0;
  private seed2 = 17;
  private grain = 0;
  private rumble = 0;
  private intake;
  private plenum;
  constructor(private readonly frequency: number) {
    super(frequency);
    this.intake = new Resonance(frequency, 1177, 0.0026);
    this.plenum = new Resonance(frequency, 486, 0.003);
  }
  override sample(rpm: number, load: number, charge: number, relief: number) {
    super.sample(rpm, load, charge, relief);
    const dt = 1 / this.frequency;
    const before = Math.floor(this.phase2 * 4);
    this.phase2 += (dt * rpm) / 120;
    const j = Math.floor(this.phase2 * 4);
    if (this.phase2 >= 1) this.phase2 -= 1;
    this.seed2 = (Math.imul(this.seed2, 1103515245) + 12345) | 0;
    const gas = this.seed2 / 2147483648;
    this.grain += dt * 12871 * (gas - this.grain);
    this.level2 += dt * 118 * (load - this.level2);
    if (j !== before) this.skew = gas * 0.16;
    const phase = tau * this.phase2;
    const overlap =
      0.114 * Math.sin(3 * phase - 0.342) +
      0.088 * Math.sin(5 * phase - 0.84) +
      0.083 * Math.sin(2 * phase + 0.41);
    const weight = 1 + 0.186 * Math.sin(phase) + this.skew;
    const fire = j !== before ? weight : 0;
    const ripple = this.intake.ring(fire) + 1.3 * this.plenum.ring(fire);
    const tooth =
      Math.atan(2.6 * Math.sin(12 * phase - 0.6) + 0.824 * Math.sin(7 * phase)) * weight;
    this.pipe +=
      dt *
      9136 *
      ((0.267 * tooth + 0.182 * ripple + 0.25 * this.grain) *
        (0.35 + 0.44 * this.level2 + 0.366 * charge) +
        overlap -
        this.pipe);
    this.rumble += dt * 162 * (this.pipe - this.rumble);
    this.exhaust += 0.244 * (this.pipe - this.rumble);
    this.engine +=
      0.133 * (overlap + 0.21 * tooth + 0.34 * ripple + this.grain * (0.16 + 0.334 * relief));
  }
}
