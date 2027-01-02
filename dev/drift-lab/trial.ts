import { mountainSimulation } from '../../src/mountain-simulation';
import type { MountainCar } from '../../src/shared/mountain-cars';
import { TrackPosition } from '../../src/shared/circuit/track';
import { FIXED_DT, type RawInputFrame, type VehicleSnapshot } from '../../src/shared/types';
import { clamp, radToDeg, yawFromQuat } from '../../src/shared/math';
import { makeInput } from '../headless/scenarios';
import { makeCourse, targetPoint, type LabCourse } from './course';
import { observeRig, type AssistTrace } from './rig-observer';

export type Maneuver = 'grip' | 'flick' | 'trail';
export type Input = readonly [gas: number, brake: number, steer: number];
type Observation = ReturnType<ReturnType<typeof observeRig>['step']>;
export type TrialRow = {
  tick: number;
  phase: string;
  s: number;
  lateral: number;
  x: number;
  z: number;
  headingDeg: number;
  speedKmh: number;
  forwardMs: number;
  lateralMs: number;
  betaDeg: number;
  yawRadS: number;
  yawAcceleration: number;
  ground: number;
  hits: number;
  penalty: string | null;
  gear: number;
  engineRpm: number;
  countersteerDeg: number;
  tcs: boolean;
  abs: boolean;
  wheel: readonly {
    surface: string;
    steerDeg: number;
    alphaDeg: number;
    kappa: number;
    loadN: number;
    fxN: number;
    fyN: number;
    use: number;
    requestNm: number | null;
    serviceN: number;
    handN: number;
    overrunN: number;
  }[];
  obs: Omit<Observation, 'brakes'>;
};
export type Tape = { readonly frames: readonly Input[]; readonly entryTick: number };
export type Trial = {
  readonly car: MountainCar;
  readonly name: string;
  readonly maneuver: Maneuver;
  readonly targetKmh: number;
  readonly preset: Readonly<
    ReturnType<Awaited<ReturnType<typeof mountainSimulation>>['getPreset']>
  >;
  readonly seed: number;
  readonly dt: number;
  readonly tape: Tape;
  readonly stop: string;
  readonly rows: readonly TrialRow[];
};

// No handbrake, no drift key. The flip and the subsequent steering,
// service brake and throttle are fixed raw values for causal comparisons.
// This is an input hypothesis, NOT a guarantee of a valid corner line.
export function manualManeuver(kind: 'flick' | 'trail', i: number): Input {
  if (i < 22) return [0.18, 0, -0.75];
  if (i < 50) return [0, kind === 'trail' ? 0.32 : 0, 1];
  if (i < 126) return [0, 0, 1];
  if (i < 345) return [0.18, 0, 0.47];
  if (i < 365) return [0.18, 0, 0.3];
  if (i < 390) return [0.23, 0, -0.35];
  return [0.23, 0, 0];
}

