import { clamp01 } from '../../../src/shared/math';
import { air } from '../../../src/audio/motor/electric';
import type { Flow, Axle } from '../../../src/audio/motor/recovery';
import { BankPair } from '../../../src/audio/motor/sprint';

// The loaded gear teeth lose their tonal edge as the cavity fills with
// turbulent air. Keep the high rotor order audible under power.
export class Turbulence extends BankPair {
  private readonly foam;
  private readonly path;
  private readonly neck;
  constructor(
    ctx: BaseAudioContext,
    front: AudioNode,
    bay: AudioNode,
    rear: AudioNode,
    noise: AudioBuffer,
  ) {
    const direct = ctx.createGain();
    direct.connect(front);
    super(ctx, direct, bay, rear, noise);
    this.path = direct;
    this.foam = air(ctx, front, noise, 0.393, 1.057);
    this.neck = air(ctx, bay, noise, 0.82, 1.79);
  }
  override update(
    h: Flow,
    e: Axle,
    rpm: number,
    boost: number,
    speed: number,
    ratio: number,
    t: number,
  ) {
    super.update(h, e, rpm, boost, speed, ratio, t);
    const charge = Math.sqrt(clamp01(e.regenKW / 360));
    const pressure = clamp01(speed / 70);
    const power = clamp01(h.engineKW / 529.56);
    this.path.gain.setTargetAtTime(1 - 0.51 * charge, t, 0.012);
    this.foam.hz.setTargetAtTime((178 + 3.86 * speed) * ratio, t, 0.025);
    this.foam.level.setTargetAtTime(0.188 * charge + 0.113 * pressure, t, 0.019);
    this.neck.hz.setTargetAtTime((1072 + 0.081 * rpm) * ratio, t, 0.019);
    this.neck.level.setTargetAtTime(0.042 * boost + 0.099 * power + 0.068 * charge, t, 0.024);
  }
  override get voices() {
    return super.voices + 2;
  }
  override dispose() {
    super.dispose();
    for (const { source } of [this.foam, this.neck]) {
      source.stop();
      source.disconnect();
    }
  }
}
