import type { TrackDynamics } from './track-dynamics';
import { clamp, clamp01 } from '../shared/math';
import type { HybridSpec, VehiclePreset } from '../shared/presets';
import type { HybridTelemetry, SprintTelemetry, WheelIndex } from '../shared/types';
import type { ElectricDrive } from './electric-drive';
import {
  evaluateTorqueCurve,
  gearRatioFor,
  overrunTorqueNm,
  type DrivetrainOutput,
} from './drivetrain';
import { SprintAxle, trimBrake } from './sprint-axle';

// V4 through the sequential rear box. The front MGU can fill a gap,
// recover or coast. The exhaust turbine has no drive connection.
export class SprintHybridDrive implements HybridTelemetry, SprintTelemetry {
  private readonly front = new SprintAxle();
  private readonly rear = new SprintAxle();
  readonly wheels = [this.front.left, this.front.right, this.rear.left, this.rear.right] as const;
  engineKW = 0;
  readonly crankKW = 0;
  readonly crankNm = 0;
  readonly compressorKW = 0;
  readonly governor = 1;
  frontKW = 0;
  generatorKW = 0;
  outputKW = 0;
  ventRad: number;
  boost = 0;
  clutch = 0;
  selectorSec = 0;
  crankRpm = 0;
  engineNm = 0;
  boostRequest = 0;
  mguTorqueNm = 0;
  regenTorqueNm = 0;
  brakeYawRequestNm = 0;
  brakeYawNm = 0;
  frontSlipKW = 0;
  rearSlipKW = 0;
  wheelKW = 0;
  gearLossKW = 0;
  clutchLossKW = 0;
  frictionKW = 0;
  engineBrakeKW = 0;
  private first = true;
  private changing = false;
  private clutchSpeed = 0;
  private regenLimitN = 0;
  private frontTrim = 0;
  private rearTrim = 0;
  private overrun = 0;

