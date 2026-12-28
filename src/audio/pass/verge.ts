import { clamp01 } from '../../shared/math';
import type { PassTerrain } from './terrain';

export function band(
  ctx: BaseAudioContext,
  source: AudioNode,
  dest: AudioNode,
  hz: number,
  width: number,
) {
  const filter = ctx.createBiquadFilter();
  filter.type = 'bandpass';
  filter.frequency.value = hz;
  filter.Q.value = width;
  const gate = ctx.createGain();
  gate.gain.value = 0;
  source.connect(filter).connect(gate).connect(dest);
  return { level: gate.gain, hz: filter.frequency };
}

// Separate free air from the wake at the wing mirrors. Only the latter
// follows car speed. Trees on either side also move with the listener.
export class Verge {
  private readonly wind;
  private readonly seal;
  private readonly leaves;
  private readonly canopy;
  private readonly pan;
  private readonly spread;
  private readonly phase;
  constructor(
    ctx: BaseAudioContext,
    source: AudioNode,
    out: AudioNode,
    private readonly sign: number,
  ) {
    const mirror = ctx.createStereoPanner();
    const woods = ctx.createStereoPanner();
    mirror.connect(out);
    woods.connect(out);
    this.pan = mirror.pan;
    this.spread = woods.pan;
    const breeze = ctx.createDelay(0.2);
    this.phase = breeze.delayTime;
    breeze.delayTime.value = 0.056;
    source.connect(breeze);
    this.wind = band(ctx, source, mirror, 310, 0.64);
    this.seal = band(ctx, source, mirror, 1820, 0.91);
    this.leaves = band(ctx, breeze, woods, 4060, 1.65);
    this.canopy = band(ctx, breeze, woods, 684, 0.79);
  }
  update(p: PassTerrain, now: number, speed: number, turn: number) {
    const side = this.sign;
    const cabin = p.view === 'cockpit';
    const open = p.view === 'hood';
    const near = side > 0 ? p.rightRange : p.leftRange;
    const v = Math.min(1.45, speed / 28);
    const gust =
      0.51 * Math.sin(now * 0.83 + side) +
      0.29 * Math.sin(now * 1.71 + 4 * side) +
      0.2 * Math.sin(now * 0.37 - side * 2);
    const through = p.valley + p.trees * 0.37;
    const shelter = p.wall * clamp01(p.side * p.orientation * side);
    const pressure = v * v * (1 + 0.087 * gust + 0.1 * through - 0.13 * shelter);
    this.pan.setTargetAtTime(0.72 * side * Math.cos(turn) + 0.21 * Math.sin(turn), now, 0.021);
    this.spread.setTargetAtTime(0.91 * side * p.orientation, now, 0.029);
    this.wind.hz.setTargetAtTime((cabin ? 96 : 178) + 111 * v + 41 * gust, now, 0.116);
    this.wind.level.setTargetAtTime((cabin ? 0.124 : open ? 0.219 : 0.118) * pressure, now, 0.118);
    this.seal.hz.setTargetAtTime(1560 + 1130 * v + 112 * gust, now, 0.091);
    this.seal.level.setTargetAtTime((cabin ? 0.009 : open ? 0.03 : 0.013) * pressure, now, 0.126);
    const life = (1 + gust * 0.52) * (1 - 0.66 * shelter) * (0.68 + p.trees * 0.35);
    const air = life * Math.min(1.6, 6.7 / near);
    this.leaves.hz.setTargetAtTime(3930 + 260 * gust, now, 0.24);
    this.leaves.level.setTargetAtTime(air * (cabin ? 0.0011 : 0.007), now, 0.12);
    this.canopy.level.setTargetAtTime(air * (cabin ? 0.003 : 0.012), now, 0.16);
    this.phase.setTargetAtTime(0.036 + 0.006 * near + 0.009 * gust, now, 0.14);
  }
}
