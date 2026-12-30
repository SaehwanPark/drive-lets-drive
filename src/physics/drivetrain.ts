import { clamp, clamp01, expDamp, smoothstep } from '../shared/math';
import type { DrivetrainConfig, DrivingModeParams } from '../shared/presets';
import { AUTO_REVERSE_SPEED_MS } from '../shared/types';
import { frontClutchTarget, gearedTorqueNm, splitTorque, type CenterGrip } from './axle-drive';

export interface DrivetrainState {
  gear: number; // -1 = R, 0 = N, forward gears
  engineRpm: number;
  frontShare: number;
  centerGrip?: CenterGrip;
  shiftCooldownSec: number;
  tcsFactor: number; // smoothed 0.35..1.0 torque modulation to prevent tick-to-tick chatter
}

export interface DrivetrainOutput {
  frontLeftTorqueNm: number;
  frontRightTorqueNm: number;
  rearLeftTorqueNm: number;
  rearRightTorqueNm: number;
  engineBrakeFrontExtraN?: number;
  engineBrakeRearExtraN: number;
  tcsActive: boolean;
  shiftedFrom: number;
  shiftedTo: number;
}

/**
 * Broad simcade torque curve normalized to [0, 1] across [idleRpm, maxRpm].
 * Gives strong mid-range pull and clean taper near redline.
 */
export function evaluateTorqueCurve(rpm: number, config: Readonly<DrivetrainConfig>): number {
  const curve = config.torqueCurve;
  if (curve) {
    if (rpm <= curve[0]![0]) return curve[0]![1] / config.peakTorqueNm;
    for (let i = 1; i < curve.length; i++) {
      const a = curve[i - 1]!,
        b = curve[i]!;
      if (rpm <= b[0])
        return (a[1] + (b[1] - a[1]) * ((rpm - a[0]) / (b[0] - a[0]))) / config.peakTorqueNm;
    }
    return 0;
  }
  if (config.gearRatios.length === 1 && config.idleRpm === 0)
    return clamp01((config.maxRpm - rpm) / (config.maxRpm - config.redlineRpm));
  const norm = clamp01((rpm - config.idleRpm) / Math.max(config.maxRpm - config.idleRpm, 1));
  if (rpm >= config.maxRpm) return 0.05;
  // Peak around norm = 0.62 with 0.62 baseline torque off idle
  const bell = 1.0 - Math.pow((norm - 0.62) / 0.72, 2);
  const redlineTaper =
    rpm > config.redlineRpm
      ? 1.0 -
        0.55 * clamp01((rpm - config.redlineRpm) / Math.max(config.maxRpm - config.redlineRpm, 1))
      : 1.0;
  return clamp(0.58 + 0.42 * bell, 0.25, 1.0) * redlineTaper;
}

export function gearRatioFor(gear: number, config: Readonly<DrivetrainConfig>): number {
  if (gear === -1) return -config.reverseRatio;
  if (gear >= 1 && gear <= config.gearRatios.length) {
    return config.gearRatios[gear - 1] ?? config.gearRatios[0];
  }
  return 0;
}

export function createDrivetrainState(config: Readonly<DrivetrainConfig>): DrivetrainState {
  return {
    gear: 1,
    engineRpm: config.idleRpm,
    frontShare: config.frontTorqueSplit,
    ...(config.activeCenter && { centerGrip: { frontNm: 0, rearNm: 0, dry: false } }),
    shiftCooldownSec: 0,
    tcsFactor: 1.0,
  };
}

// Rolling starts (including the guide dynamometer) must not coast at 280 km/h
// in first. Pick a legal ratio without changing standstill or older revisions.
export function stageOverrunGear(
  state: DrivetrainState,
  d: Readonly<DrivetrainConfig>,
  speedMs: number,
  radiusM: number,
) {
  if (!d.overrunCc || speedMs <= 0) return;
  const rpm = (speedMs * d.finalDriveRatio * 30) / (radiusM * Math.PI);
  let gear = 1;
  while (gear < d.gearRatios.length && rpm * gearRatioFor(gear, d) >= d.upshiftRpm) gear++;
  state.gear = gear;
  state.engineRpm = clamp(rpm * gearRatioFor(gear, d), d.idleRpm, d.maxRpm);
}