  constructor(
    readonly spec: HybridSpec,
    readonly electric: ElectricDrive,
  ) {
    this.ventRad = spec.frontFlapRad;
  }
  resetContacts() {
    for (let i = 0; i < 4; i++) this.wheels[i]!.reset();
  }
  observe(i: WheelIndex, speed: number, grip: number, peak: number) {
    const w = this.wheels[i];
    w.speedMs = speed;
    w.gripN = grip;
    w.peakN = peak;
  }
  contact(i: WheelIndex, drive: number, service: number, overrun: number) {
    const w = this.wheels[i];
    w.driveN = drive;
    w.serviceN = service;
    w.engineBrakeN = overrun;
  }
  gearboxSpeed(speed: number) {
    const r = this.rear;
    return speed > 0 ? speed * (1 + 0.5 * (r.left.driveSlip + r.right.driveSlip)) : speed;
  }
  private shift(changed: boolean, speed: number, pedal: number, dt: number) {
    const a = this.spec.sprintAxle!;
    if (this.first) {
      this.clutch = Math.abs(speed) > 0.1 ? 1 : 0;
      this.first = false;
    }
    if (changed) {
      this.clutch = 0;
      this.selectorSec = a.cutSec;
      this.changing = true;
    }
    const cut = Math.min(dt, this.selectorSec);
    this.selectorSec -= cut;
    if (Math.abs(speed) <= 0.1 && !pedal) {
      this.clutch = 0;
      this.changing = false;
    } else {
      this.clutch = Math.min(
        1,
        this.clutch + (dt - cut) / (this.changing ? a.engageSec : a.launchSec),
      );
      if (this.clutch === 1) this.changing = false;
    }
  }
  deliver(
    p: VehiclePreset,
    out: DrivetrainOutput,
    input: Readonly<TrackDynamics['input']>,
    dt: number,
  ) {
    const { speed, throttle, brake, lateral, traction } = input;
    const h = this.spec,
      a = h.sprintAxle!,
      e = this.electric,
      d = p.drivetrain;
    const eta = d.drivetrainEfficiency,
      radius = p.wheelRadiusM;
    const reverse = out.shiftedTo < 0;
    const pedal = brake > 0 || out.shiftedTo === 0 ? 0 : throttle * traction;
    const front = this.front,
      rear = this.rear;
    front.prepare(p.tire.slipRatioPlateauStart);
    rear.prepare(p.tire.slipRatioPlateauStart);
    this.shift(out.shiftedFrom !== out.shiftedTo, speed, pedal, dt);

    const ratio = (Math.abs(gearRatioFor(out.shiftedTo, d)) * d.finalDriveRatio) / radius;
    const floor = (Math.max(d.idleRpm, Math.abs(speed) < 6 ? input.rpm : 0) * Math.PI) / 30;
    const rolling = rear.speed * ratio;
    const shaft = Math.max(rolling, floor);
    const rpm = (shaft * 30) / Math.PI;
    const demand = pedal * clamp01((rpm - d.idleRpm) / 2000);
    this.boost += (demand - this.boost) * (1 - Math.exp(-dt * (demand > this.boost ? 4.8 : 10)));
    const potential = evaluateTorqueCurve(rpm, d) * d.peakTorqueNm;
    const fired =
      pedal * Math.min(potential * (0.68 + 0.32 * this.boost), (1000 * h.engineKW) / shaft);
    const drag = reverse ? 0 : overrunTorqueNm(d, (rolling * 30) / Math.PI, pedal);
    const demandN = Math.max(0, fired - drag) * ratio * eta * 0.5;
    const v4Limit = ratio
      ? rear.limit(
          1000 * h.engineKW * pedal * this.clutch * eta,
          (d.maxRpm * Math.PI) / (30 * ratio),
        )
      : 0;
    const rearN = Math.min(demandN * this.clutch, v4Limit);
    const tread = rear.request(rearN);
    this.clutchSpeed = ratio ? Math.max(0, floor / ratio - tread) : 0;
    this.crankRpm = (Math.max(floor, tread * ratio) * 30) / Math.PI;
    this.engineNm = ratio ? (2 * rearN) / (ratio * eta) : 0;
    this.overrun = Math.min(
      rear.left.gripN,
      rear.right.gripN,
      (Math.max(0, drag - fired) * this.clutch * ratio) / (2 * eta),
    );
    out.engineBrakeRearExtraN = 2 * this.overrun;
    out.engineBrakeFrontExtraN = 0;
    out.rearLeftTorqueNm = out.rearRightTorqueNm = (reverse ? -1 : 1) * rearN * radius;

    // Demand beyond the V4 (spool, cut, rear grip) and the share of its
    // rated power needed for road load. The 70% pedal gate is an estimate.
    const reduction = h.frontRatio / radius;
    const torqueN = h.frontTorqueNm * reduction * eta * 0.5;
    const deficit = torqueN ? clamp01((demandN - rearN) / torqueN) : 0;
    const load =
      Math.max(0, speed) *
      (0.6125 * p.dragAreaCdA * (1 - e.spec.dragReduction) * speed * speed + p.rollingResistanceN);
    const gap = Math.max(
      1 - this.clutch,
      1 - this.boost,
      deficit,
      clamp01(load / (1000 * h.engineKW * eta)),
    );
    const boost = h.temporaryBoost
      ? clamp01((pedal - a.boostPedal) / (1 - a.boostPedal)) * gap
      : pedal;
    this.boostRequest = reverse ? 0 : boost * clamp01(e.energyKWh / h.reserveKWh);
    // Opening balance only. No same-tick borrowing from the exhaust ERS.
    const budget = Math.min(
      1000 * h.frontKW * this.boostRequest,
      (e.energyKWh * 3600000 * e.spec.efficiency) / dt,
    );
    const maxSpeed = (a.maxRpm * Math.PI) / (30 * reduction);
    const f = Math.min(torqueN * this.boostRequest, front.limit(budget * eta, maxSpeed));
    this.mguTorqueNm = (2 * f) / (reduction * eta);
    const motorRpm = (front.request(f) * reduction * 30) / Math.PI;
    e.begin(speed, throttle, brake, lateral, motorRpm, dt);
    this.ventRad = h.frontFlapRad * (1 - e.opening);
    out.frontLeftTorqueNm = out.frontRightTorqueNm = f * radius;
    // Recovery runs back through the same pair. The wheel-to-store
    // recovery factor already includes the reduction loss.
    this.regenLimitN =
      !reverse &&
      brake > 0 &&
      front.speed < maxSpeed &&
      front.left.speedMs > 2 &&
      front.right.speedMs > 2
        ? Math.min(h.frontTorqueNm * reduction, (1000 * h.frontKW) / front.speed) / (2 * eta)
        : 0;
  }

