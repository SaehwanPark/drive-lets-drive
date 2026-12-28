import { clamp, smoothstep } from '../../shared/math';
import type { MotorControls } from './controls';
import table from './ratio.json';

// Rows are 0, 40, 70 and 100% pedal. Columns are 1 to 8 krpm. Only
// the fallback receives this correction from an independent steady run.
function gain(row: number[], rpm: number) {
  const n = clamp(rpm / 1000 - 1, 0, 7);
  const i = Math.min(6, Math.floor(n));
  return row[i]! + (row[i + 1]! - row[i]!) * (n - i);
}
export function measured(param: AudioParam, c: MotorControls, now: number, bend = 0) {
  const row = c.load < 0.4 ? 0 : c.load < 0.7 ? 1 : 2;
  const weight = row === 0 ? c.load / 0.4 : (c.load - (row === 1 ? 0.4 : 0.7)) / 0.3;
  const lo = gain(table[row]!, c.rpm),
    hi = gain(table[row + 1]!, c.rpm);
  // The native fallback was nearly 6 dB louder than the new RB26 at
  // warm idle. Taper only the affected car before the handover.
  const idle = (1 - smoothstep(920, 2250, c.rpm)) * (1 - c.load);
  const trim = 1 - 0.47 * idle * bend;
  param.setTargetAtTime(trim * (lo + (hi - lo) * weight), now, 0.011);
}
