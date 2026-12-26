import type { MotorControls } from '../../../src/audio/motor/controls';
import { clamp01 } from '../../../src/shared/math';

// Fixed bench trim vs a taper based on the steady pull/overrun ratios.
// Let the taper open above the 4,000 RPM reference as the two spectra converge.
export function fixed(gain: AudioParam) {
  gain.value = 10 ** (-1.885 / 20);
}
export function taper(gain: AudioParam, c: MotorControls, now: number) {
  const drive = 0.733 + 0.103 * clamp01((c.rpm - 4000) / 2200);
  gain.setTargetAtTime(0.51 + c.load * (drive - 0.51), now, 0.019);
}
