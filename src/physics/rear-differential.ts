import { clamp } from '../shared/math';
import type { HybridSpec } from '../shared/presets';
import type { TireForceOutput } from './tire-model';
import { SprintWheel } from './sprint-axle';

type Lock = NonNullable<HybridSpec['sprintAxle']>['rearLock'];

// Unlike the ground sample, angular velocity persists through contact loss.
// Forces are signed along each wheel's forward vector. Brake quantities are
// rotor torques divided by the rolling radius, before direction is applied.
export class RearWheel extends SprintWheel {
  omega = 0;
  previous = 0;
  axleNm = 0;
  roadN = 0;
  rollingN = 0;
  handN = 0;
  lateralN = 0;
  controlN = Infinity;
  limitN = 0;
  resistanceNm = 0;
  slope = 0;
  private stiffness = 0;
  private brakeNm = 0;

  override reset() {
    super.reset();
    this.controlN = Infinity;
    this.lateralN = this.handN = this.rollingN = 0;
  }

  prepareContact(radius: number, knee: number) {
    this.prepare(knee);
    this.previous = this.omega;
    // Keep the original longitudinal knee and lateral demand. At the
    // largest allowed request the combined tire may already be saturated.
    const demand = Math.min(this.driveLimitN, this.controlN);
    const combined = Math.hypot(demand, this.lateralN);
    this.limitN = combined > this.peakN ? demand * (this.peakN / combined) : demand;
    this.stiffness = this.compliance
      ? 1 / (this.compliance * Math.max(Math.abs(this.speedMs), 1.35))
      : 0;
    this.brakeNm = (this.serviceN + this.handN + this.engineBrakeN + this.rollingN) * radius;
  }

  // Solve I (w'-w)/dt = axle - brake sign(w') - r F(r w'-v)
  // implicitly for the monotone, piecewise linear contact. Brakes can
  // hold at zero but cannot reverse a wheel. Trials never advance state.
  trial(axle: number, r: number, rate: number) {
    const k = this.stiffness,
      limit = this.limitN,
      v = this.speedMs;
    const input = rate * this.previous + axle;
    const stopped = clamp(-k * v, -limit, limit);
    const atRest = input - r * stopped;
    this.axleNm = axle;
    this.resistanceNm = clamp(atRest, -this.brakeNm, this.brakeNm);
    if (Math.abs(atRest) <= this.brakeNm) {
      this.roadN = stopped;
      this.omega = this.slope = 0;
      return;
    }
    const net = input - this.resistanceNm;
    const divisor = rate + k * r * r;
    const linear = (k * (r * net - rate * v)) / divisor;
    this.roadN = clamp(linear, -limit, limit);
    this.omega = (net - r * this.roadN) / rate;
    this.slope = 1 / (Math.abs(linear) < limit ? divisor : rate);
  }

  // Same friction circle as the common tire solve. The implicit
  // longitudinal solution is already capped at the combined limit.
  forces(out: TireForceOutput, load: number) {
    const fy = Math.sqrt(Math.max(0, this.peakN ** 2 - this.roadN ** 2));
    out.longitudinalForceN = this.roadN;
    out.lateralForceN = clamp(this.lateralN, -fy, fy);
    out.effectiveMu = load > 0 ? this.peakN / load : 0;
    out.gripUtilization =
      this.peakN > 0 ? Math.hypot(out.lateralForceN, this.roadN) / this.peakN : 0;
    return out;
  }

  finish(r: number) {
    const fraction = this.brakeNm ? Math.abs(this.resistanceNm) / this.brakeNm : 0;
    this.serviceN *= fraction;
    this.engineBrakeN *= fraction;
    this.rollingN *= fraction;
    this.handN *= fraction;
    this.treadMs = this.omega * r;
    this.driveSlip = this.peakN
      ? (this.treadMs - this.speedMs) / Math.max(Math.abs(this.speedMs), 1.35)
      : 0;
    this.driveN = this.speedMs < 0 ? Math.min(0, this.roadN) : Math.max(0, this.roadN);
  }
}

