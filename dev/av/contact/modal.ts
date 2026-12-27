import { clamp01 } from '../../../src/shared/math';
import type { CollisionEvent } from '../../../src/shared/types';

// Model only the modes of a large steel panel and its supporting crossmember.
export class PanelImpact {
  private modes;
  readonly ready = Promise.resolve();
  readonly loaded = false;
  constructor(ctx: BaseAudioContext, out: AudioNode) {
    this.modes = [67, 157, 353, 847].map((hz, i) => {
      const voice = ctx.createOscillator();
      voice.frequency.value = hz;
      const env = ctx.createGain();
      env.gain.value = 0;
      voice.connect(env).connect(out);
      voice.start();
      return { hz, i, rate: voice.frequency, level: env.gain };
    });
  }
  strike(e: Readonly<CollisionEvent>, now: number) {
    if (e.impulseNs < 630 || e.targetKind === 'cone' || e.targetKind === 'ground') return;
    const scale = e.targetKind === 'npc' ? 0.73 : 1.17;
    for (const { hz, i, rate, level } of this.modes) {
      const strength = (0.32 * Math.sqrt(clamp01(e.impulseNs / 4800))) / (1 + i);
      rate.setValueAtTime(hz * 1.89 * scale, now);
      rate.exponentialRampToValueAtTime(hz * scale, now + 0.087);
      level.cancelScheduledValues(now);
      level.setTargetAtTime(strength, now, 0.0021);
      level.setTargetAtTime(0, now + 0.009, 0.06 - 0.011 * i);
    }
  }
  silence(t: number) {
    for (const { level } of this.modes) {
      level.cancelScheduledValues(t);
      level.setTargetAtTime(0, t, 0.002);
    }
  }
  dispose() {}
}
