// Run from the repository root with Node and tsx. Writes JSON to stdout only.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { straight } from '../../../dev/legends/straight';
import { makeInput } from '../../../dev/headless/scenarios';
import { hillInput, fork } from '../../../dev/mountain/phase79c/measure';
import { evaluateTorqueCurve } from '../../../src/physics/drivetrain';
import { computeEffectiveMu } from '../../../src/physics/tire-model';
import { SURFACES } from '../../../src/shared/surfaces';
import { STOCK_ASSISTS } from '../../../src/shared/driver-settings';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import { mountainPreset } from '../../../src/shared/mountain-cars';
const hash = (x: unknown) => createHash('sha256').update(JSON.stringify(x)).digest('hex');
const ids = ['fr_coupe', 'fr_grand', 'r32', 'nsx', 'ae86'] as const;
const specs = () => ids.map((id) => [id, recordRevision(id), hash(mountainPreset(id))]);
const baseline = specs();
const track = straight();
for (const p of track.points) p.left = p.right = 24;
const resume = fork + 24;
const commands = Array.from({ length: resume + 108 }, (_, i) =>
  i < resume
    ? hillInput('lift', i)
    : ([0.85, 0.42 * Math.max(0, 1 - (i - resume) / 36), 0] as const),
);
async function run(id: 'fr_coupe' | 'fr_grand') {
  const sim = await mountainSimulation(track, 350, id, 731);
  try {
    const p = sim.getPreset(),
      d = p.drivetrain,
      v = sim.getSnapshot(),
      rig = sim['rig'],
      a = makeInput(0, 0, 0, 0, false);
    a.assists = STOCK_ASSISTS;
    sim.createCircuitField([{ preset: p, mode: 'Sport' }]).stage(0, 350, 0, 11);
    const entry = [v.forwardSpeedMs, v.gear];
    const rows = [];
    for (const [i, cmd] of commands.entries()) {
      [a.throttle, a.steer, a.brake] = cmd;
      sim.step(a);
      const tcs = rig['drivetrainState'].tcsFactor;
      const coast = rig['scratchDriveOut'];
      const crank = evaluateTorqueCurve(v.engineRpm, d) * d.peakTorqueNm * v.engineLoad * tcs;
      const wheelNm =
        crank * d.gearRatios[v.gear - 1]! * d.finalDriveRatio * d.drivetrainEfficiency;
      const wheels = v.wheels.map((w) => {
        const load = w.normalLoadN,
          fx = w.longitudinalForceN,
          fy = w.lateralForceN;
        const limit =
          load * computeEffectiveMu(p.tire, SURFACES[w.surface].gripMultiplier, load, w.index < 2);
        assert(load > 0 && w.surface === 'asphalt' && Math.hypot(fx, fy) <= limit + 1e-6);
        return { load, fx, fy, limit, requestNm: w.driveTorqueNm!, slip: w.slipRatio };
      });
      assert(!v.totalCollisions && wheels[0]!.requestNm === 0 && wheels[1]!.requestNm === 0);
      assert(Math.abs(wheelNm - wheels[2]!.requestNm - wheels[3]!.requestNm) < 1e-6);
      assert(!coast.engineBrakeFrontExtraN);
      rows.push({
        i,
        gear: v.gear,
        rpm: v.engineRpm,
        pedal: v.engineLoad,
        tcs,
        crank,
        wheelNm,
        coastN: coast.engineBrakeRearExtraN,
        speed: v.speedMs,
        yaw: v.yawRateRadS,
        slipDeg: v.slipAngleDeg,
        wheels,
      });
    }
    return { id, entry, mass: p.massKg, radius: p.wheelRadiusM, drive: d, rows };
  } finally {
    sim.dispose();
  }
}
const cars = [await run('fr_coupe'), await run('fr_grand')];
assert.deepEqual(cars[0]!.entry, cars[1]!.entry);
assert.deepEqual(specs(), baseline);
console.log(JSON.stringify({ baseline, commands, resume, cars }));
