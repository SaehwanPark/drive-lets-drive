import { clamp01 } from '../shared/math';
import type { HybridSpec, VehiclePreset } from '../shared/presets';
import type { HybridContact, HybridTelemetry, SplitTelemetry, WheelIndex } from '../shared/types';
import {
  evaluateTorqueCurve,
  gearRatioFor,
  overrunTorqueNm,
  type DrivetrainOutput,
} from './drivetrain';
import type { ElectricDrive } from './electric-drive';
import type { TrackDynamics } from './track-dynamics';

function wheel(): HybridContact {
  return {
    speedMs: 0,
    treadMs: 0,
    driveSlip: 0,
    peakN: 0,
    driveLimitN: 0,
    gripN: 0,
    driveN: 0,
    serviceN: 0,
    regenN: 0,
    engineBrakeN: 0,
  };
}

function workKW(w: HybridContact) {
  // Opposing a rollback is not positive propulsion and cannot charge the pack.
  return Math.max(0, w.driveN * w.speedMs) / 1000;
}

function slipKW(w: HybridContact) {
  return Math.max(0, w.driveN * (w.treadMs - w.speedMs)) / 1000;
}

// Separate front reductions. Estimate tread speed from the last contact.
// Each machine has its own torque, rev, power and contact limits.
function frontLimitNm(h: HybridSpec, omega: number) {
  const rpm = (omega * 30) / Math.PI;
  const taper = clamp01((h.independentFront!.maxRpm - rpm) / 1500);
  return 0.5 * Math.min(h.frontTorqueNm * taper, omega > 0 ? (h.frontKW * 1000) / omega : Infinity);
}

export class SplitHybridDrive implements HybridTelemetry, SplitTelemetry {
  readonly wheels = [wheel(), wheel(), wheel(), wheel()] as const;
  engineKW = 0;
  crankKW = 0;
  frontKW = 0;
  generatorKW = 0;
  compressorKW = 0;
  outputKW = 0;
  governor = 1;
  ventRad = 0;
  boost = 0;
  clutch = 0;
  selectorSec = 0;
  frontSlipKW = 0;
  rearSlipKW = 0;
  private first = true;
  crankRpm = 0;
  engineNm = 0;
  crankNm = 0;
  wheelKW = 0;
  gearLossKW = 0;
  clutchLossKW = 0;
  frictionKW = 0;
  engineBrakeKW = 0;
  private slipRadS = 0;
  private crankFraction = 0;
  private reduction = 0;
  private regenLeftN = 0;
  private regenRightN = 0;

  constructor(
    readonly spec: HybridSpec,
    readonly electric: ElectricDrive,
  ) {
    this.ventRad = spec.frontFlapRad;
  }

  resetContacts() {
    for (let i = 0; i < 4; i++) {
      const w = this.wheels[i]!;
      // Keep just the last positive slip for the next shaft-speed estimate.
      w.speedMs =
        w.treadMs =
        w.peakN =
        w.driveLimitN =
        w.gripN =
        w.driveN =
        w.serviceN =
        w.regenN =
        w.engineBrakeN =
          0;
    }
  }

  observe(i: WheelIndex, speed: number, grip: number, peak: number) {
    const w = this.wheels[i];
    w.speedMs = speed;
    w.gripN = grip;
    w.peakN = peak;
  }

  // The automatic selector follows the driven rears. The governor, load
  // transfer and aerodynamic forces still see the actual body velocity.
  gearboxSpeed(speed: number) {
    return speed > 0
      ? speed * (1 + 0.5 * (this.wheels[2].driveSlip + this.wheels[3].driveSlip))
      : speed;
  }

  private engage(changed: boolean, speed: number, pedal: number, dt: number) {
    const actuator = this.spec.independentFront!;
    // A moving staged car starts in its selected gear, a stationary one open.
    if (this.first) {
      this.clutch = Math.abs(speed) > 0.1 ? 1 : 0;
      this.first = false;
    }
    if (changed) {
      this.clutch = 0;
      this.selectorSec = actuator.selectorSec;
    }
    const selecting = Math.min(dt, this.selectorSec);
    this.selectorSec -= selecting;
    if (Math.abs(speed) <= 0.1 && pedal === 0) this.clutch = 0;
    else this.clutch = Math.min(1, this.clutch + (dt - selecting) / actuator.clutchSec);
  }

  contact(i: WheelIndex, drive: number, service: number, overrun: number) {
    const w = this.wheels[i];
    w.driveN = drive;
    w.serviceN = service;
    w.engineBrakeN = overrun;
  }

