import { DriftIntent, type DriftFeedback } from '../shared/drift-intent';
import { clamp, degToRad, sign, smoothstep } from '../shared/math';
import type { AssistConfig } from '../shared/presets';
import type { RawInputFrame, VehicleSnapshot } from '../shared/types';

// Keep the original arithmetic order for unassisted keyboard input.
export function digitalStep(
  prior: number,
  target: number,
  raw: Readonly<RawInputFrame>,
  config: Readonly<AssistConfig>,
  dt: number,
  scale = 1,
) {
  const rate =
    Math.abs(target) < Math.abs(prior) || sign(target) !== sign(prior)
      ? config.steerReturnRate
      : config.steerRiseRate;
  const delta =
    rate *
    dt *
    ((raw.keyboardResponse ?? 100) / 100) *
    ((raw.assists?.response ?? 100) / 100) *
    scale;
  return prior + clamp(target - prior, -delta, delta);
}

// Steering only. No track geometry, progress, car identity or vehicle setters.
// Keep the driver's ordinary command alive underneath so an override can use
// it on this very tick, without carrying the wind-up into the manual wheel.
export class DriftSteering implements DriftFeedback {
  readonly intent = new DriftIntent();
  action: DriftFeedback['action'] = 'input';
  beforeRad = 0;
  afterRad = 0;
  private transferTicks = 0;
  private releaseOffset = 0;

  step(
    raw: Readonly<RawInputFrame>,
    car: Readonly<VehicleSnapshot> | undefined,
    practice: boolean,
    config: Readonly<AssistConfig>,
    dt: number,
    lock: number,
    stock: number,
    autoCounter: number,
    slip: number,
    v2 = false,
  ): number {
    const intent = this.intent;
    // V2 is a moving, paved-road manoeuvre. Do not retain an accepted
    // request through braking to parking speed, a handbrake or loss
    // of asphalt contact. A fresh press is necessary on return.
    if (
      v2 &&
      car &&
      (car.forwardSpeedMs * 3.6 <= 35 ||
        raw.handbrake ||
        car.groundedWheels !== 4 ||
        car.wheels.some((w) => w.surface !== 'asphalt') ||
        car.penalty)
    ) {
      intent.reset();
      this.transferTicks = 0;
      this.action = 'input';
      this.beforeRad = this.afterRad = stock;
      return stock;
    }
    const offset = this.afterRad - this.beforeRad;
    const returning = this.action === 'release' && Math.abs(offset) > 1e-6;
    if (car && raw.driftInput) intent.step(raw.driftInput, car, returning);
    else if (intent.phase !== 'idle') intent.reset();
    this.beforeRad = stock;
    const releasing = intent.phase === 'release';
    if (!practice || !car || (!intent.weight && !releasing) || !raw.isDigitalSteer) {
      this.action = 'input';
      this.transferTicks = 0;
      this.afterRad = stock;
      return stock;
    }

    const side = intent.direction;
    const speed = car.forwardSpeedMs;
    const yaw = car.yawRateRadS;
    const wheels = car.wheels;
    const front = Math.max(wheels[0].gripUtilization, wheels[1].gripUtilization);
    const rear = Math.max(wheels[2].gripUtilization, wheels[3].gripUtilization);

    // Consider a brief opposite input only on a settled, nearly straight
    // approach. Never restart it during a hold or after a quick re-press.
    if (intent.phase === 'entry') {
      this.transferTicks =
        this.action === 'input' &&
        speed >= (v2 ? 35 / 3.6 : 8) &&
        speed <= 22 &&
        Math.abs(this.afterRad) < (v2 ? 0.055 : 0.012) &&
        Math.abs(yaw) < (v2 ? 0.28 : 0.16) &&
        Math.abs(slip) < (v2 ? 0.035 : 0.025) &&
        Math.max(front, rear) < 0.78
          ? v2
            ? 22
            : 8
          : 0;
    }
    if (releasing || raw.brake || raw.handbrake || front > (v2 ? 1.12 : 0.95) || rear > 0.95)
      this.transferTicks = 0;

    // Never drive back through centre toward an earlier key after neutral.
    // With the direction still held, fade only the recovery correction.
    if (releasing && this.action !== 'release')
      this.releaseOffset = this.action === 'recover' ? offset : 0;
    let target = releasing
      ? raw.steer
        ? stock + this.releaseOffset * intent.weight
        : autoCounter
      : stock;
    this.action = releasing ? 'release' : 'turn';
    if (this.transferTicks > 0) {
      this.transferTicks--;
      this.action = 'transfer';
      target = -side * Math.min((v2 ? 0.72 : 0.17) * lock, degToRad(v2 ? 7 : 2));
    } else if (!releasing && side * slip > 0 && side * yaw > 0) {
      // Only unwind a developing slide into the requested turn. Use the
      // stronger of stock rescue and the measured request, never their sum.
      // The real keyboard trial began unwinding at ~1 degree, before
      // meaningful rear slip formed. V2 lets the measured transient build
      // farther before one bounded recovery demand; no target yaw/angle.
      const slide =
        smoothstep(v2 ? 0.035 : 0.015, v2 ? 0.105 : 0.07, side * slip) *
        smoothstep(0.12, 0.7, side * yaw);
      const rearSlip = Math.max(Math.abs(wheels[2].slipAngleRad), Math.abs(wheels[3].slipAngleRad));
      const demand = slide * smoothstep(0.03, 0.075, rearSlip) * smoothstep(5, 10, speed);
      const reserve = 1 - smoothstep(0.8, 1.05, front);
      const counter =
        demand *
        Math.min(lock * (1 + 0.35 * reserve), Math.abs(slip) * 1.65) *
        ((raw.assists?.countersteer ?? 100) / 100);
      if (counter > Math.abs(autoCounter)) {
        target = stock - autoCounter - side * counter;
        this.action = 'recover';
      }
    }

    const next = digitalStep(
      this.afterRad,
      target,
      raw,
      config,
      dt,
      lock * (v2 && !releasing ? 1.35 : 1),
    );
    // Sport can give a long-held key slightly more lock. Hand that stock
    // command back during release so a held key cannot prolong the assist.
    const limit = releasing && raw.steer ? Math.max(lock, Math.abs(stock)) : lock;
    this.afterRad = clamp(next, -limit, limit);
    return this.afterRad;
  }
}
