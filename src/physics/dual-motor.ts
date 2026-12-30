import { clamp } from '../shared/math';
import type { VehiclePreset } from '../shared/presets';
import type { AxleMotorTelemetry } from '../shared/types';
import { evaluateTorqueCurve, type DrivetrainOutput } from './drivetrain';
import type { ElectricDrive } from './electric-drive';

// One machine through a symmetric differential. Rotor speed is estimated from
// the two rolling paths, never from the visual wheel spin or the slip proxy.
class AxleMotor implements AxleMotorTelemetry {
  speedMs = 0;
  rpm = 0;
  limitNm = 0;
  availableNm = 0;
  driveN = 0;
  wheelKW = 0;
  serviceN = 0;
  serviceKW = 0;
  regenN = 0;
  regenKW = 0;
  private contacts = 0;
  private weakN = Infinity;
  private recoverableN = Infinity;

  reset() {
    this.contacts = this.speedMs = 0;
    this.weakN = this.recoverableN = Infinity;
    this.driveN = this.wheelKW = this.serviceN = this.serviceKW = 0;
    this.regenN = this.regenKW = 0;
  }

  observe(vLong: number, gripN: number) {
    this.contacts++;
    this.speedMs += 0.5 * Math.abs(vLong);
    this.weakN = Math.min(this.weakN, gripN);
  }

  limit(p: VehiclePreset, torqueNm: number, powerKW: number) {
    const d = p.drivetrain;
    const reduction = d.finalDriveRatio / p.wheelRadiusM;
    const omega = this.speedMs * reduction;
    this.rpm = (omega * 30) / Math.PI;
    this.limitNm = Math.min(
      evaluateTorqueCurve(this.rpm, d) * torqueNm,
      omega > 0 ? (powerKW * 1000) / omega : Infinity,
    );
    this.availableNm =
      this.contacts === 2
        ? Math.min(this.limitNm, (2 * this.weakN) / (reduction * d.drivetrainEfficiency))
        : 0;
  }

  // The tire solve may reject part of the command. Rolling resistance,
  // handbrake, coasting and ungrounded contacts cannot charge the battery.
  contact(vLong: number, driveN: number, serviceN: number) {
    this.driveN += driveN;
    // Torque opposing a rollback dissipates energy. Only positive work draws here.
    this.wheelKW += Math.max(0, driveN * vLong) / 1000;
    this.serviceN += serviceN;
    this.serviceKW += (serviceN * Math.abs(vLong)) / 1000;
    this.recoverableN = Math.min(this.recoverableN, vLong > 2 ? serviceN : 0);
  }

  candidateN(backdrive: number) {
    return this.contacts === 2 ? Math.min(this.limitNm * backdrive, 2 * this.recoverableN) : 0;
  }

  blend(forceN: number) {
    this.regenN = forceN;
    this.regenKW = (forceN * this.speedMs) / 1000;
  }
}

export class DualMotorDrive {
  readonly front = new AxleMotor();
  readonly rear = new AxleMotor();
  requestedNm = 0;
  wheelKWh = 0;
  gearLossKWh = 0;
  frictionKWh = 0;
  constructor(private readonly battery: ElectricDrive) {}

  resetContacts() {
    this.front.reset();
    this.rear.reset();
  }

  drive(p: VehiclePreset, out: DrivetrainOutput, pedal: number, dt: number) {
    const e = this.battery,
      f = this.front,
      r = this.rear;
    const spec = e.spec.axleMotors!,
      d = p.drivetrain;
    f.limit(p, spec.frontTorqueNm, spec.frontKW);
    r.limit(p, d.peakTorqueNm - spec.frontTorqueNm, p.track!.powerKW - spec.frontKW);
    // The nominal split is a part-load preference. Either motor may take up
    // unused demand, within its own torque, speed, power and contact limits.
    this.requestedNm = (f.limitNm + r.limitNm) * pedal;
    const total = Math.min(this.requestedNm, f.availableNm + r.availableNm);
    const frontNm = clamp(
      total * d.frontTorqueSplit,
      Math.max(0, total - r.availableNm),
      Math.min(total, f.availableNm),
    );
    const rearNm = total - frontNm;
    const shaftKW =
      ((frontNm * f.speedMs + rearNm * r.speedMs) * d.finalDriveRatio) / (1000 * p.wheelRadiusM);
    const supply =
      e.energyKWh <= 0
        ? 0
        : shaftKW > 0
          ? Math.min(1, (e.energyKWh * 3600 * e.spec.efficiency) / (dt * shaftKW))
          : 1;
    const ratio =
      (Math.sign(out.shiftedTo) * supply * d.finalDriveRatio * d.drivetrainEfficiency) / 2;
    out.frontLeftTorqueNm = out.frontRightTorqueNm = frontNm * ratio;
    out.rearLeftTorqueNm = out.rearRightTorqueNm = rearNm * ratio;
  }

  // One DC budget for both axles. Bill only transmitted work. In regeneration
  // the wheel-to-pack efficiency already includes the reverse gear losses.
  settle(p: VehiclePreset, dt: number) {
    const e = this.battery,
      f = this.front,
      r = this.rear;
    const d = p.drivetrain;
    const wheelKW = f.wheelKW + r.wheelKW;
    const hours = dt / 3600;
    if (wheelKW > 0) {
      e.supply(wheelKW / d.drivetrainEfficiency, dt);
      this.wheelKWh += wheelKW * hours;
      this.gearLossKWh += (e.motorKW - wheelKW) * hours;
    }
    e.serviceN = f.serviceN + r.serviceN;
    if (e.serviceN <= 0) return;
    const backdrive = d.finalDriveRatio / (p.wheelRadiusM * d.drivetrainEfficiency);
    const frontN = f.candidateN(backdrive),
      rearN = r.candidateN(backdrive);
    const availableKW = (frontN * f.speedMs + rearN * r.speedMs) / 1000;
    if (wheelKW === 0 && availableKW > 0 && e.energyKWh < e.capacityKWh) {
      e.regenKW = e.harvest(Math.min(availableKW, e.spec.chargeKW), dt);
      const scale = Math.min(1, e.regenKW / availableKW);
      f.blend(frontN * scale);
      r.blend(rearN * scale);
      e.regenN = f.regenN + r.regenN;
    }
    e.frictionN = Math.max(0, e.serviceN - e.regenN);
    this.frictionKWh += Math.max(0, f.serviceKW + r.serviceKW - e.regenKW) * hours;
  }
}