  deliver(
    p: VehiclePreset,
    out: DrivetrainOutput,
    input: Readonly<TrackDynamics['input']>,
    dt: number,
  ) {
    const { speed, throttle, brake, lateral, traction } = input;
    const d = p.drivetrain,
      h = this.spec,
      e = this.electric;
    const radius = p.wheelRadiusM,
      eta = d.drivetrainEfficiency;
    const reverse = out.shiftedTo < 0;
    this.governor = clamp01((h.limiterKmh - speed * 3.6) / 0.6);
    const pedal = brake > 0 || out.shiftedTo === 0 ? 0 : throttle * traction * this.governor;
    const reserve = clamp01(e.energyKWh / h.reserveKWh);
    const assist = reverse ? 0 : pedal * reserve;

    this.engage(out.shiftedFrom !== out.shiftedTo, speed, pedal, dt);
    // Invert the rig's elastic longitudinal demand (kappa = F / peak *
    // knee / .95). A traction request cannot spend the remaining lateral
    // budget twice. Do not reduce the service brake or the friction circle.
    const elastic = (0.95 * h.independentFront!.driveSlip) / p.tire.slipRatioPlateauStart;
    for (let i = 0; i < 4; i++) {
      const w = this.wheels[i]!;
      w.driveLimitN = reverse ? w.gripN : Math.min(w.gripN, elastic * w.peakN);
      const pulling =
        !reverse && pedal > 0 && w.speedMs > 0 && w.driveLimitN > 0 && (i < 2 || this.clutch > 0);
      w.treadMs = pulling ? w.speedMs * (1 + w.driveSlip) : w.speedMs;
    }
    const left = this.wheels[0],
      right = this.wheels[1];
    const front = h.frontRatio / radius;
    const omegaL = Math.abs(left.treadMs) * front,
      omegaR = Math.abs(right.treadMs) * front;
    e.begin(speed, throttle, brake, lateral, ((omegaL + omegaR) * 15) / Math.PI, dt);
    this.ventRad = h.frontFlapRad * (1 - e.opening);
    const limitL = frontLimitNm(h, omegaL),
      limitR = frontLimitNm(h, omegaR);
    const requestL = Math.min(assist * limitL * front * eta, left.driveLimitN);
    const requestR = Math.min(assist * limitR * front * eta, right.driveLimitN);
    // Reverse power flow through each reduction. Recovery efficiency already
    // includes this gear loss at the wheel-to-pack boundary.
    this.regenLeftN = left.speedMs > 2 && !reverse ? (limitL * front) / eta : 0;
    this.regenRightN = right.speedMs > 2 && !reverse ? (limitR * front) / eta : 0;

    const rl = this.wheels[2],
      rr = this.wheels[3];
    const ratio = Math.abs(gearRatioFor(out.shiftedTo, d)) * d.finalDriveRatio;
    this.reduction = ratio / radius;
    const rolling = (Math.abs(rl.treadMs) + Math.abs(rr.treadMs)) * 0.5 * this.reduction;
    // Resolve rear power at the engaged ratio. During launch only, allow
    // positive slip at the input of the clutch and account for its heat.
    const launchRpm = Math.abs(speed) < 6 ? input.rpm : d.idleRpm;
    const shaft = Math.max(rolling, (launchRpm * Math.PI) / 30);
    this.slipRadS = shaft - rolling;
    this.crankRpm = (shaft * 30) / Math.PI;
    const revCut = this.crankRpm >= d.maxRpm;
    const demand = revCut ? 0 : pedal * clamp01((this.crankRpm - 1500) / 2000);
    const spool = Math.max(0, demand - this.boost);
    this.compressorKW =
      !h.electricCompressor || reverse || spool < 0.003
        ? 0
        : Math.min(
            spool * reserve * h.generatorKW * 0.36,
            (e.energyKWh * 3600 * e.spec.efficiency) / dt,
          );
    const rate = demand > this.boost ? 4.8 + this.compressorKW * 0.28 : 10;
    this.boost += (demand - this.boost) * (1 - Math.exp(-dt * rate));

    const curve = evaluateTorqueCurve(this.crankRpm, d) * d.peakTorqueNm;
    const fired = revCut
      ? 0
      : pedal * Math.min(curve * (0.68 + 0.32 * this.boost), (h.engineKW * 1000) / shaft);
    const drag = reverse ? 0 : overrunTorqueNm(d, (rolling * 30) / Math.PI, pedal);
    const engine = Math.max(0, fired - drag) * this.clutch;
    const crank =
      revCut || fired < drag
        ? 0
        : assist * this.clutch * Math.min(h.crankNm, (h.crankKW * 1000) / shaft);
    // No measured lock map. Use an equal pair bounded by the weaker tyre.
    const pair = 2 * Math.min(rl.driveLimitN, rr.driveLimitN);
    const rearLimitNm = ratio ? pair / (this.reduction * eta) : 0;
    const contactScale = engine + crank > 0 ? Math.min(1, rearLimitNm / (engine + crank)) : 0;
    out.engineBrakeFrontExtraN = 0;
    out.engineBrakeRearExtraN = Math.min(
      2 * Math.min(rl.gripN, rr.gripN),
      (Math.max(0, drag - fired) * this.clutch * this.reduction) / eta,
    );

    // Reserve from the opening balance. A later exhaust deposit cannot
    // fund this tick. The two front motors never inherit the rear gear.
    const demandKW =
      (requestL * Math.abs(left.treadMs) + requestR * Math.abs(right.treadMs)) / (1000 * eta) +
      (crank * contactScale * shaft) / 1000;
    const budgetKW = Math.max(0, (e.energyKWh * 3600 * e.spec.efficiency) / dt - this.compressorKW);
    const supply = demandKW > 0 ? Math.min(1, budgetKW / demandKW) : 1;
    out.frontLeftTorqueNm = requestL * supply * radius;
    out.frontRightTorqueNm = requestR * supply * radius;
    this.engineNm = engine * contactScale;
    this.crankNm = crank * contactScale * supply;
    const sum = this.engineNm + this.crankNm;
    this.crankFraction = sum > 0 ? this.crankNm / sum : 0;
    out.rearLeftTorqueNm = out.rearRightTorqueNm = (reverse ? -0.5 : 0.5) * sum * ratio * eta;
  }