// Four-stroke work per two crank revolutions. The 1.5–2 bar total pumping
// and friction pressure is a shared estimate, not a measured ECU map.
export function overrunTorqueNm(d: Readonly<DrivetrainConfig>, rpm: number, throttle: number) {
  if (!d.overrunCc || rpm <= d.idleRpm || throttle >= 0.08) return 0;
  const engaged = smoothstep(d.idleRpm, d.idleRpm * 1.5, rpm);
  const closed = 1 - smoothstep(0, 0.08, throttle);
  const pressurePa = 150000 + 50000 * clamp01(rpm / d.redlineRpm);
  return (pressurePa * d.overrunCc * 1e-6 * engaged * closed) / (4 * Math.PI);
}

/**
 * Updates automatic/manual gearbox, RPM, torque split across FF/FR/AWD/RR,
 * TCS slip limiting, and lift-off engine braking for RR personality.
 */
export function stepDrivetrain(
  state: DrivetrainState,
  config: Readonly<DrivetrainConfig>,
  mode: Readonly<DrivingModeParams>,
  throttle: number,
  brake: number,
  forwardSpeedMs: number,
  wheelRadiusM: number,
  avgDrivenSlipRatio: number,
  shiftRequest: -1 | 0 | 1,
  dt: number,
  out: DrivetrainOutput,
): DrivetrainOutput {
  out.shiftedFrom = state.gear;
  out.shiftedTo = state.gear;
  out.tcsActive = false;

  if (state.shiftCooldownSec > 0) {
    state.shiftCooldownSec = Math.max(0, state.shiftCooldownSec - dt);
  }

  // Handle seamless reverse/forward auto direction switch when nearly stopped
  if (
    state.gear >= 1 &&
    forwardSpeedMs < AUTO_REVERSE_SPEED_MS &&
    brake > 0.35 &&
    throttle < 0.05
  ) {
    state.gear = -1;
    state.shiftCooldownSec = 0.25;
  } else if (state.gear === -1 && forwardSpeedMs > -0.8 && throttle > 0.2) {
    state.gear = 1;
    state.shiftCooldownSec = 0.25;
  }

  const absForwardSpeed = Math.abs(forwardSpeedMs);
  const radius = Math.max(wheelRadiusM, 0.1);
  const wheelOmega = absForwardSpeed / radius;
  const currentRatio = Math.abs(gearRatioFor(state.gear, config));
  const coupledRpm =
    currentRatio > 0
      ? (wheelOmega * currentRatio * config.finalDriveRatio * 60) / (Math.PI * 2)
      : config.idleRpm;

  // Target RPM blends clutch slip near standstill with locked driveline at speed
  const launch = clamp01(1 - absForwardSpeed / 6);
  const launchSlipRpm = config.idleRpm + throttle * 2100 * launch;
  const targetRpm = clamp(
    Math.max(coupledRpm, launchSlipRpm, config.idleRpm),
    config.idleRpm,
    config.maxRpm,
  );
  state.engineRpm =
    config.gearRatios.length === 1 && config.idleRpm === 0
      ? coupledRpm
      : expDamp(state.engineRpm, targetRpm, 18, dt);

  // Automatic or requested shifts for forward gears
  if (state.gear >= 1 && state.shiftCooldownSec <= 0) {
    const canDownshift =
      state.gear > 1 &&
      (!config.overrunCc ||
        coupledRpm * gearRatioFor(state.gear - 1, config) <= currentRatio * config.maxRpm);
    if (shiftRequest === 1 && state.gear < config.gearRatios.length) {
      state.gear += 1;
      state.shiftCooldownSec = 0.22;
    } else if (shiftRequest === -1 && canDownshift) {
      state.gear -= 1;
      state.shiftCooldownSec = 0.22;
    } else if (
      state.engineRpm >= config.upshiftRpm &&
      state.gear < config.gearRatios.length &&
      (throttle > 0.1 || (config.overrunCc !== undefined && coupledRpm >= config.maxRpm))
    ) {
      state.gear += 1;
      state.shiftCooldownSec = 0.28;
    } else if (state.engineRpm <= config.downshiftRpm && canDownshift && forwardSpeedMs > 1.5) {
      state.gear -= 1;
      state.shiftCooldownSec = 0.22;
    }
  }

  out.shiftedTo = state.gear;

  // In reverse, the brake pedal acts as reverse throttle while throttle applies service brake.
  const effectiveDriveThrottle =
    state.gear === -1
      ? forwardSpeedMs < -0.5 && throttle > 0.1
        ? 0
        : clamp01(brake)
      : clamp01(throttle);

  // Smoothed Traction Control System (TCS) holds tires near the Wide Slip Plateau without 60Hz chatter
  const tcsTriggerSlip = 0.14;
  let targetTcsFactor = 1.0;
  if (
    effectiveDriveThrottle > 0.05 &&
    avgDrivenSlipRatio > tcsTriggerSlip &&
    mode.tcsStrength > 0.01
  ) {
    const excess = clamp01((avgDrivenSlipRatio - tcsTriggerSlip) / 0.45);
    targetTcsFactor = 1.0 - excess * mode.tcsStrength * 0.48;
  }
  const tcsRate = targetTcsFactor < state.tcsFactor ? 24 : 7.5;
  state.tcsFactor = clamp(expDamp(state.tcsFactor, targetTcsFactor, tcsRate, dt), 0.45, 1.0);
  out.tcsActive = state.tcsFactor < 0.94;

  const ratio = gearRatioFor(state.gear, config);
  const engineTorqueNm =
    evaluateTorqueCurve(state.engineRpm, config) *
    config.peakTorqueNm *
    effectiveDriveThrottle *
    state.tcsFactor;
  // Resolve light pedal and backdrive at the crank first. Only one path
  // reaches the tyres, with efficiency in the direction of power flow.
  const dragNm =
    config.overrunCc && ratio > 0 && forwardSpeedMs > 0
      ? overrunTorqueNm(
          config,
          (wheelOmega * ratio * config.finalDriveRatio * 30) / Math.PI,
          throttle,
        )
      : 0;
  const wheelNm = gearedTorqueNm(
    engineTorqueNm - dragNm,
    ratio,
    config.finalDriveRatio,
    config.drivetrainEfficiency,
  );

  // Keep the existing +.018 / −.009 per 120 Hz tick slew. No clutch
  // carry-over into reverse, and no new engagement under braking.
  if (config.activeCenter && state.centerGrip && state.gear > 0) {
    const target = brake > 0 ? 0 : frontClutchTarget(wheelNm, state.centerGrip, launch);
    state.frontShare += clamp(target - state.frontShare, -1.08 * dt, 2.16 * dt);
  } else state.frontShare = config.frontTorqueSplit;
  splitTorque(out, dragNm > engineTorqueNm ? 0 : wheelNm, state.frontShare);

  // Off-throttle lift-off oversteer cue (pronounced on RR classics)
  const offThrottle = state.gear >= 1 && throttle < 0.08 && forwardSpeedMs > 8;
  const coastN = config.overrunCc
    ? dragNm > engineTorqueNm
      ? -wheelNm / radius
      : 0
    : offThrottle
      ? config.liftOffOversteerFactor * clamp01((forwardSpeedMs - 8) / 22) * 1400
      : 0;
  // A single empirical overrun force budget, independent of the service brakes.
  out.engineBrakeFrontExtraN = config.coastBraking === 'driven' ? coastN * state.frontShare : 0;
  out.engineBrakeRearExtraN = coastN - out.engineBrakeFrontExtraN;

  return out;
}

