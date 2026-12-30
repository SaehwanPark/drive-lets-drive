// Served by the local runner only. Observe the pre-existing game loop after
// run.tick. Supply a standard pad to InputAdapter, never a frame to sim.step.
import type { SessionHooks } from '../../../src/center-session';
import type { mountainRun } from '../../../src/mountain-run';
import type { RawInputFrame } from '../../../src/shared/types';
import type { DriverSettings } from '../../../src/shared/driver-settings';
import type { MountainSetup } from '../../../src/shared/mountain';
import { carId } from '../../../src/shared/fleet';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import { computeEffectiveMu } from '../../../src/physics/tire-model';
import { SURFACES } from '../../../src/shared/surfaces';
import { drivers, line } from './line';

const hairpin = [
  1889, 1895, 1904, 1921, 1935, 1949, 1954, 1957, 1959, 1960, 1962, 1963, 1965, 1969, 1973, 1976,
  1979, 1982, 1985, 1987, 1990, 1992, 1995, 2000, 2015, 2035, 2050, 2060, 2069,
];
type Run = Awaited<ReturnType<typeof mountainRun>>;
function attach(
  run: Run,
  sim: SessionHooks['sim'],
  renderer: SessionHooks['renderer'],
  settings: DriverSettings,
  setup: MountainSetup,
) {
  const id = setup.car === 'rr_targa' ? setup.car : drivers.find((x) => x === setup.car),
    track = run.clock.track;
  const spec = sim.getPreset(),
    v = sim.getSnapshot();
  if (
    !id ||
    carId(spec) !== id ||
    setup.drill ||
    setup.uphill ||
    run.trip ||
    run.start !== 10 ||
    track.id !== 'haruna'
  )
    throw Error('Expected the actual stock downhill start');
  const short = id === 'rr_targa';
  const stations = short ? Array.from({ length: 101 }, (_, i) => 440 + i) : hairpin;
  // The short route ends before the custom hairpin waypoints. The common
  // approach driver uses the actual installed Targa and its own guide.
  const pilot = line(track, short ? 'rr_classic' : id, spec);
  const pad = {
    connected: true,
    index: 0,
    mapping: 'standard',
    id: 'Local analog test pad',
    axes: [0, 0, 0, 0],
    buttons: Array.from({ length: 17 }, () => ({ value: 0, pressed: false, touched: false })),
  };
  const inputs: number[] = [];
  const windowStats = {
    lightTicks: 0,
    absTicks: 0,
    tcsTicks: 0,
    maxOffset: 0,
    peakSlipDeg: 0,
    ticks: 0,
    yawReversals: 0,
    minAbsFactor: 1,
    minTcsFactor: 1,
    maxExcessN: 0,
    nonAsphaltTicks: 0,
    frontDriveTicks: 0,
    vectorTicks: 0,
    exitEngagements: 0,
  };
  let driving = false,
    done = false,
    idx = 0,
    gear = 0,
    turn = 0,
    lastTick = -1;
  let lastInput: Readonly<RawInputFrame> | undefined;
  function stamp() {
    const { index, s, lateral } = run.clock.loc;
    return {
      tick: v.tick,
      index,
      s,
      offset: lateral,
      speed: v.speedKmh,
      gear: v.gear,
      rpm: v.engineRpm,
      raw: lastInput ? [lastInput.throttle, lastInput.steer, lastInput.brake] : [],
      actualSteer: v.wheels[0].steerAngleRad,
      yaw: v.yawRateRadS,
      frontShare: v.frontTorqueShare,
      rearDeltaNm: v.wheels[3].driveTorqueNm! - v.wheels[2].driveTorqueNm!,
      wheels: v.groundedWheels,
      collisions: v.totalCollisions,
      fault: run.clock.fault,
      cleanFault: run.clock.clean?.fault,
    };
  }
  function sample(reason: string) {
    const rig = sim['rig'],
      coast = rig['scratchDriveOut'];
    return {
      ...stamp(),
      reason,
      pedals: [v.engineLoad, rig['scratchProcessedInput'].brake, v.tractionThrottle],
      coast: [coast.engineBrakeFrontExtraN ?? 0, coast.engineBrakeRearExtraN],
      assists: [
        rig['inputAssistState'].absFactor,
        rig['drivetrainState'].tcsFactor,
        v.countersteerRad,
      ],
      g: [v.weightTransfer.longG, v.weightTransfer.latG],
      slip: v.slipAngleDeg,
      surface: v.wheels.map((w) => w.surface),
      flags: [v.absActive, v.tcsActive],
      contact: v.wheels.map((w) => [
        w.normalLoadN,
        w.driveTorqueNm,
        w.longitudinalForceN,
        w.lateralForceN,
        w.slipRatio,
        w.slipAngleRad,
        w.gripUtilization,
      ]),
    };
  }
  const rows: ReturnType<typeof sample>[] = [];
  const events: ReturnType<typeof stamp>[] = [];
  const exit: Partial<
    Record<'lock' | 'help' | 'peak' | 'return' | 'vector' | 'drive', ReturnType<typeof sample>>
  > = {};
  const padState = () => {
    if (driving && lastTick !== v.tick) {
      lastTick = v.tick;
      const cmd = pilot({ spec, loc: run.clock.loc, state: v });
      pad.axes[0] =
        cmd.steer === 0 ? 0 : -Math.sign(cmd.steer) * (0.12 + 0.88 * Math.abs(cmd.steer));
      pad.buttons[7]!.value = cmd.throttle;
      pad.buttons[6]!.value = cmd.brake;
    }
    return [pad];
  };
  Object.defineProperty(navigator, 'getGamepads', { configurable: true, value: padState });
  let coupled = false,
    phase = '',
    prevGear = 0;
  function sampleTick(raw: Readonly<RawInputFrame>) {
    if (!driving || done) return;
    const loc = run.clock.loc;
    lastInput = raw;
    inputs.push(
      raw.throttle,
      raw.steer,
      raw.brake,
      raw.handbrake,
      raw.gearShiftRequest,
      +raw.isDigitalSteer,
    );
    if (loc.index < stations[0]!) return;
    windowStats.ticks++;
    windowStats.lightTicks += +(v.groundedWheels < 4);
    windowStats.absTicks += +v.absActive;
    windowStats.tcsTicks += +v.tcsActive;
    const rig = sim['rig'];
    windowStats.minAbsFactor = Math.min(
      windowStats.minAbsFactor,
      rig['inputAssistState'].absFactor,
    );
    windowStats.minTcsFactor = Math.min(windowStats.minTcsFactor, rig['drivetrainState'].tcsFactor);
    windowStats.frontDriveTicks += +(v.wheels[0].driveTorqueNm! > 0);
    windowStats.nonAsphaltTicks += +v.wheels.some((w) => w.grounded && w.surface !== 'asphalt');
    const delta = Math.abs(v.wheels[3].driveTorqueNm! - v.wheels[2].driveTorqueNm!);
    windowStats.vectorTicks += +(delta > 1e-6);
    for (const w of v.wheels) {
      const fz = w.normalLoadN;
      const peak =
        computeEffectiveMu(spec.tire, SURFACES[w.surface].gripMultiplier, fz, w.index < 2) * fz;
      windowStats.maxExcessN = Math.max(
        windowStats.maxExcessN,
        Math.hypot(w.longitudinalForceN, w.lateralForceN) - peak,
      );
    }
    if (
      loc.index >= 1970 &&
      loc.index < 1986 &&
      v.wheels[0].steerAngleRad > (exit.lock?.actualSteer ?? 0)
    )
      exit.lock = sample('largest left steer');
    if (loc.index >= 1979 && loc.index <= 2015) {
      if (
        id === 'rr_classic' &&
        !exit.drive &&
        v.wheels[2].longitudinalForceN + v.wheels[3].longitudinalForceN > 0
      )
        exit.drive = sample('first net rear thrust from 1979');
      if (delta > Math.abs(exit.vector?.rearDeltaNm ?? 0) + 1e-6)
        exit.vector = sample('largest rear request difference');
      if (spec.drivetrain.activeCenter) {
        if (v.frontTorqueShare && !coupled) windowStats.exitEngagements++;
        coupled = !!v.frontTorqueShare;
        if (v.wheels[0].driveTorqueNm! > 0) {
          exit.help ??= sample('first positive front request');
          if (v.frontTorqueShare! > (exit.peak?.frontShare ?? 0)) {
            exit.peak = sample('largest powered front share');
            delete exit.return;
          }
        }
        if (exit.peak && !coupled) exit.return ??= sample('back to rear after peak');
      }
    }
    windowStats.maxOffset = Math.max(windowStats.maxOffset, Math.abs(loc.lateral));
    windowStats.peakSlipDeg = Math.max(windowStats.peakSlipDeg, Math.abs(v.slipAngleDeg));
    if (Math.abs(v.yawRateRadS) > 0.1 && Math.sign(v.yawRateRadS) !== turn) {
      if (turn) windowStats.yawReversals++;
      turn = Math.sign(v.yawRateRadS);
    }
    if (loc.index >= stations[idx]!) {
      rows.push(sample('point ' + stations[idx++]!));
    } else if (gear && v.gear !== gear) rows.push(sample('shift'));
    gear = v.gear;
    if (short || (loc.index >= 1952 && loc.index <= 2002)) {
      const now = raw.brake > 0.02 ? 'brake' : raw.throttle > 0.02 ? 'gas' : 'coast';
      if (phase !== now || prevGear !== v.gear) events.push(stamp());
      phase = now;
      prevGear = v.gear;
    }
    done = idx === stations.length;
  }
  function info() {
    const canvas = renderer.getDomElement();
    return {
      id,
      revision: recordRevision(setup.car),
      track: track.id,
      version: track.version,
      direction: track.direction,
      start: run.start,
      time: setup.time,
      mode: sim.getDrivingMode(),
      assists: settings.assists,
      graphics: settings.graphics,
      muted: settings.muted,
      backend: renderer['renderer'].backendName,
      viewport: [innerWidth, innerHeight, devicePixelRatio],
      canvas: [canvas.width, canvas.height],
      guide: !!renderer.guide,
      view: renderer.view.mode,
      model: renderer['built'].vehicle.bodyTiltGroup.children.length,
      ...stamp(),
    };
  }
  return {
    sampleTick,
    info,
    start() {
      driving = true;
    },
    stamp,
    finished() {
      return done;
    },
    result() {
      return { inputs, rows, events, windowStats, exit };
    },
  };
}

declare global {
  interface Window {
    trial79: ReturnType<typeof attach>;
  }
}
export function observe(...args: Parameters<typeof attach>) {
  window.trial79 = attach(...args);
  return window.trial79.sampleTick;
}
