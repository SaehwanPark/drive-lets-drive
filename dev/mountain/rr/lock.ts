// A second question after hill.ts: when speed changes the steering curve,
// how much of the lift response survives at equal *actual* wheel angles?
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { stepInputAssist } from '../../../src/physics/input-assist';
import { DRIVING_MODES } from '../../../src/shared/presets';
import { makeInput } from '../../headless/scenarios';
import { stage } from '../awd/contact';
import { fork, hillInput } from '../phase79c/measure';
import { finish, hill, id, save, type Run } from './fixture';

const reference = JSON.parse(readFileSync('artifacts/phase79c-rr/hill.json', 'utf8'));
const parent = reference.reference.find(
  (r: { car: string; revision: { physics: number } }) => r.car === id && r.revision.physics === 9,
);
assert.equal(reference.fork, fork);

// Invert the normal pad response on disposable copies only. The actual
// simulation gets one unmodified input step. Check both contact angles,
// including any low-speed limitation, after every step.
function stick({ sim, p, v }: Run, gas: number, target: number) {
  const rig = sim['rig'];
  let lo = 0,
    hi = 1;
  for (let k = 0; k < 32; k++) {
    const steer = (lo + hi) / 2;
    const angle = stepInputAssist(
      { ...rig['inputAssistState'] },
      makeInput(gas, 0, steer, 0, false),
      p.assist,
      DRIVING_MODES.Sport,
      v.forwardSpeedMs,
      v.lateralSpeedMs,
      Math.atan2(v.lateralSpeedMs, v.forwardSpeedMs),
      rig['maxLockSlipRatio'],
      1 / 120,
      { ...rig['scratchProcessedInput'] },
    ).steerAngleRad;
    if (angle < target) lo = steer;
    else hi = steer;
  }
  return (lo + hi) / 2;
}

async function compare(change: 'hold' | 'free' | 'lift') {
  const run = await stage(mountainSimulation, id, hill, 1973);
  try {
    for (let i = 0; i < fork; i++) run.step(hillInput('hold', i));
    assert.deepEqual(run.boundary(), parent.lift);
    if (change === 'free') delete run.p.drivetrain.overrunCc;
    const gas = change === 'hold' ? 0.21 : 0;
    const trace = [],
      samples = [];
    let maxError = 0;
    for (let j = 1; j <= 24; j++) {
      const target = 0.12 + 0.02 * Math.min(j / 8, 1);
      const steer = stick(run, gas, target);
      run.step([gas, steer, 0]);
      const x = run.row();
      for (const angle of x.steer.slice(2)) maxError = Math.max(maxError, Math.abs(angle - target));
      trace.push([x.i, target, steer, x.steer[2], x.steer[3], x.speed, x.yaw, x.moment[1]]);
      if (j === 12 || j === 24) samples.push(x);
    }
    const { stats } = run;
    assert(!stats.light && !stats.penalty && !stats.collisions && stats.edge === null);
    assert(maxError < 1e-5, JSON.stringify({ change, maxError, trace }));
    return { change, gas, maxError, ...finish(run), trace, samples };
  } finally {
    run.sim.dispose();
  }
}
const trials = [];
for (const change of ['hold', 'free', 'lift'] as const) trials.push(await compare(change));
save('lock', {
  id,
  parent: reference.source,
  revision: parent.revision,
  lift: parent.lift,
  trials,
});
for (const t of trials) console.log(t.change, t.maxError, t.trace.at(-1));