export const labSeed = 71;
export async function runTrial(args: {
  car: MountainCar;
  name: string;
  maneuver: Maneuver;
  targetKmh: number;
  course?: LabCourse;
  tape?: Tape;
  assists: () => AssistTrace;
  onTick: (
    afterEntry: boolean,
    i: number,
    previous: TrialRow | undefined,
    elasticDeg: number,
  ) => void;
  stabilityPercent?: () => number;
  startIndex?: number;
  trackApproach?: boolean;
  entryLeadM?: number;
  recoveryM?: number;
  driver?: (
    i: number,
    ordinary: Input,
    snapshot: Readonly<VehicleSnapshot>,
    position: Readonly<TrackPosition>,
  ) => Input;
  maxManeuverTicks?: number;
  digital?: boolean;
  stabilityOff?: boolean;
}): Promise<Trial> {
  const course = args.course ?? makeCourse(),
    { track } = course;
  const start = args.startIndex ?? 5;
  const sim = await mountainSimulation(track, start, args.car, labSeed);
  sim.reset();
  const preset = structuredClone(sim.getPreset()),
    loc = new TrackPosition(track, start),
    v = sim.getSnapshot();
  const monitor = observeRig(sim, args.assists);
  const frames: Input[] = [],
    rows: TrialRow[] = [];
  let enter = -1,
    stop = 'time',
    previousYaw = 0;
  const target = args.targetKmh / 3.6;
  const elasticDeg = radToDeg(preset.tire.slipAnglePlateauStartRad / preset.tire.lateralStiffness);
  const maxManeuverTicks = args.maxManeuverTicks ?? 661;
  try {
    for (let t = 0; t < 3200 + Math.max(0, maxManeuverTicks - 661); t++) {
      loc.update(v.position);
      if (
        enter < 0 &&
        (args.tape ? t === args.tape.entryTick : loc.s >= course.entry - (args.entryLeadM ?? 7.5))
      ) {
        enter = t;
        if (Math.abs(v.speedKmh - args.targetKmh) > 1.7)
          throw Error('Missed actual target entry speed: ' + v.speedKmh);
      }
      const i = enter < 0 ? -1 : t - enter;
      args.onTick(i >= 0, i, rows.at(-1), elasticDeg);
      const phase =
        i < 0
          ? 'approach'
          : args.maneuver === 'grip'
            ? 'grip'
            : i < 22
              ? 'outside'
              : i < 50
                ? 'load'
                : i < 126
                  ? 'turn'
                  : i < 345
                    ? 'power'
                    : i < 390
                      ? 'counter'
                      : 'recovery';
      let input: Input;
      if (args.tape) {
        const next = args.tape.frames[t];
        if (!next) {
          stop = 'tape-end';
          break;
        }
        input = next;
      } else {
        // Development driver only: this generates/replays raw inputs, not
        // physics corrections or a route-aware in-game assist.
        const ordinary = (): Input => {
          const goal = targetPoint(course, loc.s + Math.max(5, v.speedMs * 0.46));
          const yaw = yawFromQuat(v.rotation);
          const desired = Math.atan2(v.position.x - goal.x, v.position.z - goal.z);
          const err = Math.atan2(Math.sin(desired - yaw), Math.cos(desired - yaw));
          const delta = target - v.speedMs;
          return [
            clamp(0.15 + 0.6 * delta, 0, 0.85),
            clamp(-0.3 * delta - 0.1, 0, 0.28),
            clamp(3.1 * err, -1, 1),
          ];
        };
        if (i < 0) {
          const delta = target - v.speedMs;
          input =
            t < 120
              ? [0, 0, 0]
              : [
                  clamp(0.14 + 0.58 * delta, 0, 0.95),
                  clamp(-delta * 0.3 - 0.1, 0, 0.2),
                  args.trackApproach ? ordinary()[2] : 0,
                ];
        } else if (args.driver) input = args.driver(i, ordinary(), v, loc);
        else if (args.maneuver === 'grip') input = ordinary();
        else input = manualManeuver(args.maneuver, i);
      }
      frames.push(input);
      const raw: RawInputFrame = makeInput(input[0], input[1], input[2], 0, !!args.digital);
      const stability = args.stabilityOff && i >= 0 ? 0 : (args.stabilityPercent?.() ?? 100);
      if (stability < 100) raw.assists = { response: 100, countersteer: 100, stability };
      const obs = monitor.step(raw);
      loc.update(v.position);
      const { brakes, ...rest } = obs;
      rows.push({
        tick: v.tick,
        phase,
        s: loc.s,
        lateral: loc.lateral,
        x: v.position.x,
        z: v.position.z,
        headingDeg: radToDeg(yawFromQuat(v.rotation)),
        speedKmh: v.speedKmh,
        forwardMs: v.forwardSpeedMs,
        lateralMs: v.lateralSpeedMs,
        betaDeg: v.slipAngleDeg,
        yawRadS: v.yawRateRadS,
        yawAcceleration: (v.yawRateRadS - previousYaw) / FIXED_DT,
        ground: v.groundedWheels,
        hits: v.totalCollisions,
        penalty: v.penalty ?? null,
        gear: v.gear,
        engineRpm: v.engineRpm,
        countersteerDeg: radToDeg(v.countersteerRad),
        tcs: v.tcsActive,
        abs: v.absActive,
        obs: rest,
        wheel: v.wheels.map((w, j) => ({
          surface: w.surface,
          steerDeg: radToDeg(w.steerAngleRad),
          alphaDeg: radToDeg(w.slipAngleRad),
          kappa: w.slipRatio,
          loadN: w.normalLoadN,
          fxN: w.longitudinalForceN,
          fyN: w.lateralForceN,
          use: w.gripUtilization,
          requestNm: w.driveTorqueNm ?? null,
          serviceN: brakes[j]?.serviceN ?? 0,
          handN: brakes[j]?.handN ?? 0,
          overrunN: brakes[j]?.overrunN ?? 0,
        })),
      });
      previousYaw = v.yawRateRadS;
      if (
        !Number.isFinite(v.speedMs + v.yawRateRadS + v.slipAngleDeg + v.position.x + v.position.z)
      ) {
        stop = 'nonfinite';
        break;
      }
      if (v.totalCollisions || v.penalty || v.uprightDot < 0.75) {
        stop = 'collision/penalty/tilt';
        break;
      }
      if (
        i >= 0 &&
        (v.groundedWheels < 4 ||
          v.wheels.some((w) => w.surface !== 'asphalt') ||
          Math.abs(loc.lateral) > loc.width)
      ) {
        stop = 'left-asphalt';
        break;
      }
      if (i >= 0 && loc.s >= course.exit + (args.recoveryM ?? 25)) {
        stop = 'exit';
        break;
      }
      if (i >= 0 && i >= maxManeuverTicks - 1) break;
    }
    if (enter < 0)
      throw Error(
        'Did not reach entry: ' +
          JSON.stringify({
            stop,
            tick: v.tick,
            s: loc.s,
            position: v.position,
            kmh: v.speedKmh,
            ground: v.groundedWheels,
            hits: v.totalCollisions,
            penalty: v.penalty,
            upright: v.uprightDot,
          }),
      );
    return {
      car: args.car,
      name: args.name,
      maneuver: args.maneuver,
      targetKmh: args.targetKmh,
      preset,
      seed: labSeed,
      dt: FIXED_DT,
      tape: { frames, entryTick: enter },
      stop,
      rows,
    };
  } finally {
    monitor.restore();
    sim.dispose();
  }
}
