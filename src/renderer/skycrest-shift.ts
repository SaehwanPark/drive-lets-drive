import { MathUtils } from 'three';
import { mountainPreset } from '../shared/mountain-cars';
import type { VehicleSnapshot } from '../shared/types';

export type ShiftSample = Pick<
  Readonly<VehicleSnapshot>,
  'simTimeSec' | 'gear' | 'engineRpm' | 'engineLoad' | 'brakingLightsOn' | 'speedKmh'
>;

// The stock car's shift points are cues, never permission to engage a gear.
// Stop the open hand short of the knob until the snapshot confirms the change.
const stock = mountainPreset('r32').drivetrain;
const hover = 0.88;

export class SkycrestShift {
  private time = -Infinity;
  private gear = 0;
  private rpm = 0;
  private direction = 0;
  private reach = 0;
  private changed = -Infinity;
  private engaged = false;

  reset() {
    this.time = this.changed = -Infinity;
    this.direction = this.reach = 0;
    this.engaged = false;
  }

  read(v: ShiftSample, support: number) {
    const { simTimeSec: now, engineRpm: rpm, gear } = v;
    const dt = now - this.time;
    const change = gear - this.gear;
    const rise = rpm - this.rpm;
    this.time = now;
    this.gear = gear;
    this.rpm = rpm;

    if (dt < 0 || dt > 0.3 || (!dt && change) || gear <= 0 || v.speedKmh <= 3 || !support) {
      this.changed = -Infinity;
      this.engaged = false;
      this.direction = this.reach = 0;
      return 0;
    }
    if (!dt) return this.reach;
    if (change) {
      // An immediate request (including Q/E) has no advance notice of its
      // own. A missed or opposite cue can only withdraw the hand.
      this.engaged = change === this.direction && this.reach >= 0.82 && support === 1;
      this.changed = now;
      this.direction = 0;
      if (this.engaged) this.reach = 1;
    }

    const age = now - this.changed;
    if (this.engaged && age < 0.24) {
      // Release after the existing interruption in engine load. If the
      // other hand needs to slide, finish the return and never reach again.
      this.reach = Math.min(this.reach, support, 1 - MathUtils.smoothstep(age, 0.048, 0.24));
      return this.reach;
    }

    const up = !v.brakingLightsOn && v.engineLoad > 0.1 && gear < stock.gearRatios.length;
    const down = v.brakingLightsOn && v.engineLoad < 0.1 && gear > 1;
    const direction = up ? 1 : down ? -1 : 0;
    const threshold = up ? stock.upshiftRpm : stock.downshiftRpm;
    const gap = direction * (threshold - rpm);
    const rate = (direction * rise) / dt;
    // Require a sustained approach under power or braking. A lift, a
    // plateau or a reversal cancels preparation without closing the glove.
    const approaching = age >= 0.24 && gap > 0 && gap < rate * 0.6 && gap < threshold * 0.15;
    this.direction = approaching ? direction : 0;
    const goal = approaching ? hover * (1 - MathUtils.smoothstep(gap / threshold, 0.03, 0.15)) : 0;
    this.reach = Math.min(
      support,
      MathUtils.clamp(goal, this.reach - dt / 0.18, this.reach + dt / 0.24),
    );
    return this.reach;
  }
}
