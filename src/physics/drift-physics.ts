import { Drift } from '../shared/drift-input';
import type { DriftIntent } from '../shared/drift-intent';
import { clamp, smoothstep } from '../shared/math';
import type { TireConfig } from '../shared/presets';
import { FIXED_DT, type RawInputFrame, type VehicleSnapshot } from '../shared/types';

// Version 2 solo support only. The measured contact state controls how
// much of the artificial rolling recovery remains; no extra force, torque,
// tire grip, speed, throttle or path command is generated here.
// See docs/data/drive/80l-haruna for the matched real-course evidence.
export class DriftPhysics {
  arm = 0;
  gain = 0;
  support = 0; // actual corner support applied on the prior physical tick
  private memory = 0;
  private previousBeta: number | undefined;
  private trend = 0;
  private collisions = -1;

  private clear() {
    this.arm = this.gain = this.memory = this.trend = 0;
    this.previousBeta = undefined;
  }

  step(
    enabled: boolean,
    raw: Readonly<RawInputFrame>,
    v: Readonly<VehicleSnapshot>,
    intent: Readonly<DriftIntent>,
    tire: Readonly<TireConfig>,
    dt = FIXED_DT,
  ) {
    const bits = raw.driftInput ?? 0;
    const left = !!(bits & Drift.Left),
      right = !!(bits & Drift.Right);
    const turn = left === right ? 0 : left ? 1 : -1;
    const hit = this.collisions >= 0 && v.totalCollisions !== this.collisions;
    this.collisions = v.totalCollisions;
    const speed = v.forwardSpeedMs * 3.6;
    // Direct input and contact interruptions always win on this very tick.
    const impact = v.impact;
    if (
      !enabled ||
      !(bits & Drift.Enabled) ||
      !raw.isDigitalSteer ||
      bits & (Drift.Cancel | Drift.Pad | Drift.Mouse) ||
      (left && right) ||
      (turn && intent.direction && turn !== intent.direction) ||
      intent.phase === 'blocked' ||
      v.groundedWheels !== 4 ||
      v.gear <= 0 ||
      speed <= 35 ||
      hit ||
      impact.wall ||
      impact.vehicle ||
      impact.cone ||
      impact.fixture ||
      v.penalty ||
      v.wheels[0].surface !== 'asphalt' ||
      v.wheels[1].surface !== 'asphalt' ||
      v.wheels[2].surface !== 'asphalt' ||
      v.wheels[3].surface !== 'asphalt' ||
      raw.handbrake
    ) {
      this.clear();
      return;
    }
    // Intent is owned by DriftSteering, and only a previously accepted
    // single press can arm this envelope. One fixed-tick read latency.
    const held =
      !!(bits & Drift.Held) &&
      turn === intent.direction &&
      (intent.phase === 'entry' || intent.phase === 'held');
    const speedWeight = smoothstep(35, 45, speed);
    const target = held ? speedWeight : 0;
    this.arm += clamp(target - this.arm, -dt / (18 * FIXED_DT), dt / (12 * FIXED_DT));
    if (this.arm <= 1e-12) {
      this.clear();
      return;
    }

    const a = v.wheels[2],
      b = v.wheels[3],
      load = a.normalLoadN + b.normalLoadN;
    const elastic = tire.slipAnglePlateauStartRad / tire.lateralStiffness;
    if (load <= 1 || elastic <= 0) {
      this.clear();
      return;
    }
    const alpha =
      ((Math.abs(a.slipAngleRad) * a.normalLoadN + Math.abs(b.slipAngleRad) * b.normalLoadN) /
        load /
        elastic) *
      (1 + 1.85 * this.support);
    const use = (a.gripUtilization * a.normalLoadN + b.gripUtilization * b.normalLoadN) / load;
    const demand = smoothstep(0.36, 0.62, alpha) * smoothstep(0.72, 0.95, use);
    this.memory = clamp(this.memory + clamp(demand - this.memory, -dt / 0.22, dt / 0.05), 0, 1);
    const beta = v.slipAngleDeg;
    const signed = beta * clamp(v.yawRateRadS / 0.25, -1, 1);
    const rate =
      this.previousBeta === undefined ? 0 : clamp((signed - this.previousBeta) / dt, -25, 25);
    this.previousBeta = signed;
    this.trend += ((rate - this.trend) * dt) / (0.025 + dt);
    const direction = smoothstep(-0.15, 0.85, signed + Math.max(0, this.trend) * 0.05);
    const excessive = 1 - smoothstep(16, 28, Math.abs(beta));
    this.gain = this.arm * this.memory * speedWeight * direction * excessive;
  }
}
