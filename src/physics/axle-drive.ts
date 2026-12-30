import { clamp } from '../shared/math';
import type { VehiclePreset } from '../shared/presets';
import type { DrivetrainOutput } from './drivetrain';

// Input shaft rotates in the engine's positive direction. A negative gear is
// reverse travel. Negative shaft torque instead means power flows back upstream.
export function gearedTorqueNm(
  inputNm: number,
  gear: number,
  finalDrive: number,
  efficiency: number,
) {
  if (!(efficiency > 0 && efficiency <= 1)) throw RangeError('Invalid driveline efficiency');
  const idealNm = inputNm * gear * finalDrive;
  return inputNm < 0 ? idealNm / efficiency : idealNm * efficiency;
}

// Both speeds must be measured on a common shaft basis. Leave the pair absent
// without those speeds. Neither demand slip nor visual spin is a measurement.
export interface ViscousPair {
  readonly firstRadS: number;
  readonly secondRadS: number;
  readonly gainNmPerRadS: number;
  readonly limitNm: number;
}
export interface Couplings {
  readonly center?: ViscousPair;
  readonly front?: ViscousPair;
  readonly rear?: ViscousPair;
}

export function transferNm(pair: ViscousPair) {
  const { firstRadS, secondRadS, gainNmPerRadS, limitNm } = pair;
  if (
    !Number.isFinite(firstRadS) ||
    !Number.isFinite(secondRadS) ||
    !Number.isFinite(gainNmPerRadS) ||
    gainNmPerRadS < 0 ||
    !Number.isFinite(limitNm) ||
    limitNm < 0
  )
    throw RangeError('Invalid viscous coupling');
  return clamp((firstRadS - secondRadS) * gainNmPerRadS, -limitNm, limitNm);
}

// Requests before contact. The first side is front at the center and left on
// each axle. A passive transfer dissipates q * (firstRadS - secondRadS) watts.
export function splitTorque(
  out: DrivetrainOutput,
  totalNm: number,
  frontShare: number,
  pairs?: Couplings,
) {
  let front = totalNm * frontShare;
  let rear = totalNm * (1 - frontShare);
  if (pairs?.center) {
    const q = transferNm(pairs.center);
    front -= q;
    rear += q;
  }
  out.frontLeftTorqueNm = out.frontRightTorqueNm = front * 0.5;
  out.rearLeftTorqueNm = out.rearRightTorqueNm = rear * 0.5;
  if (pairs?.front) {
    const q = transferNm(pairs.front);
    out.frontLeftTorqueNm -= q;
    out.frontRightTorqueNm += q;
  }
  if (pairs?.rear) {
    const q = transferNm(pairs.rear);
    out.rearLeftTorqueNm -= q;
    out.rearRightTorqueNm += q;
  }
}

// Per-wheel magnitudes before the stop clamp, ABS and tire limits.
export function wheelBrakeDemand(
  out: { serviceBrakeN: number; handbrakeN: number; engineBrakeN: number },
  preset: Readonly<VehiclePreset>,
  drive: Readonly<DrivetrainOutput>,
  service: number,
  hand: number,
  front: boolean,
) {
  const share = front ? preset.frontBrakeBias : 1 - preset.frontBrakeBias;
  out.serviceBrakeN = service * preset.brakeForceMaxN * share * 0.5;
  out.handbrakeN = front ? 0 : hand * preset.handbrakeForceN * 0.5;
  out.engineBrakeN =
    (front ? (drive.engineBrakeFrontExtraN ?? 0) : drive.engineBrakeRearExtraN) * 0.5;
  return out;
}

// The original telemetry uses twice the left request. An asymmetric axle must
// opt into a new physics revision before changing this keyboard input.
export function axlePedalLimit(
  pedal: number,
  radiusM: number,
  gripN: number,
  leftNm: number,
  rightNm: number,
  useAxleSum: boolean,
) {
  const request = useAxleSum ? leftNm + rightNm : leftNm;
  if (request <= 0) return 1;
  const available = pedal * radiusM * 0.94 * (useAxleSum ? 1 : 0.5);
  return (available * gripN) / request;
}
