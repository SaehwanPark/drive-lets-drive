// node --import tsx dev/mountain/coast/compare.ts
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { parseTrack } from '../../../src/shared/circuit/track';
import { makeInput } from '../../headless/scenarios';
import { fork, hillInput } from '../phase79c/measure';
import { STOCK_ASSISTS } from '../../../src/shared/driver-settings';
import { evaluateTorqueCurve } from '../../../src/physics/drivetrain';
import { computeEffectiveMu } from '../../../src/physics/tire-model';
import { SURFACES } from '../../../src/shared/surfaces';

import { straight } from '../../legends/straight';
const flat = straight();
for (const point of flat.points) point.left = point.right = 24;
const course = readFileSync('public/circuits/haruna.json');
const track = parseTrack(JSON.parse(course.toString()), 'haruna');
const hash = (bytes: Buffer | string) => createHash('sha256').update(bytes).digest('hex');
const resume = fork + 24;
const fixed = process.argv.includes('--fixed-awd');
const cars = fixed ? (['awd_hatch', 'awd_rally'] as const) : (['ff_exec', 'rr_targa'] as const);
async function measure(id: (typeof cars)[number], legacy: boolean, hill: boolean) {
  const start = hill ? 1973 : 350;
  const sim = await mountainSimulation(hill ? track : flat, start, id, 731);
  try {
    const p = sim.getPreset(),
      rig = sim['rig'],
      v = sim.getSnapshot(),
      input = makeInput(0, 0, 0, 0, false);
    assert.equal(p.drivetrain.coastBraking, 'driven');
    if (legacy) delete p.drivetrain.coastBraking;
    input.assists = STOCK_ASSISTS;
    sim.createCircuitField([{ preset: p, mode: 'Sport' }]).stage(0, start, 0, 11);
    rig['drivetrainState'].engineRpm = 4000;
    Object.assign(v, { engineRpm: 4000 });
    const yaw = rig['applyYawImpulse'],
      body = rig['chassisBody'],
      apply = body.applyImpulseAtPoint;
    let direct = 0,
      contact = 0;
    rig['applyYawImpulse'] = function (j: number) {
      direct += j * rig['scratchUp'].y;
      yaw.call(rig, j);
    };
    body.applyImpulseAtPoint = function (j, pos, awake) {
      if (pos === rig['scratchVecA']) {
        const c = rig['scratchComWorld'];
        contact += (pos.z - c.z) * j.x - (pos.x - c.x) * j.z;
      }
      return apply.call(this, j, pos, awake);
    };
    const rows = [];
    const commands = [];
    for (let i = 0; i < resume + (hill ? 24 : 108); i++) {
      const raw =
        i < resume
          ? hillInput('lift', i)
          : ([fixed ? 0.85 : 0.4, 0.42 * Math.max(0, 1 - (i - resume) / 36), 0] as const);
      commands.push(raw);
      [input.throttle, input.steer, input.brake] = raw;
      direct = contact = 0;
      sim.step(input);
      const d = rig['scratchDriveOut'];
      const wheels = v.wheels.map((w) => {
        const load = w.normalLoadN;
        const limit =
          load * computeEffectiveMu(p.tire, SURFACES[w.surface].gripMultiplier, load, w.index < 2);
        const fx = w.longitudinalForceN,
          fy = w.lateralForceN;
        assert(Math.hypot(fx, fy) <= limit + 1e-6);
        if (fixed) assert(load > 0 && w.surface === 'asphalt');
        return {
          load,
          fx,
          fy,
          limit,
          slip: w.slipAngleRad,
          ...(fixed && { requestNm: w.driveTorqueNm, ratio: w.slipRatio }),
        };
      });
      assert(
        !v.totalCollisions && Number.isFinite(v.speedMs + v.yawRateRadS),
        JSON.stringify([id, legacy, i, v.totalCollisions, v.speedMs]),
      );
      const drive = p.drivetrain,
        tcs = rig['drivetrainState'].tcsFactor;
      if (fixed) {
        const total =
          evaluateTorqueCurve(v.engineRpm, drive) *
          drive.peakTorqueNm *
          v.engineLoad *
          tcs *
          drive.gearRatios[v.gear - 1]! *
          drive.finalDriveRatio *
          drive.drivetrainEfficiency;
        const share = drive.frontTorqueSplit;
        for (const w of v.wheels)
          assert(
            Math.abs(w.driveTorqueNm! - total * (w.index < 2 ? share : 1 - share) * 0.5) < 1e-6,
          );
        const front = d.engineBrakeFrontExtraN ?? 0;
        assert(Math.abs(front - (legacy ? 0 : share) * (front + d.engineBrakeRearExtraN)) < 1e-6);
      }
      rows.push({
        ...(fixed && { gear: v.gear, rpm: v.engineRpm, pedal: v.engineLoad, tcs }),
        i,
        coast: [d.engineBrakeFrontExtraN ?? 0, d.engineBrakeRearExtraN],
        direct,
        contact,
        yaw: v.yawRateRadS,
        slip: v.slipAngleDeg,
        speed: v.speedMs,
        steer: v.wheels[0].steerAngleRad,
        wheels,
      });
    }
    return { inputs: hash(JSON.stringify(commands)), rows };
  } finally {
    sim.dispose();
  }
}
const cases = [];
for (const hill of fixed ? [false] : [true, false])
  for (const id of cars) {
    const before = await measure(id, true, hill),
      after = await measure(id, false, hill);
    assert.equal(before.inputs, after.inputs);
    assert.deepEqual(before.rows.slice(0, 55), after.rows.slice(0, 55));
    const front = id === 'ff_exec';
    const fx = (row: (typeof after.rows)[number], start: number) =>
      row.wheels[start]!.fx + row.wheels[start + 1]!.fx;
    for (const row of after.rows.slice(fork, resume)) {
      assert(row.wheels.every((w) => w.load > 0));
      if (fixed) {
        assert(row.coast.every((n) => n > 0) && fx(row, 0) < 0 && fx(row, 2) < 0);
        continue;
      }
      assert(row.coast[front ? 0 : 1]! > 0 && row.coast[front ? 1 : 0] === 0);
      assert(fx(row, front ? 0 : 2) < fx(row, front ? 2 : 0));
    }
    if (fixed) {
      const old = before.rows[55]!,
        next = after.rows[55]!;
      const move = next.coast[0]!;
      assert(move > 0 && Math.abs(old.coast[1]! - next.coast[1]! - move) < 1e-6);
      assert(Math.abs(fx(old, 0) - fx(next, 0) - move) < 1e-6);
      assert(Math.abs(fx(next, 2) - fx(old, 2) - move) < 1e-6);
      for (const row of after.rows.slice(resume)) assert(fx(row, 0) > 0 && fx(row, 2) > 0);
      const exit = after.rows[resume]!;
      const inner = exit.wheels[2]!,
        outer = exit.wheels[3]!;
      assert(
        inner.load < outer.load && Math.abs(inner.limit - Math.hypot(inner.fx, inner.fy)) < 1e-6,
      );
      assert(outer.limit > Math.hypot(outer.fx, outer.fy));
    } else if (front) assert(fx(before.rows[fork]!, 0) > fx(before.rows[fork]!, 2));
    else assert(before.rows[fork]!.direct > 0 && after.rows[fork]!.direct === 0);
    const lift = after.rows[resume - 1]!,
      end = after.rows.at(-1)!;
    assert(end.speed > lift.speed && fx(end, front ? 0 : 2) > 0);
    assert(Math.abs(end.yaw) < Math.abs(lift.yaw) && Math.abs(end.slip) < Math.abs(lift.slip));
    cases.push({ hill, id, inputs: before.inputs, before: before.rows, after: after.rows });
  }
console.log(
  JSON.stringify({
    course: fixed ? hash(JSON.stringify(flat.points)) : hash(course),
    fork,
    resume,
    cases,
  }),
);
