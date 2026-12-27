import { clamp01 } from './math';
import type { TireCue } from './tire-feedback';
import type { VehicleSnapshot, WheelSnapshot } from './types';

/** Scale the existing cue for presentation only. A tyre can carry a lot
 * of load without slipping along the axis that triggered the warning. */
export function skidContact(cue: TireCue, wheel: Readonly<WheelSnapshot>) {
  if (!wheel.grounded || wheel.normalLoadN <= 0) return 0;
  let slip: number;
  switch (cue) {
    case 'lock':
      slip = (-wheel.slipRatio - 0.07) / 0.19;
      break;
    case 'slide':
      slip = (Math.abs(wheel.slipAngleRad) - 0.035) / 0.18;
      break;
    case 'spin':
      slip = (wheel.slipRatio - 0.09) / 0.16;
      break;
    default:
      return 0;
  }
  return clamp01(slip) * Math.sqrt(clamp01(wheel.normalLoadN / 3600));
}

// Keep the existing powered-wheel voice. A single dragging tyre can give
// the warning even while the others are rolling freely.
export function skidPressure(v: Readonly<VehicleSnapshot>) {
  if (!v.groundedWheels) return 0;
  if (v.tireCue === 'spin') return 1;
  if (v.tireCue !== 'lock' && v.tireCue !== 'slide') return 0;
  let pressure = 0;
  for (const w of v.wheels) pressure = Math.max(pressure, skidContact(v.tireCue, w));
  return pressure;
}