// Resolve the final wheel request against current load, after pedal and turn assist.
// At 1.15 of peak the Civic's estimated slip is 0.254, inside the wide plateau.
// Reserve more lateral force near full lock. Never scale down an already smaller request.
export function availableDriveForce(
  request: number,
  peak: number,
  steer: number,
  slipAngle: number,
  mode: DrivingModeParams,
): number {
  if (mode.mode !== 'Comfort' || request <= 0) return request;
  const turning =
    clamp01((Math.abs(steer) - 0.55) / 0.4) * clamp01((Math.abs(slipAngle) - 0.04) / 0.1);
  return Math.min(request, peak * (1.15 - 0.55 * turning));
}

// Legacy request bias only. Positive yaw demand moves torque right.
// Equal total Nm does not establish a power balance at unequal shaft speeds.
export function vectorRear(
  out: DrivetrainOutput,
  speed: number,
  steer: number,
  yaw: number,
  wheelbase: number,
) {
  const total = out.rearLeftTorqueNm + out.rearRightTorqueNm;
  if (total <= 0 || speed <= 4 || Math.abs(steer) < 0.005) return;
  const desired = clamp((Math.tan(steer) * speed) / wheelbase, -10 / speed, 10 / speed);
  const share = clamp((desired - yaw) * 0.72, -0.15, 0.15);
  out.rearRightTorqueNm = total * (0.5 + share);
  out.rearLeftTorqueNm = total - out.rearRightTorqueNm;
}
