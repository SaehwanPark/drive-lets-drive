// Lab observation only. Use a fresh simulation at the intended cell to avoid
// the one-tick terrain transition from a remote starting point.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import type { mountainSimulation } from '../../../src/mountain-simulation';
import { computeEffectiveMu } from '../../../src/physics/tire-model';
import {
  evaluateTorqueCurve,
  gearRatioFor,
  overrunTorqueNm,
} from '../../../src/physics/drivetrain';
import { SURFACES } from '../../../src/shared/surfaces';
import { TrackPosition, type Track } from '../../../src/shared/circuit/track';
import { STOCK_ASSISTS } from '../../../src/shared/driver-settings';
import { makeInput } from '../../headless/scenarios';
import type { Pedals } from '../frozen';
import type { Awd } from '../phase79c/line';
import { sample } from '../phase79c/measure';

export const digest = (value: unknown) =>
  createHash('sha256').update(JSON.stringify(value)).digest('hex');
export async function stage(
  create: typeof mountainSimulation,
  id: Awd | 'ae86' | 'nsx' | 'rr_classic',
  track: Track,
  start: number,
) {
  const sim = await create(track, start, id, 731);
  const v = sim.getSnapshot(),
    p = sim.getPreset(),
    rig = sim['rig'];
  const field = sim.createCircuitField([{ preset: p, mode: 'Sport' }]);
  field.stage(0, start, 0, start === 110 ? 34 / 3.6 : start === 350 ? 12 : 11);
  const stagedRpm = v.engineRpm;
  assert.equal(v.gear, 1);
  rig['drivetrainState'].engineRpm = 4000;
  Object.assign(v, { engineRpm: 4000 });
  const pose = digest([
    v.position.x,
    v.position.z,
    v.rotation,
    v.linearVelocity,
    v.angularVelocity,
    v.gear,
    v.engineRpm,
    v.steeringAngleRad,
  ]);
  const initial = { start, pose, y: v.position.y, stagedRpm };
  const loc = new TrackPosition(track, start);
  loc.update(v.position);
  const cmd = makeInput(0, 0, 0, 0, false);
  cmd.assists = STOCK_ASSISTS;
  const body = rig['chassisBody'],
    apply = body.applyImpulseAtPoint,
    yaw = rig['applyYawImpulse'];
  let contact = 0,
    direct = 0;
  body.applyImpulseAtPoint = function (j, pos, awake) {
    if (pos === rig['scratchVecA']) {
      const c = rig['scratchComWorld'];
      contact += 120 * ((pos.z - c.z) * j.x - (pos.x - c.x) * j.z);
    }
    return apply.call(this, j, pos, awake);
  };
  rig['applyYawImpulse'] = function (j: number) {
    direct += 120 * j * rig['scratchUp'].y;
    yaw.call(rig, j);
  };
  const stats = {
    ticks: 0,
    light: 0,
    abs: 0,
    tcs: 0,
    minAbs: 1,
    minTcs: 1,
    distance: 0,
    maxOffset: 0,
    maxSlip: 0,
    maxDeltaNm: 0,
    peakFront: 0,
    excessN: 0,
    residualNm: 0,
    edge: null as number | null,
    collisions: 0,
    penalty: false,
  };
  const drive = rig['drivetrainState'],
    d = p.drivetrain;
  const history = createHash('sha256'),
    inputs = createHash('sha256');
  function boundary() {
    return {
      history: history.copy().digest('hex'),
      state: digest([
        v,
        drive,
        rig['inputAssistState'],
        rig['weightState'],
        rig['wheelDriveLoads'],
        rig['wheelSlipRatios'],
        rig['avgDrivenSlipRatio'],
        rig['maxLockSlipRatio'],
        rig['circuitGrip'],
      ]),
    };
  }
  function step(raw: Pedals, shift: 0 | 1 = 0, assists = STOCK_ASSISTS) {
    cmd.assists = assists;
    [cmd.throttle, cmd.steer, cmd.brake] = raw;
    cmd.gearShiftRequest = shift;
    const { x, z } = v.position,
      ms = v.forwardSpeedMs;
    const bytes = new Float64Array([...raw, shift]);
    inputs.update(bytes);
    history.update(bytes);
    contact = direct = 0;
    sim.step(cmd);
    loc.update(v.position);
    history.update(
      JSON.stringify([v.position, v.rotation, v.linearVelocity, v.angularVelocity, v.wheels]),
    );
    assert(Number.isFinite(v.engineRpm + v.speedMs + v.yawRateRadS + loc.s + loc.lateral));
    const w = v.wheels;
    const front = w[0].driveTorqueNm! + w[1].driveTorqueNm!,
      rear = w[2].driveTorqueNm! + w[3].driveTorqueNm!;
    const total = front + rear,
      share = v.frontTorqueShare!;
    // Independent net crank demand at the pre-step road speed. Coast is a
    // separate retarding force, not positive torque at the contact patch.
    const reduction = gearRatioFor(v.gear, d) * d.finalDriveRatio;
    const rpm = (ms * reduction * 30) / (Math.PI * p.wheelRadiusM);
    const crank =
      evaluateTorqueCurve(v.engineRpm, d) * d.peakTorqueNm * v.engineLoad * drive.tcsFactor;
    const drag = overrunTorqueNm(d, rpm, v.engineLoad);
    const request = Math.max(0, crank - drag) * reduction * d.drivetrainEfficiency;
    stats.residualNm = Math.max(
      stats.residualNm,
      Math.abs(total - request),
      Math.abs(front - total * share),
    );
    assert(share >= 0 && share <= 0.5 && v.gear >= 1 && v.gear <= 5);
    if (!d.activeCenter) assert.equal(share, d.frontTorqueSplit);
    const delta = Math.abs(w[3].driveTorqueNm! - w[2].driveTorqueNm!);
    if (!d.rearVectoring) assert.equal(delta, 0);
    assert(delta <= 0.3 * rear + 1e-8);
    stats.peakFront = Math.max(stats.peakFront, share);
    stats.maxDeltaNm = Math.max(stats.maxDeltaNm, delta);
    stats.distance += Math.hypot(v.position.x - x, v.position.z - z);
    stats.maxOffset = Math.max(stats.maxOffset, Math.abs(loc.lateral));
    stats.maxSlip = Math.max(stats.maxSlip, Math.abs(v.slipAngleDeg));
    stats.light += +(v.groundedWheels !== 4);
    stats.abs += +v.absActive;
    stats.tcs += +v.tcsActive;
    stats.minAbs = Math.min(stats.minAbs, rig['inputAssistState'].absFactor);
    stats.minTcs = Math.min(stats.minTcs, drive.tcsFactor);
    for (const wheel of w) {
      if (!wheel.grounded) assert(wheel.longitudinalForceN === 0 && wheel.lateralForceN === 0);
      if (wheel.grounded && wheel.surface !== 'asphalt') stats.edge ??= stats.ticks;
      const peak =
        wheel.normalLoadN *
        computeEffectiveMu(
          p.tire,
          SURFACES[wheel.surface].gripMultiplier,
          wheel.normalLoadN,
          wheel.index < 2,
        );
      stats.excessN = Math.max(
        stats.excessN,
        Math.hypot(wheel.longitudinalForceN, wheel.lateralForceN) - peak,
      );
    }
    stats.ticks++;
    stats.collisions = v.totalCollisions;
    stats.penalty = !!v.penalty;
  }
  function row() {
    return {
      i: stats.ticks - 1,
      raw: [cmd.throttle, cmd.steer, cmd.brake, cmd.gearShiftRequest],
      s: loc.s,
      offset: loc.lateral,
      ...sample({ sim, p, v }),
      flags: [v.absActive, v.tcsActive],
      share: v.frontTorqueShare,
      moment: [contact, direct],
      ...(drive.centerGrip && { next: { ...drive.centerGrip } }),
      ...(stats.edge !== null && { surface: v.wheels.map((w) => w.surface) }),
    };
  }
  return { sim, v, p, loc, initial, stats, inputs, boundary, step, row };
}