  // Reconcile once, using only forces transmitted after combined slip.
  settle(p: VehiclePreset, dt: number) {
    const e = this.electric,
      h = this.spec,
      eta = p.drivetrain.drivetrainEfficiency;
    const left = this.wheels[0],
      right = this.wheels[1];
    const rl = this.wheels[2],
      rr = this.wheels[3];
    const front = workKW(left) + workKW(right),
      rear = workKW(rl) + workKW(rr);
    this.wheelKW = front + rear;
    this.frontSlipKW = slipKW(left) + slipKW(right);
    this.rearSlipKW = slipKW(rl) + slipKW(rr);
    this.gearLossKW = (this.wheelKW + this.frontSlipKW + this.rearSlipKW) * (1 / eta - 1);
    const rearNm = this.reduction ? Math.abs(rl.driveN + rr.driveN) / (this.reduction * eta) : 0;
    this.clutchLossKW = (rearNm * this.slipRadS) / 1000;
    const input = (rear + this.rearSlipKW) / eta + this.clutchLossKW;
    this.crankKW = input * this.crankFraction;
    this.engineKW = input - this.crankKW;
    this.frontKW = (front + this.frontSlipKW) / eta;
    this.outputKW = input + this.frontKW;
    e.supply(this.frontKW + this.crankKW + this.compressorKW, dt);
    this.generatorKW =
      this.compressorKW === 0 && rear > 0 && this.engineKW > 0 && rl.driveN + rr.driveN > 0
        ? e.harvest(h.generatorKW * this.boost * (this.engineKW / h.engineKW), dt)
        : 0;

    e.serviceN = left.serviceN + right.serviceN + rl.serviceN + rr.serviceN;
    const l = Math.min(left.serviceN, this.regenLeftN),
      r = Math.min(right.serviceN, this.regenRightN);
    const available = (l * left.speedMs + r * right.speedMs) / 1000;
    if (available > 0 && this.outputKW === 0 && this.compressorKW === 0) {
      e.regenKW = e.harvest(Math.min(available, e.spec.chargeKW), dt);
      const scale = Math.min(1, e.regenKW / available);
      left.regenN = l * scale;
      right.regenN = r * scale;
      e.regenN = left.regenN + right.regenN;
    }
    e.frictionN = Math.max(0, e.serviceN - e.regenN);
    this.frictionKW = this.engineBrakeKW = 0;
    for (let i = 0; i < 4; i++) {
      const w = this.wheels[i]!;
      const k = Math.abs(w.speedMs) / 1000;
      // Use the transmitted positive force, not the pedal, to advance the
      // one-tick estimate. Braking, lift and unloaded contacts clear it.
      w.driveSlip =
        w.peakN > 0 && w.driveN > 0 && w.speedMs >= 0
          ? Math.min(
              h.independentFront!.driveSlip,
              (w.driveN * p.tire.slipRatioPlateauStart) / (0.95 * w.peakN),
            )
          : 0;
      this.frictionKW += (w.serviceN - w.regenN) * k;
      this.engineBrakeKW += w.engineBrakeN * k;
    }
  }
}