export class RearDifferential {
  readonly left = new RearWheel();
  readonly right = new RearWheel();
  torqueNm = 0;
  transferNm = 0;
  capacityNm = 0;
  lockKW = 0;
  inertiaKW = 0;
  integrationKW = 0;
  slipKW = 0;
  roadKW = 0;
  rollingKW = 0;
  handKW = 0;
  private rate = 0;
  private radius = 0;
  private coastCap = 0;
  private staged = false;
  constructor(readonly spec: Lock) {}

  get carrier() {
    return (this.left.omega + this.right.omega) * 0.5;
  }
  // Only a new grid / recovery may initialize from chassis speed.
  stage(speed: number, radius: number) {
    if (this.staged) return;
    this.left.omega = this.right.omega = speed / radius;
    this.staged = true;
  }

  // Transfer is positive into the left shaft. Seek equal angular velocity
  // within the finite friction bound, otherwise slide against the faster
  // shaft. Safeguard the local linear solve at changes of contact regime.
  private trial(torque: number) {
    const l = this.left,
      r = this.right;
    const half = 0.5 * torque;
    this.torqueNm = torque;
    const cap = (this.capacityNm = Math.max(
      this.spec.preloadNm,
      this.spec.power * Math.abs(half),
      this.coastCap,
    ));
    let lo = -cap,
      hi = cap,
      q = 0;
    for (let i = 0; i < 52; i++) {
      l.trial(half + q, this.radius, this.rate);
      r.trial(half - q, this.radius, this.rate);
      this.transferNm = q;
      const delta = r.omega - l.omega;
      if (Math.abs(delta) <= 1e-12 || (delta > 0 ? q === cap : q === -cap)) break;
      if (delta > 0) lo = q;
      else hi = q;
      const slope = l.slope + r.slope;
      const next = slope > 0 ? q + delta / slope : Math.sign(delta) * cap;
      q = i < 4 ? clamp(next, lo, hi) : 0.5 * (lo + hi);
    }
  }

  // Upper bounds on transmitted torque, power and carrier speed. Above
  // the rev limit the engine cannot accelerate the wheels any further.
  solve(
    dt: number,
    radius: number,
    knee: number,
    demandNm: number,
    watts: number,
    maxOmega: number,
  ) {
    const l = this.left,
      r = this.right;
    l.prepareContact(radius, knee);
    r.prepareContact(radius, knee);
    this.rate = this.spec.wheelInertiaKgM2 / dt;
    this.radius = radius;
    this.coastCap = this.spec.overrun * radius * Math.min(l.engineBrakeN, r.engineBrakeN);
    const sign = Math.sign(demandNm);
    let lo = 0,
      hi = Math.min(Math.abs(demandNm), radius * (l.limitN + r.limitN));
    this.trial(sign * hi);
    if (hi > 0 && (sign * this.carrier > maxOmega || this.torqueNm * this.carrier > watts)) {
      // Resolve the power limit to better than 1e-9 kW at rated output.
      for (let i = 0; i < 44; i++) {
        const mid = 0.5 * (lo + hi);
        this.trial(sign * mid);
        if (sign * this.carrier > maxOmega || this.torqueNm * this.carrier > watts) hi = mid;
        else lo = mid;
      }
      this.trial(sign * lo);
    }
    l.finish(radius);
    r.finish(radius);
    this.lockKW = Math.max(0, this.transferNm * (r.omega - l.omega)) / 1000;
    this.inertiaKW =
      this.integrationKW =
      this.slipKW =
      this.roadKW =
      this.rollingKW =
      this.handKW =
        0;
    this.account(l);
    this.account(r);
  }

  private account(w: RearWheel) {
    const dw = w.omega - w.previous;
    // Backward Euler uses end speed for work. Keep the nonphysical
    // dissipative residual distinct from tire slip and plate heat.
    this.inertiaKW += (this.rate * dw * (w.omega + w.previous)) / 2000;
    this.integrationKW += (this.rate * dw * dw) / 2000;
    this.slipKW += (w.roadN * (w.treadMs - w.speedMs)) / 1000;
    this.roadKW += (w.roadN * w.speedMs) / 1000;
    this.rollingKW += (w.rollingN * Math.abs(w.treadMs)) / 1000;
    this.handKW += (w.handN * Math.abs(w.treadMs)) / 1000;
  }
}
