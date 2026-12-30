import type { HybridContact } from '../shared/types';

// The sprint prototype has one machine per axle. A common differential
// speed is the mean of the two wheel speeds. With no measured lock map,
// request equal wheel torque and respect the weaker contact.
export class SprintWheel implements HybridContact {
  speedMs = 0;
  treadMs = 0;
  driveSlip = 0;
  peakN = 0;
  driveLimitN = 0;
  gripN = 0;
  driveN = 0;
  serviceN = 0;
  regenN = 0;
  engineBrakeN = 0;
  compliance = 0;

  reset() {
    this.speedMs = this.treadMs = this.driveSlip = this.peakN = this.driveLimitN = this.gripN = 0;
    this.driveN = this.serviceN = this.regenN = this.engineBrakeN = this.compliance = 0;
  }

  prepare(knee: number) {
    // End of the rig's linear demand range. Keep braking on the full circle.
    this.driveLimitN = Math.min(this.gripN, 0.95 * this.peakN);
    this.compliance = this.peakN > 0 ? knee / (0.95 * this.peakN) : 0;
  }

  drive(force: number) {
    this.driveSlip = force * this.compliance;
    this.treadMs = this.speedMs * (1 + this.driveSlip);
  }
}

export class SprintAxle {
  readonly left = new SprintWheel();
  readonly right = new SprintWheel();
  speed = 0;
  private slope = 0;
  grip = 0;
  workKW = 0;
  slipKW = 0;

  prepare(knee: number) {
    const l = this.left,
      r = this.right;
    l.prepare(knee);
    r.prepare(knee);
    this.speed = 0.5 * (Math.abs(l.speedMs) + Math.abs(r.speedMs));
    this.slope = 0.5 * (Math.abs(l.speedMs) * l.compliance + Math.abs(r.speedMs) * r.compliance);
    this.grip = Math.min(l.driveLimitN, r.driveLimitN);
  }

  // Per-wheel force f gives mean tread speed v + s*f. The positive root of
  // 2*f*(v+s*f) = W is well conditioned in this form, even at small slip.
  limit(watts: number, maxSpeed: number) {
    if (watts <= 0 || this.speed >= maxSpeed || !this.grip) return 0;
    const divisor = this.speed + Math.sqrt(this.speed * this.speed + 2 * this.slope * watts);
    const power = divisor > 0 ? watts / divisor : Infinity;
    const rpm = this.slope > 0 ? (maxSpeed - this.speed) / this.slope : Infinity;
    return Math.min(this.grip, power, rpm);
  }

  request(force: number) {
    this.left.drive(force);
    this.right.drive(force);
    return this.speed + this.slope * force;
  }

  settle() {
    const l = this.left,
      r = this.right;
    const a = Math.max(0, l.driveN * l.speedMs) / 1000;
    const b = Math.max(0, r.driveN * r.speedMs) / 1000;
    this.workKW = a + b;
    this.slipKW = a * l.driveSlip + b * r.driveSlip;
  }
}

// Move pressure between the two sides without increasing the requested
// axle total. Only ask the receiving tire for grip it still has.
export function trimBrake(axle: SprintAxle, delta: number, base: number, overrun: number) {
  const receiver = delta > 0 ? axle.left : axle.right;
  const spare = Math.max(0, 0.94 * receiver.gripN - overrun - base);
  return Math.sign(delta) * Math.min(Math.abs(delta), base, spare);
}
