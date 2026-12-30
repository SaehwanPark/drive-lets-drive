import type { HeadlessSimulation } from '../../../src/core/simulation';
import type { LapClock } from '../../../src/shared/circuit/timing';
import type { AxleMotorTelemetry, RawInputFrame } from '../../../src/shared/types';
import { computeEffectiveMu } from '../../../src/physics/tire-model';
import { SURFACES } from '../../../src/shared/surfaces';

// Local observation only. P4 has no per-machine telemetry.
export const stations = [
  20250, 20300, 20360, 20410, 20455, 20465, 20478, 20500, 20530, 20560, 20580, 20590, 20600, 20610,
  20616, 20622, 20628, 20634, 20640, 20645,
];
function motor(a: Readonly<AxleMotorTelemetry>) {
  const {
    speedMs,
    rpm,
    limitNm,
    availableNm,
    driveN,
    wheelKW,
    serviceN,
    serviceKW,
    regenN,
    regenKW,
  } = a;
  return {
    speedMs,
    rpm,
    limitNm,
    availableNm,
    driveN,
    wheelKW,
    serviceN,
    serviceKW,
    regenN,
    regenKW,
  };
}

export function instrument(sim: HeadlessSimulation, clock: LapClock) {
  const v = sim.getSnapshot(),
    preset = sim.getPreset(),
    rig = sim['rig'];
  const initial = v.track!.electric!.energyKWh;
  let index = 0;
  const motion: number[] = [];
  const stats = {
    ticks: 0,
    ungrounded: 0,
    outsideAsphalt: 0,
    collisions: 0,
    faults: 0,
    shifts: 0,
    firstService: 0,
    firstPowerAfter: 0,
    driveTicks: 0,
    regenTicks: 0,
    bothRegenTicks: 0,
    frictionOnlyTicks: 0,
    absTicks: 0,
    tcsTicks: 0,
    minAbsFactor: 1,
    minTcsFactor: 1,
    drsTicks: 0,
    peakShaftKW: 0,
    peakRegenKW: 0,
    peakFrontKW: 0,
    peakRearKW: 0,
    peakRegenFrontKW: 0,
    peakRegenRearKW: 0,
    peakSpeedKmh: 0,
    peakExcessN: 0,
    peakBlendErrorN: 0,
    peakSplitErrorKW: 0,
    peakEnergyErrorKWh: 0,
    serviceNs: 0,
    regenNs: 0,
    frictionNs: 0,
    serviceKWh: 0,
    frontWheelKWh: 0,
    rearWheelKWh: 0,
    frontRegenKWh: 0,
    rearRegenKWh: 0,
    maxSteerRad: 0,
    peakYawRadS: 0,
    maxOffsetM: 0,
    minBatteryKWh: initial,
    maxBatteryKWh: initial,
  };
  function stamp() {
    const { index, s, lateral } = clock.loc;
    const track = v.track!,
      e = track.electric!;
    return {
      tick: v.tick,
      index,
      s,
      offset: lateral,
      speed: v.speedKmh,
      gear: v.gear,
      rpm: v.engineRpm,
      steer: v.wheels[0].steerAngleRad,
      yaw: v.yawRateRadS,
      shaftKW: e.motorKW,
      regenKW: e.regenKW,
      serviceN: e.serviceN,
      frictionN: e.frictionN,
      energyKWh: e.energyKWh,
      wheels: v.groundedWheels,
      collisions: v.totalCollisions,
      fault: clock.fault,
      cleanFault: clock.clean?.fault,
    };
  }
  function sample(raw: Readonly<RawInputFrame>) {
    const t = v.track!,
      e = t.electric!,
      m = t.motors,
      u = rig['scratchProcessedInput'];
    return {
      ...stamp(),
      raw: [
        raw.throttle,
        raw.brake,
        raw.steer,
        raw.handbrake,
        raw.gearShiftRequest,
        +raw.isDigitalSteer,
      ],
      processed: [u.throttle, u.brake, u.steerAngleRad, u.countersteerRad],
      absMask: t.absMask,
      factors: [rig['inputAssistState'].absFactor, rig['drivetrainState'].tcsFactor],
      g: [v.weightTransfer.longG, v.weightTransfer.latG],
      bodySlipDeg: v.slipAngleDeg,
      axleNm: [t.axleFrontNm, t.axleRearNm],
      drs: e.opening,
      aeroN: [t.dragN, t.frontDownN, t.rearDownN],
      regenN: e.regenN,
      shaftKWh: e.deliveredKWh,
      recoveredKWh: e.recoveredKWh,
      conversionLossKWh: e.lossesKWh,
      ...(m && {
        requestedNm: m.requestedNm,
        front: motor(m.front),
        rear: motor(m.rear),
        wheelKWh: m.wheelKWh,
        gearLossKWh: m.gearLossKWh,
        frictionKWh: m.frictionKWh,
      }),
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
  const events: Partial<
    Record<
      'firstBrake' | 'peakRegen' | 'powerReturn' | 'peakSteer' | 'peakSpeed' | 'end',
      ReturnType<typeof sample>
    >
  > = {};
  let last: Readonly<RawInputFrame>;
  function tick(raw: Readonly<RawInputFrame>, adjustmentKWh = 0) {
    last = raw;
    const t = v.track!,
      e = t.electric!,
      m = t.motors;
    const a = stats,
      dt = 1 / 120,
      hours = dt / 3600;
    const { position: p, rotation: q, linearVelocity: l, angularVelocity: w } = v;
    motion.push(
      v.tick,
      p.x,
      p.y,
      p.z,
      q.x,
      q.y,
      q.z,
      q.w,
      l.x,
      l.y,
      l.z,
      w.x,
      w.y,
      w.z,
      t.axleFrontNm,
      t.axleRearNm,
      v.gear,
      v.steeringAngleRad,
      e.serviceN,
    );
    for (const wheel of v.wheels) {
      const fz = wheel.normalLoadN,
        fx = wheel.longitudinalForceN,
        fy = wheel.lateralForceN;
      motion.push(fz, fx, fy, wheel.steerAngleRad, wheel.driveTorqueNm!);
      const peak =
        computeEffectiveMu(
          preset.tire,
          SURFACES[wheel.surface].gripMultiplier,
          fz,
          wheel.index < 2,
        ) * fz;
      a.peakExcessN = Math.max(a.peakExcessN, Math.hypot(fx, fy) - peak);
    }
    a.ticks++;
    a.ungrounded += +(v.groundedWheels < 4);
    a.outsideAsphalt += +v.wheels.some((w) => w.surface !== 'asphalt');
    a.collisions = v.totalCollisions;
    a.faults += +!!(clock.fault || clock.clean?.fault);
    a.shifts += +(v.gear !== 1);
    a.absTicks += +v.absActive;
    a.tcsTicks += +v.tcsActive;
    a.minAbsFactor = Math.min(a.minAbsFactor, rig['inputAssistState'].absFactor);
    a.minTcsFactor = Math.min(a.minTcsFactor, rig['drivetrainState'].tcsFactor);
    a.drsTicks += +(e.opening > 0);
    a.driveTicks += +(e.motorKW > 0);
    a.regenTicks += +(e.regenKW > 0);
    a.frictionOnlyTicks += +(e.serviceN > 0 && e.regenN === 0);
    a.peakShaftKW = Math.max(a.peakShaftKW, e.motorKW);
    a.maxOffsetM = Math.max(a.maxOffsetM, Math.abs(clock.loc.lateral));
    a.peakYawRadS = Math.max(a.peakYawRadS, Math.abs(v.yawRateRadS));
    a.minBatteryKWh = Math.min(a.minBatteryKWh, e.energyKWh);
    a.maxBatteryKWh = Math.max(a.maxBatteryKWh, e.energyKWh);
    a.peakBlendErrorN = Math.max(a.peakBlendErrorN, Math.abs(e.serviceN - e.regenN - e.frictionN));
    a.serviceNs += e.serviceN * dt;
    a.regenNs += e.regenN * dt;
    a.frictionNs += e.frictionN * dt;
    if (m) {
      const f = m.front,
        r = m.rear,
        eff = preset.drivetrain.drivetrainEfficiency;
      a.frontWheelKWh += f.wheelKW * hours;
      a.rearWheelKWh += r.wheelKW * hours;
      a.frontRegenKWh += f.regenKW * hours;
      a.rearRegenKWh += r.regenKW * hours;
      a.serviceKWh += (f.serviceKW + r.serviceKW) * hours;
      a.bothRegenTicks += +(f.regenN > 0 && r.regenN > 0);
      a.peakFrontKW = Math.max(a.peakFrontKW, f.wheelKW / eff);
      a.peakRearKW = Math.max(a.peakRearKW, r.wheelKW / eff);
      a.peakRegenFrontKW = Math.max(a.peakRegenFrontKW, f.regenKW);
      a.peakRegenRearKW = Math.max(a.peakRegenRearKW, r.regenKW);
      a.peakSplitErrorKW = Math.max(
        a.peakSplitErrorKW,
        Math.abs(e.regenKW - f.regenKW - r.regenKW),
        Math.abs(e.motorKW - (f.wheelKW + r.wheelKW) / eff),
      );
    }
    const spent = m ? a.frontWheelKWh + a.rearWheelKWh + m.gearLossKWh : e.deliveredKWh;
    a.peakEnergyErrorKWh = Math.max(
      a.peakEnergyErrorKWh,
      Math.abs(initial + adjustmentKWh - e.energyKWh - spent - e.lossesKWh + e.recoveredKWh),
    );
    if (e.serviceN > 0 && !a.firstService) {
      a.firstService = v.tick;
      events.firstBrake = sample(raw);
    }
    if (a.firstService && !a.firstPowerAfter && e.motorKW > 0) {
      a.firstPowerAfter = v.tick;
      events.powerReturn = sample(raw);
    }
    if (e.regenKW > a.peakRegenKW) {
      a.peakRegenKW = e.regenKW;
      events.peakRegen = sample(raw);
    }
    if (Math.abs(v.wheels[0].steerAngleRad) > a.maxSteerRad) {
      a.maxSteerRad = Math.abs(v.wheels[0].steerAngleRad);
      events.peakSteer = sample(raw);
    }
    if (v.speedKmh > a.peakSpeedKmh) {
      a.peakSpeedKmh = v.speedKmh;
      events.peakSpeed = sample(raw);
    }
    if (index < stations.length && clock.loc.s >= stations[index]!) {
      index++;
      rows.push(sample(raw));
    }
    return index === stations.length;
  }
  return {
    stamp,
    tick,
    result: () => ({ initial, stats, rows, events: { ...events, end: sample(last) }, motion }),
  };
}
