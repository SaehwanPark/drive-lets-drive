// node --import tsx dev/mountain/rr/hill.ts <P8 tree>
import assert from 'node:assert/strict';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { computeEffectiveMu } from '../../../src/physics/tire-model';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import { SURFACES } from '../../../src/shared/surfaces';
import { stage } from '../awd/contact';
import type { Pedals } from '../frozen';
import { awd } from '../phase79c/line';
import { fork, hillInput } from '../phase79c/measure';
import { finish, gates, hill, id, previous, retired, save, type Run } from './fixture';

const resume = fork + 24,
  end = resume + 24;
type Car = Parameters<typeof stage>[1];
type Change =
  'stock' | 'hold' | 'free' | 'upOnLift' | 'noLiftYaw' | 'equalWidths' | 'upOnExit' | 'partial';
function command(i: number, change: Change): Pedals {
  if (i < resume) return hillInput(change === 'hold' ? 'hold' : 'lift', i);
  const unwind = Math.max(0, i - resume - 11) / 12;
  return [change === 'partial' ? 0.25 : 0.8, 0.42 - 0.22 * unwind, 0];
}

// Geometric upper bound given current Fy. This is not a drivetrain
// prediction and must not be substituted for the measured force.
function sample(run: Run) {
  const cap = run.v.wheels.map(
    (w) =>
      w.normalLoadN *
      computeEffectiveMu(
        run.p.tire,
        SURFACES[w.surface].gripMultiplier,
        w.normalLoadN,
        w.index < 2,
      ),
  );
  const spare = run.v.wheels.map((w, i) =>
    Math.max(
      0,
      Math.sqrt(Math.max(0, cap[i]! ** 2 - w.lateralForceN ** 2)) - Math.abs(w.longitudinalForceN),
    ),
  );
  return { ...run.row(), cap, spare };
}

async function trial(car: Car, old = false, change: Change = 'stock') {
  const run = await stage(old ? previous : mountainSimulation, car, hill, 1973);
  const { sim, p, step, boundary, stats } = run;
  try {
    const { crossings, missed, capture } = gates(run, [5734, 5738.2, 5740]);
    const samples = [];
    const liftControl = ['hold', 'free', 'upOnLift', 'noLiftYaw'].includes(change);
    const stop = liftControl ? resume : end;
    let lift: ReturnType<typeof boundary> | undefined,
      exit: ReturnType<typeof boundary> | undefined,
      throttleOn: number | undefined;
    let liftInputs: string | undefined;
    for (let i = 0; i < stop; i++) {
      if (i === fork) {
        lift = boundary();
        if (change === 'free') {
          assert.equal(p.drivetrain.liftOffOversteerFactor, 0);
          delete p.drivetrain.overrunCc;
        }
        if (change === 'noLiftYaw') {
          assert(old && !p.drivetrain.overrunCc && !p.drivetrain.frontTorqueSplit);
          p.drivetrain.coastBraking = 'driven';
        }
      }
      if (i === resume) {
        exit = boundary();
        if (change === 'equalWidths') {
          assert(p.tire.axleReferenceN);
          delete p.tire.axleReferenceN;
        }
      }
      const up = (i === fork && change === 'upOnLift') || (i === resume && change === 'upOnExit');
      step(command(i, change), up ? 1 : 0);
      capture();
      const wheels = run.v.wheels;
      if (i >= resume && wheels[2].longitudinalForceN + wheels[3].longitudinalForceN > 0)
        throttleOn ??= i;
      const done = stats.penalty || stats.collisions > 0;
      if (i === resume - 1) liftInputs = run.inputs.copy().digest('hex');
      if (
        done ||
        i === stop - 1 ||
        (change === 'stock' && [94, fork - 1].includes(i)) ||
        (i >= (liftControl || change === 'stock' ? fork : resume) &&
          [fork, fork + 11, resume - 1, resume, resume + 11].includes(i))
      )
        samples.push(sample(run));
      if (done) break;
    }
    assert(lift && (liftControl || exit));
    assert(liftInputs);
    assert.equal(
      run.initial.pose,
      'f15c33d6c95cbf730aac6223156192522f0497d3dce5c7c4da796772429dce43',
    );
    const revision = old ? retired : recordRevision(car);
    return {
      car,
      revision,
      change,
      ...finish(run),
      liftInputs,
      lift,
      exit,
      throttleOn,
      crossings,
      missed: missed.filter((s) => !liftControl || s <= 5738.2),
      samples,
    };
  } finally {
    sim.dispose();
  }
}

const before = await trial(id, true),
  after = await trial(id);
const reference = [before, after];
for (const car of ['ae86', 'nsx', ...awd] as const) reference.push(await trial(car));
for (const r of reference) {
  console.log(
    r.car,
    r.revision.physics,
    r.stats.ticks,
    r.stats.edge,
    r.stats.light,
    r.stats.collisions,
    r.stats.penalty,
    r.missed,
  );
  assert.equal(r.commands, after.commands);
  assert.equal(r.stats.ticks, end);
}

const controls = [];
for (const change of [
  'noLiftYaw',
  'hold',
  'free',
  'upOnLift',
  'equalWidths',
  'upOnExit',
  'partial',
] as const) {
  const parent = change === 'noLiftYaw' ? before : after;
  const r = await trial(id, parent === before, change);
  assert.deepEqual(r.lift, parent.lift);
  if (r.exit) assert.deepEqual(r.exit, parent.exit);
  if (change === 'equalWidths') assert.equal(r.commands, parent.commands);
  if (change === 'free' || change === 'noLiftYaw') assert.equal(r.commands, parent.liftInputs);
  if (change === 'free') assert(r.samples.every((s) => s.coast.every((f) => f === 0)));
  if (change === 'upOnLift' || change === 'upOnExit') assert(r.samples.every((s) => s.gear === 2));
  controls.push(r);
}
save('hill', { fork, resume, end, reference, controls });
