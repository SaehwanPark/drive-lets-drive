// Development-only. Keep each 120 Hz sample, including unrounded tire
// forces, raw controls and both sides of the power and charge ledgers.
import type { HeadlessSimulation } from '../../../src/core/simulation';
import type { LapClock } from '../../../src/shared/circuit/timing';
import type { RawInputFrame } from '../../../src/shared/types';
import { SURFACES } from '../../../src/shared/surfaces';
import { computeEffectiveMu } from '../../../src/physics/tire-model';

export function instrumentHybrid(sim: HeadlessSimulation, clock: LapClock) {
  const v = sim.getSnapshot(),
    p = sim.getPreset(),
    rig = sim['rig'];
  const t = v.track!,
    h = t.hybrid!,
    a = t.sprint ?? t.split!,
    e = t.electric!;
  const initial = e.energyKWh,
    eta = p.drivetrain.drivetrainEfficiency;
  const frames: number[][] = [],
    motion: number[] = [];
  let columns: string[] = [],
    mechanical = 0,
    gear = v.gear;
  const dt = 1 / 120,
    hours = dt / 3600;
  const stats = {
    ticks: 0,
    ungrounded: 0,
    outsideAsphalt: 0,
    collisions: 0,
    faults: 0,
    shifts: 0,
    up: 0,
    down: 0,
    firstService: 0,
    firstPowerAfter: 0,
    regenTicks: 0,
    bothRegenTicks: 0,
    frictionOnlyTicks: 0,
    generatorTicks: 0,
    compressorTicks: 0,
    absTicks: 0,
    tcsTicks: 0,
    minAbsFactor: 1,
    minTcsFactor: 1,
    peakFrontKW: 0,
    peakCrankKW: 0,
    peakEngineKW: 0,
    peakShaftKW: 0,
    peakRegenKW: 0,
    peakExcessN: 0,
    peakBlendErrorN: 0,
    peakSplitErrorKW: 0,
    peakEnergyErrorKWh: 0,
    peakTorqueErrorNm: 0,
    serviceNs: 0,
    frictionNs: 0,
    regenNs: 0,
    serviceKWh: 0,
    frictionKWh: 0,
    regenKWh: 0,
    exhaustKWh: 0,
    compressorKWh: 0,
    frontKWh: 0,
    crankKWh: 0,
    engineKWh: 0,
    engineBrakeKWh: 0,
    wheelKWh: 0,
    frontSlipKWh: 0,
    rearSlipKWh: 0,
    rotorKWh: 0,
    inertiaKWh: 0,
    integrationKWh: 0,
    lockKWh: 0,
    rollingKWh: 0,
    handKWh: 0,
    rearServiceKWh: 0,
    zeroLoadTicks: 0,
    clutchLossKWh: 0,
    gearLossKWh: 0,
    minBatteryKWh: initial,
    maxBatteryKWh: initial,
  };
  function stamp() {
    return {
      tick: v.tick,
      index: clock.loc.index,
      s: clock.loc.s,
      offset: clock.loc.lateral,
      speed: v.speedKmh,
      gear: v.gear,
      rpm: v.engineRpm,
      steer: v.wheels[0].steerAngleRad,
      yaw: v.yawRateRadS,
      shaftKW: h.outputKW,
      engineKW: h.engineKW,
      frontKW: h.frontKW,
      crankKW: h.crankKW,
      clutch: a.clutch,
      axleFrontNm: t.axleFrontNm,
      axleRearNm: t.axleRearNm,
      serviceN: e.serviceN,
      regenKW: e.regenKW,
      frictionN: e.frictionN,
      energyKWh: e.energyKWh,
      wheels: v.groundedWheels,
      collisions: v.totalCollisions,
      fault: clock.fault,
      cleanFault: clock.clean?.fault,
    };
  }
  const events: Partial<
    Record<'firstBrake' | 'powerReturn' | 'peakSpeed' | 'peakSteer', ReturnType<typeof stamp>>
  > = {};
  const shifts: ReturnType<typeof stamp>[] = [];
  function tick(raw: Readonly<RawInputFrame>, addedKWh = 0) {
    const u = rig['scratchProcessedInput'],
      s = stats;
    const { position: x, rotation: q, linearVelocity: l, angularVelocity: r } = v;
    const body: Record<string, number> = {
      tick: v.tick,
      s: clock.loc.s,
      offset: clock.loc.lateral,
      index: clock.loc.index,
      x: x.x,
      y: x.y,
      z: x.z,
      qx: q.x,
      qy: q.y,
      qz: q.z,
      qw: q.w,
      vx: l.x,
      vy: l.y,
      vz: l.z,
      wx: r.x,
      wy: r.y,
      wz: r.z,
      speed: v.speedKmh,
      yaw: v.yawRateRadS,
      gear: v.gear,
      rpm: v.engineRpm,
      gas: raw.throttle,
      brake: raw.brake,
      steer: raw.steer,
      digital: +raw.isDigitalSteer,
      keyboard: raw.keyboardResponse ?? 100,
      pedal: u.throttle,
      service: u.brake,
      steerRad: u.steerAngleRad,
      counterRad: u.countersteerRad,
      abs: +v.absActive,
      tcs: +v.tcsActive,
      absFactor: rig['inputAssistState'].absFactor,
      tcsFactor: rig['drivetrainState'].tcsFactor,
      drs: e.opening,
      ventRad: h.ventRad,
      boost: t.boost,
      clutch: a.clutch,
      selectorSec: a.selectorSec,
      dragN: t.dragN,
      frontDownN: t.frontDownN,
      rearDownN: t.rearDownN,
      frontSlipKW: a.frontSlipKW,
      rearSlipKW: a.rearSlipKW,
      crankRpm: a.crankRpm,
      engineNm: a.engineNm,
      crankNm: a.crankNm,
      frontNm: t.axleFrontNm,
      rearNm: t.axleRearNm,
      engineKW: h.engineKW,
      crankKW: h.crankKW,
      frontKW: h.frontKW,
      outputKW: h.outputKW,
      gearLossKW: a.gearLossKW,
      clutchLossKW: a.clutchLossKW,
      wheelKW: a.wheelKW,
      serviceN: e.serviceN,
      engineBrakeKW: a.engineBrakeKW,
      grounded: v.groundedWheels,
      collisions: v.totalCollisions,
      fault: +!!(clock.fault || clock.clean?.fault),
    };
    if (t.sprint) {
      body.mguRpm = e.motorRpm;
      body.mguNm = t.sprint.mguTorqueNm;
      body.boostRequest = t.sprint.boostRequest;
      body.brakeYawRequestNm = t.sprint.brakeYawRequestNm;
      body.brakeYawNm = t.sprint.brakeYawNm;
    }
    const diff = rig['dynamics']?.sprint?.rear;
    if (diff) {
      body.carrierRadS = diff.carrier;
      body.lockNm = diff.transferNm;
      body.lockCapNm = diff.capacityNm;
      body.lockKW = diff.lockKW;
      body.inertiaKW = diff.inertiaKW;
      body.integrationKW = diff.integrationKW;
      body.rollingKW = diff.rollingKW;
      body.handKW = diff.handKW;
    }
    let service = 0,
      rearService = 0,
      recovery = 0,
      front = 0,
      rear = 0,
      frontSlip = 0,
      rearSlip = 0,
      braking = 0;
    // The stored yaw rate is projected on the post-step chassis up
    // axis. Project both signed tire moments on the same axis.
    const up = rig['scratchUp'],
      center = rig['scratchComWorld'];
    body.sideCorrection = rig['rollingCorrection'].side;
    body.yawCorrection = rig['rollingCorrection'].yaw;
    let jx = 0,
      jy = 0,
      jz = 0,
      lateralNm = 0,
      longitudinalNm = 0;
    for (const w of v.wheels) {
      const i = w.index,
        c = a.wheels[i]!,
        vLong = c.speedMs,
        key = ['fl', 'fr', 'rl', 'rr'][i]!;
      const peak =
        computeEffectiveMu(p.tire, SURFACES[w.surface].gripMultiplier, w.normalLoadN, i < 2) *
        w.normalLoadN;
      s.peakExcessN = Math.max(
        s.peakExcessN,
        Math.hypot(w.longitudinalForceN, w.lateralForceN) - peak,
      );
      body[key + 'V'] = vLong;
      body[key + 'Tread'] = c.treadMs;
      body[key + 'Slip'] = c.driveSlip;
      body[key + 'Peak'] = c.peakN;
      body[key + 'Limit'] = c.driveLimitN;
      body[key + 'Support'] = w.grounded ? rig['wheelFrames'][i].staticSuspN : 0;
      body[key + 'Length'] = w.suspensionLength;
      body[key + 'Compression'] = w.compression;
      body[key + 'Spring'] = rig['wheelSpringForces'][i]!;
      const radial = rig['radial'];
      if (radial) {
        body[key + 'Hit'] = +w.grounded;
        body[key + 'Travel'] = radial.travelM[i]!;
        body[key + 'Stroke'] = radial.strokeM[i]!;
      }
      body[key + 'Load'] = w.normalLoadN;
      body[key + 'Grip'] = c.gripN;
      body[key + 'Nm'] = w.driveTorqueNm!;
      body[key + 'Drive'] = c.driveN;
      const frame = rig['wheelFrames'][i];
      body[key + 'Vlat'] = w.grounded ? frame.vLat : 0;
      body[key + 'Angle'] = w.slipAngleRad;
      body[key + 'Demand'] = w.grounded ? frame.demandAngleRad : 0;
      body[key + 'Response'] = w.grounded
        ? rig['hybridLateral']!.row(i, rig['wheelGrounded'], rig['wheelFrames'])
        : 0;
      if (w.grounded) {
        const point = rig['wheelContactPos'][i],
          x = point.x - center.x,
          z = point.z - center.z;
        const arm = (d: typeof up) =>
          (0.04 * d.z - z * d.y) * up.x +
          (z * d.x - x * d.z) * up.y +
          (x * d.y - 0.04 * d.x) * up.z;
        lateralNm += w.lateralForceN * arm(frame.right);
        longitudinalNm += w.longitudinalForceN * arm(frame.forward);
        jx += w.lateralForceN * frame.right.x * dt;
        jy += w.lateralForceN * frame.right.y * dt;
        jz += w.lateralForceN * frame.right.z * dt;
      }
      if (diff && i >= 2) {
        const wheel = i === 2 ? diff.left : diff.right;
        body[key + 'Omega'] = w.angularVelocity;
        body[key + 'Prev'] = wheel.previous;
        body[key + 'Cap'] = wheel.limitN;
        body[key + 'RawLat'] = wheel.lateralN;
        body[key + 'Rolling'] = wheel.rollingN;
        body[key + 'Hand'] = wheel.handN;
        body[key + 'ResistNm'] = wheel.resistanceNm;
      }
      if (t.sprint) {
        const bias = i < 2 ? p.frontBrakeBias : 1 - p.frontBrakeBias;
        const base = u.brake * p.brakeForceMaxN * bias * 0.5;
        body[key + 'BrakeTarget'] = rig['dynamics']!.sprint!.serviceDemand(i, base);
      }
      body[key + 'Service'] = c.serviceN;
      body[key + 'Drag'] = c.engineBrakeN;
      body[key + 'Fx'] = w.longitudinalForceN;
      body[key + 'Fy'] = w.lateralForceN;
      body[key + 'Steer'] = w.steerAngleRad;
      const kw = Math.max(0, c.driveN * vLong) / 1000;
      const lost = Math.max(0, c.driveN * (c.treadMs - vLong)) / 1000;
      if (i < 2) {
        front += kw;
        frontSlip += lost;
      } else if (diff) {
        // Signed tire work on the chassis includes braking and spin-down.
        rear += (w.longitudinalForceN * vLong) / 1000;
        rearSlip += (w.longitudinalForceN * (c.treadMs - vLong)) / 1000;
        rearService += (Math.abs(c.treadMs) * c.serviceN) / 1000;
      } else {
        rear += kw;
        rearSlip += lost;
      }
      const brakeSpeed = Math.abs(diff && i >= 2 ? c.treadMs : vLong);
      service += (brakeSpeed * c.serviceN) / 1000;
      recovery += (Math.abs(vLong) * c.regenN) / 1000;
      braking += (brakeSpeed * c.engineBrakeN) / 1000;
    }
    Object.assign(body, { jx, jy, jz, lateralNm, longitudinalNm });
    const energy = {
      ...(t.sprint ? { regenTorqueNm: t.sprint.regenTorqueNm } : {}),
      packKWh: e.energyKWh,
      auxKW: h.compressorKW,
      exhaustKW: h.generatorKW,
      motorKW: e.motorKW,
      regenKW: e.regenKW,
      frictionKW: a.frictionKW,
      flRegen: a.wheels[0]!.regenN,
      frRegen: a.wheels[1]!.regenN,
      frictionN: e.frictionN,
      regenN: e.regenN,
      deliveredKWh: e.deliveredKWh,
      recoveredKWh: e.recoveredKWh,
      lossKWh: e.lossesKWh,
      addedKWh,
    };
    if (!frames.length) {
      mechanical = Object.keys(body).length;
      columns = [...Object.keys(body), ...Object.keys(energy)];
    }
    const values = Object.values(body);
    motion.push(...values);
    frames.push([...values, ...Object.values(energy)]);

    s.ticks++;
    s.ungrounded += +(v.groundedWheels < 4);
    s.zeroLoadTicks += +v.wheels.some((w) => w.normalLoadN <= 0);
    s.outsideAsphalt += +v.wheels.some((w) => w.surface !== 'asphalt');
    s.collisions = v.totalCollisions;
    s.faults += +!!(clock.fault || clock.clean?.fault);
    if (gear !== v.gear) {
      shifts.push(stamp());
      s.shifts++;
      if (v.gear > gear) s.up++;
      else s.down++;
      gear = v.gear;
    }
    s.absTicks += +v.absActive;
    s.tcsTicks += +v.tcsActive;
    s.minAbsFactor = Math.min(s.minAbsFactor, rig['inputAssistState'].absFactor);
    s.minTcsFactor = Math.min(s.minTcsFactor, rig['drivetrainState'].tcsFactor);
    s.regenTicks += +(e.regenKW > 0);
    s.bothRegenTicks += +(energy.flRegen > 0 && energy.frRegen > 0);
    s.frictionOnlyTicks += +(e.serviceN > 0 && e.regenN === 0);
    s.generatorTicks += +(h.generatorKW > 0);
    s.compressorTicks += +(h.compressorKW > 0);
    s.serviceNs += e.serviceN * dt;
    s.regenNs += e.regenN * dt;
    s.frictionNs += e.frictionN * dt;
    s.serviceKWh += service * hours;
    s.frictionKWh += a.frictionKW * hours;
    s.regenKWh += recovery * hours;
    s.exhaustKWh += h.generatorKW * hours;
    s.compressorKWh += h.compressorKW * hours;
    s.crankKWh += h.crankKW * hours;
    s.engineKWh += h.engineKW * hours;
    s.frontKWh += ((front + frontSlip) / eta) * hours;
    s.frontSlipKWh += frontSlip * hours;
    s.rearSlipKWh += rearSlip * hours;
    const rotorKW = diff
      ? diff.inertiaKW +
        diff.integrationKW +
        diff.lockKW +
        diff.rollingKW +
        diff.handKW +
        rearService +
        braking
      : 0;
    if (diff) {
      s.rotorKWh += rotorKW * hours;
      s.inertiaKWh += diff.inertiaKW * hours;
      s.integrationKWh += diff.integrationKW * hours;
      s.lockKWh += diff.lockKW * hours;
      s.rollingKWh += diff.rollingKW * hours;
      s.handKWh += diff.handKW * hours;
      s.rearServiceKWh += rearService * hours;
    }
    s.wheelKWh += (front + rear) * hours;
    s.gearLossKWh += a.gearLossKW * hours;
    s.clutchLossKWh += a.clutchLossKW * hours;
    s.engineBrakeKWh += braking * hours;
    s.minBatteryKWh = Math.min(s.minBatteryKWh, e.energyKWh);
    s.maxBatteryKWh = Math.max(s.maxBatteryKWh, e.energyKWh);
    s.peakShaftKW = Math.max(s.peakShaftKW, h.outputKW);
    s.peakEngineKW = Math.max(s.peakEngineKW, h.engineKW);
    s.peakCrankKW = Math.max(s.peakCrankKW, h.crankKW);
    s.peakFrontKW = Math.max(s.peakFrontKW, h.frontKW);
    s.peakRegenKW = Math.max(s.peakRegenKW, e.regenKW);
    const ratio = p.drivetrain.gearRatios[v.gear - 1]! * p.drivetrain.finalDriveRatio;
    s.peakTorqueErrorNm = Math.max(
      s.peakTorqueErrorNm,
      Math.abs(t.axleFrontNm - v.wheels[0].driveTorqueNm! - v.wheels[1].driveTorqueNm!),
      Math.abs(t.axleRearNm - v.wheels[2].driveTorqueNm! - v.wheels[3].driveTorqueNm!),
      Math.abs(t.axleRearNm - (a.crankNm + a.engineNm) * ratio * eta),
    );
    s.peakBlendErrorN = Math.max(s.peakBlendErrorN, Math.abs(e.serviceN - e.frictionN - e.regenN));
    s.peakSplitErrorKW = Math.max(
      s.peakSplitErrorKW,
      Math.abs(frontSlip - a.frontSlipKW),
      Math.abs(rearSlip - a.rearSlipKW),
      Math.abs((front + frontSlip) / eta - h.frontKW),
      diff
        ? Math.abs(rear + rearSlip + rotorKW - (diff.torqueNm * diff.carrier) / 1000)
        : Math.abs((rear + rearSlip) / eta + a.clutchLossKW - h.engineKW - h.crankKW),
      Math.abs(
        h.outputKW - front - rear - frontSlip - rearSlip - a.gearLossKW - a.clutchLossKW - rotorKW,
      ),
      Math.abs(e.motorKW - h.frontKW - h.crankKW - h.compressorKW),
      Math.abs(recovery - e.regenKW),
      Math.abs(service - recovery - a.frictionKW),
      Math.abs(braking - a.engineBrakeKW),
    );
    const pack = initial + addedKWh - e.energyKWh;
    s.peakEnergyErrorKWh = Math.max(
      s.peakEnergyErrorKWh,
      Math.abs(
        pack +
          s.engineKWh +
          s.regenKWh +
          s.exhaustKWh -
          s.wheelKWh -
          s.compressorKWh -
          s.frontSlipKWh -
          s.rearSlipKWh -
          s.rotorKWh -
          s.clutchLossKWh -
          s.gearLossKWh -
          e.lossesKWh,
      ),
      Math.abs(s.regenKWh + s.exhaustKWh - e.recoveredKWh),
      Math.abs(s.frontKWh + s.crankKWh + s.compressorKWh - e.deliveredKWh),
      Math.abs(s.serviceKWh - s.frictionKWh - s.regenKWh),
    );
    if (e.serviceN > 0 && !s.firstService) {
      s.firstService = v.tick;
      events.firstBrake = stamp();
    }
    if (s.firstService && !s.firstPowerAfter && h.outputKW > 0) {
      s.firstPowerAfter = v.tick;
      events.powerReturn = stamp();
    }
    if (!events.peakSpeed || v.speedKmh > events.peakSpeed.speed) events.peakSpeed = stamp();
    if (
      s.firstService &&
      (!events.peakSteer || Math.abs(v.wheels[0].steerAngleRad) > Math.abs(events.peakSteer.steer))
    )
      events.peakSteer = stamp();
    return clock.loc.s >= 20645 || !!clock.fault || !!clock.clean?.fault;
  }
  return {
    stamp,
    tick,
    result: () => ({
      initial,
      stats,
      events: { ...events, end: stamp() },
      shifts,
      columns,
      mechanical,
      frames,
      motion,
    }),
  };
}
