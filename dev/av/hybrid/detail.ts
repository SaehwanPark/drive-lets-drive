import { clamp01 } from '../../../src/shared/math';
import { air } from '../../../src/audio/motor/electric';
import type { Flow, Axle } from '../../../src/audio/motor/recovery';
import { Manifold } from '../../../src/audio/motor/one';

// Glare from the thin wall of the header, damped as recovery takes over.
export class Ceramic extends Manifold {
  private readonly chamber;
  private readonly notch;
  private readonly grit;
  constructor(
    ctx: BaseAudioContext,
    front: AudioNode,
    bay: AudioNode,
    rear: AudioNode,
    noise: AudioBuffer,
  ) {
    const body = ctx.createBiquadFilter();
    body.type = 'peaking';
    body.Q.value = 1.27;
    body.frequency.value = 1230;
    const shield = ctx.createBiquadFilter();
    shield.type = 'highshelf';
    shield.frequency.value = 970;
    shield.connect(front);
    body.connect(rear);
    super(ctx, shield, bay, body, noise);
    this.chamber = body;
    this.notch = shield;
    this.grit = air(ctx, body, noise, 1.78, 1.71);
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
    const k = clamp01(rpm / 11000);
    const on = clamp01(h.engineKW / 422);
    this.chamber.gain.setTargetAtTime(4.1 + 3.7 * on, t, 0.015);
    this.notch.gain.setTargetAtTime(-6.1 * clamp01(e.regenKW / 170), t, 0.017);
    this.grit.hz.setTargetAtTime((470 + 1470 * k) * ratio, t, 0.011);
    this.grit.level.setTargetAtTime(0.015 + 0.087 * on, t, 0.009);
  }
}