  // Estimate four-channel brake-by-wire trim from yaw-rate error. Close
  // the gap over the nominal straight braking time m*v/F, with no
  // independent yaw impulse. Each axle retains its original pedal sum.
  balance(
    p: VehiclePreset,
    steer: number,
    yaw: number,
    inertia: number,
    brake: number,
    speed: number,
  ) {
    this.frontTrim = this.rearTrim = this.brakeYawRequestNm = this.brakeYawNm = 0;
    if (brake <= 0 || speed <= 3) return;
    const force = p.brakeForceMaxN * brake;
    const curvature = Math.tan(steer) / (p.frontAxleZM + p.rearAxleZM);
    const cap =
      (this.front.left.peakN +
        this.front.right.peakN +
        this.rear.left.peakN +
        this.rear.right.peakN) /
      (p.massKg * speed);
    const target = clamp(speed * curvature, -cap, cap);
    this.brakeYawRequestNm = (inertia * (target - yaw) * force) / (p.massKg * speed);
    const delta = this.brakeYawRequestNm / (2 * p.halfTrackM);
    const bias = p.frontBrakeBias;
    this.frontTrim = trimBrake(this.front, delta * bias, force * bias * 0.5, 0);
    this.rearTrim = trimBrake(
      this.rear,
      delta * (1 - bias),
      force * (1 - bias) * 0.5,
      this.overrun,
    );
    this.brakeYawNm = 2 * p.halfTrackM * (this.frontTrim + this.rearTrim);
  }
  serviceDemand(i: WheelIndex, base: number) {
    const trim = i < 2 ? this.frontTrim : this.rearTrim;
    return base + (i % 2 ? -trim : trim);
  }

  // Reconcile only after the tire and ABS solve. Charge power is measured
  // on the wheel side for KERS and at the turbine for exhaust recovery.
  settle(p: VehiclePreset, dt: number) {
    const e = this.electric,
      h = this.spec,
      eta = p.drivetrain.drivetrainEfficiency;
    const front = this.front,
      rear = this.rear;
    front.settle();
    rear.settle();
    this.frontSlipKW = front.slipKW;
    this.rearSlipKW = rear.slipKW;
    this.wheelKW = front.workKW + rear.workKW;
    this.gearLossKW = (this.wheelKW + front.slipKW + rear.slipKW) * (1 / eta - 1);
    this.clutchLossKW =
      (Math.abs(rear.left.driveN + rear.right.driveN) * this.clutchSpeed) / (eta * 1000);
    this.frontKW = (front.workKW + front.slipKW) / eta;
    this.engineKW = (rear.workKW + rear.slipKW) / eta + this.clutchLossKW;
    this.outputKW = this.engineKW + this.frontKW;
    e.supply(this.frontKW, dt);
    // The ERS proxy requires forward wheel work. A stationary hot
    // clutch must not be enough to replenish an otherwise empty store.
    this.generatorKW =
      rear.workKW > 0 && rear.left.driveN + rear.right.driveN > 0 && !this.regenLimitN
        ? e.harvest((h.generatorKW * this.boost * this.engineKW) / h.engineKW, dt)
        : 0;
    const common = Math.min(this.regenLimitN, front.left.serviceN, front.right.serviceN);
    if (common > 0 && this.outputKW === 0) {
      const v = 2 * front.speed;
      e.regenKW = e.harvest(Math.min(e.spec.chargeKW, (common * v) / 1000), dt);
      front.left.regenN = front.right.regenN = (e.regenKW * 1000) / v;
      e.regenN = 2 * front.left.regenN;
    }
    this.regenTorqueNm = (e.regenN * p.wheelRadiusM * eta) / h.frontRatio;
    this.frictionKW = this.engineBrakeKW = 0;
    for (let i = 0; i < 4; i++) {
      const w = this.wheels[i]!;
      const k = Math.abs(w.speedMs) / 1000;
      e.serviceN += w.serviceN;
      this.frictionKW += (w.serviceN - w.regenN) * k;
      this.engineBrakeKW += w.engineBrakeN * k;
    }
    e.frictionN = Math.max(0, e.serviceN - e.regenN);
  }
}
