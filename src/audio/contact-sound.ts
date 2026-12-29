import { clamp01 } from '../shared/math';
import { SURFACES } from '../shared/surfaces';
import type { CollisionEvent, VehicleSnapshot } from '../shared/types';

// The gearbox can change direction before the car stops rolling.
export function brakingIntensity(forwardSpeedMs: number, longG: number) {
  return clamp01(-Math.sign(forwardSpeedMs) * longG);
}

// Continuous rubber and the short metal response share a noise exciter,
// but have separate resonances and envelopes. Never pan a whole car just
// because one of its four tyres left the pavement.
function resonance(
  ctx: BaseAudioContext,
  source: AudioNode,
  dest: AudioNode,
  q: number,
  hz: number,
) {
  const filter = ctx.createBiquadFilter();
  filter.type = 'bandpass';
  filter.Q.value = q;
  filter.frequency.value = hz;
  const gain = ctx.createGain();
  gain.gain.value = 0;
  source.connect(filter).connect(gain).connect(dest);
  return { level: gain.gain, hz: filter.frequency };
}

export class ContactSound {
  readonly tyres;
  private readonly stones;
  private readonly course;
  private readonly depth;
  private readonly pan;
  private readonly metal;
  private readonly ring;
  private readonly brake;
  private last = -1;
  private rub = 0;
  private struck = -1;
  priority = false;
  constructor(ctx: BaseAudioContext, source: AudioNode, out: AudioNode) {
    this.tyres = ctx.createStereoPanner();
    this.tyres.connect(out);
    const gravel = ctx.createStereoPanner();
    gravel.connect(out);
    this.pan = gravel.pan;
    this.stones = resonance(ctx, source, gravel, 1.17, 470);
    // A tyre travelling over the setts crosses more rows each second
    // than a camera can reliably sample. Modulate the existing noise
    // gain on the audio clock. No pitched signal goes to the output.
    const rows = ctx.createOscillator(),
      depth = ctx.createGain();
    depth.gain.value = 0;
    rows.frequency.value = 0;
    rows.connect(depth).connect(this.stones.level);
    rows.start();
    this.depth = depth.gain;
    this.course = rows.frequency;
    this.metal = resonance(ctx, source, out, 2.1, 1700);
    this.ring = resonance(ctx, source, out, 0.72, 940);
    this.brake = resonance(ctx, source, out, 5.9, 320);
  }
  strike(e: Readonly<CollisionEvent>, now: number) {
    if (e.impulseNs < 260 || e.targetKind === 'ground' || e.targetKind === 'cone') return;
    if (
      now - this.struck < 0.09 ||
      (this.rub > 0.04 && e.targetKind === 'wall' && e.impulseNs < 2200)
    )
      return;
    this.struck = now;
    const sheet = e.targetKind === 'npc' || !!e.targetId;
    const weight = Math.sqrt(clamp01(e.impulseNs / 8100));
    const { level, hz } = this.ring;
    hz.setValueAtTime(sheet ? 910 : 2640, now);
    hz.exponentialRampToValueAtTime(sheet ? 145 : 540, now + (sheet ? 0.095 : 0.156));
    level.cancelScheduledValues(now);
    level.setTargetAtTime(0.15 + weight * 0.38, now, 0.001);
    level.setTargetAtTime(0, now + 0.006, sheet ? 0.025 : 0.044);
  }
  update(v: Readonly<VehicleSnapshot>, now: number, back: boolean, bend = 0) {
    const dt = now - this.last;
    this.last = now;
    if (dt < 0 || dt > 0.2) this.rub = 0;
    const friction = Math.max(v.impact.wall, v.impact.vehicle * 0.54);
    // Contact impulses are sampled before scoring's event cooldown.
    // Accumulate successive touches, not the magnitude of a single hit.
    const advance = Math.min(0.025, Math.max(0, dt));
    this.rub =
      friction > 4 ? Math.min(0.12, this.rub + advance) : Math.max(0, this.rub - advance * 1.65);
    const play = clamp01(v.speedMs / 11);
    const drag = play * clamp01((this.rub - 0.026) / 0.045);
    this.metal.hz.setTargetAtTime(
      710 + Math.min(1320, v.speedMs * 28) + Math.min(friction, 193),
      now,
      0.015,
    );
    this.metal.level.setTargetAtTime(drag * (0.34 + 0.37 * clamp01(friction / 145)), now, 0.012);
    let kerbs = 0,
      stones = 0,
      side = 0,
      load = 0,
      difference = 0;
    for (const w of v.wheels) {
      if (!w.grounded) continue;
      const sign = w.index % 2 ? 1 : -1;
      const pressure = clamp01(w.normalLoadN / 4350);
      const slip = pressure * clamp01((w.gripUtilization - 0.58) * 1.6);
      load += slip;
      difference += sign * slip;
      if (w.surface !== 'kerb' && w.surface !== 'cobblestone') continue;
      const kerb = w.surface === 'kerb';
      const hit = kerb
        ? (0.72 + 0.28 * Math.sin(w.spinAngleRad * 1.35)) * pressure * 0.43
        : pressure * 0.25;
      if (kerb) kerbs += hit;
      else stones += hit;
      side += sign * hit;
    }
    const ear = back ? -1 : 1;
    this.tyres.pan.setTargetAtTime((0.45 * ear * difference) / Math.max(0.4, load), now, 0.021);
    this.pan.setTargetAtTime((0.79 * ear * side) / Math.max(0.1, stones + kerbs), now, 0.009);
    const roll = 0.115 * play * stones;
    const thump = 0.56 * play * clamp01(kerbs);
    this.course.setTargetAtTime(v.speedMs * SURFACES.cobblestone.bumpSpatialFreq, now, 0.031);
    this.depth.setTargetAtTime(0.84 * roll, now, 0.009);
    this.stones.hz.setTargetAtTime(
      kerbs || !stones ? 270 + v.speedMs * 13 : 205 + v.speedMs * 6,
      now,
      0.014,
    );
    this.stones.level.setTargetAtTime(thump + roll, now, kerbs ? 0.005 : stones ? 0.009 : 0.013);
    const decel =
      v.groundedWheels && v.brakingLightsOn
        ? play * brakingIntensity(v.forwardSpeedMs, v.weightTransfer.longG)
        : 0;
    this.brake.hz.setTargetAtTime(143 + Math.min(625, 13 * v.speedMs), now, 0.019);
    this.brake.level.setTargetAtTime((0.53 - 0.42 * bend) * decel, now, 0.023);
    // Continuous paving should not suppress the engine for a whole block.
    this.priority = now - this.struck < 0.18 || drag > 0.12 || play * kerbs > 0.16 || decel > 0.58;
  }
  silence(now: number) {
    for (const { level } of [this.stones, this.ring, this.brake, this.metal]) {
      level.cancelScheduledValues(now);
      level.setTargetAtTime(0, now, 0.004);
    }
    this.depth.cancelScheduledValues(now);
    this.depth.setTargetAtTime(0, now, 0.004);
    this.priority = false;
    this.last = this.struck = -1;
    this.rub = 0;
  }
}
