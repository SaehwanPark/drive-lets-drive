import { clamp, clamp01 } from '../../shared/math';
import type { MotorSpec } from './spec';
import type { VehicleSnapshot } from '../../shared/types';

export type MotorState = Pick<
  Readonly<VehicleSnapshot>,
  'simTimeSec' | 'engineRpm' | 'engineLoad' | 'gear'
>;

// Pressure is an animation of spool and release based on throttle history.
// Nothing here feeds back into the torque curve, RPM or the gear change.
export class MotorControls {
  rpm = 850;
  load = 0;
  charge = 0;
  relief = 0;
  private time = -1;
  private gear = 0;
  private engage = 0;
  constructor(readonly spec: Readonly<MotorSpec>) {}

  read(v: MotorState) {
    const dt = v.simTimeSec - this.time;
    const reset = this.time < 0 || dt < 0 || dt > 0.25;
    this.time = v.simTimeSec;
    if (reset) {
      this.charge = this.relief = this.engage = 0;
    } else if (this.gear !== v.gear) {
      this.engage = this.time + 0.048;
    }
    this.gear = v.gear;
    this.rpm = clamp(v.engineRpm, 450, 12000);
    this.load = this.time < this.engage ? 0 : clamp01(v.engineLoad);
    if (this.spec.induction === 'natural') return;
    const target = clamp01((this.rpm - 1700) / 2400) * this.load;
    const step = reset ? 0 : dt;
    this.relief = Math.max(this.relief * Math.exp(-step / 0.106), this.charge - target);
    this.charge +=
      (target - this.charge) * (1 - Math.exp(-step / (target > this.charge ? 0.175 : 0.042)));
  }
}

export interface CombustionVoice {
  update(controls: MotorControls, now: number): void;
  dispose(): void;
}
