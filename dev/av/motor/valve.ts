import { clamp01 } from '../../../src/shared/math';
import type { MotorControls } from '../../../src/audio/motor/controls';

export function plate(gain: AudioParam, c: MotorControls, now: number) {
  const opening = 1 - (1 - c.load) ** 5;
  const flow = 0.733 + 0.106 * clamp01((c.rpm - 4000) / 2100);
  gain.setTargetAtTime(0.51 + opening * (flow - 0.51), now, 0.022);
}
