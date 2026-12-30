// node --import tsx dev/mountain/rr/fixed.ts <P8 tree> <P5 GC8 tree>
import assert from 'node:assert/strict';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { chassisInertia } from '../../../src/physics/chassis-load';
import { fleet } from '../../../src/shared/fleet';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { parseVehiclePreset } from '../../../src/shared/presets';
import { makeInput } from '../../headless/scenarios';
import { straight } from '../../legends/straight';
import { stage } from '../awd/contact';
import { frozen, type Pedals } from '../frozen';
import { hairpin } from '../hairpin';
import { id, finish, gates, previous, prior, retired, save } from './fixture';

const old: typeof mountainPreset = (await import(prior('src/shared/mountain-cars.ts')))
  .mountainPreset;
const unchanged = fleet.filter((car) => car !== id);
for (const car of unchanged) assert.deepEqual(mountainPreset(car), old(car));
assert.deepEqual(parseVehiclePreset(old(id)), old(id));
const flat = straight(),
  bend = hairpin(1);
for (const point of flat.points) point.left = point.right = 12;
const tapeSource = 'cb540df0020dd10975ad4e9978212a1b572897a5';
const { entry, input, k } = await frozen(process.argv[3], tapeSource);

async function support(create: typeof mountainSimulation) {
  const sim = await create(flat, 350, id, 731);
  try {
    const p = sim.getPreset(),
      v = sim.getSnapshot();
    sim.createCircuitField([{ preset: p, mode: 'Sport' }]).stage(0, 350, 0, 0);
    const cmd = makeInput(0, 0, 0, 0, false);
    for (let i = 0; i < 360; i++) sim.step(cmd);
    const body = sim['rig']['chassisBody'];
    const load = v.wheels.map((w) => w.normalLoadN),
      total = load.reduce((a, b) => a + b, 0);
    const front = (load[0]! + load[1]!) / total;
    const height = body.worldCom().y;
    const inertia = body.principalInertia(),
      installed = chassisInertia(p);
    const target = (p.rearAxleZM - p.comOffsetZM) / (p.frontAxleZM + p.rearAxleZM);
    assert(
      v.groundedWheels === 4 &&
        Math.abs(total / (9.81 * p.massKg) - 1) < 0.03 &&
        Math.abs(target - front) < 0.02,
    );
    for (const axis of ['x', 'y', 'z'] as const)
      assert(Math.abs(inertia[axis] / installed[axis] - 1) < 1e-5);
    const distribution = p.massDistribution;
    const unit = distribution?.powertrain;
    const sensitivity =
      distribution &&
      unit &&
      [-0.15, 0.15].map((dz) => ({
        dz,
        yaw: chassisInertia({
          ...p,
          massDistribution: {
            ...distribution,
            powertrain: { ...unit, centerZM: unit.centerZM + dz },
          },
        }).y,
      }));
    return {
      kg: body.mass(),
      load,
      total,
      front,
      target,
      height,
      z: p.comOffsetZM,
      inertia,
      installed,
      sensitivity,
    };
  } finally {
    sim.dispose();
  }
}

// Move only the estimated assembly centroid. The remaining shell moves
// oppositely to keep the axle distribution, CG height and mass unchanged.
const centered: typeof mountainSimulation = async (...args) => {
  const sim = await mountainSimulation(...args);
  const p = sim.getPreset(),
    md = p.massDistribution!;
  sim.loadPreset(
    {
      ...p,
      massDistribution: { ...md, powertrain: { ...md.powertrain!, centerZM: p.comOffsetZM } },
    },
    true,
  );
  return sim;
};

async function test(
  create: typeof mountainSimulation,
  name: 'steer' | 'power' | 'brake' | 'entry',
) {
  const turn = name === 'entry';
  const run = await stage(create, id, turn ? bend : flat, turn ? 110 : 350);
  const { sim, stats, step, row, v, p } = run;
  try {
    const samples: ReturnType<typeof row>[] = [];
    const { crossings, missed, capture } = gates(run, turn ? [130, 152, 160, 180, 210] : []);
    const horizon = turn ? 1200 : name === 'brake' ? 360 : name === 'steer' ? 240 : 120;
    let steerFlip = 0,
      yawFlip = 0;
    const command = (i: number): Pedals => {
      if (turn) return entry[i]!;
      if (name === 'steer') return [0.22, i < 120 ? 0.25 : -0.3, 0];
      return name === 'power' ? [1, 0, 0] : [0, 0, 1];
    };
    for (let i = 0; i < horizon; i++) {
      step(command(i));
      capture();
      if (name === 'steer' && i >= 120) {
        if (!steerFlip && v.wheels[0].steerAngleRad < 0) steerFlip = i - 119;
        if (!yawFlip && v.yawRateRadS < 0) yawFlip = i - 119;
      }
      const end =
        stats.collisions > 0 ||
        stats.penalty ||
        i === horizon - 1 ||
        (name === 'brake' && v.speedMs <= 1);
      const checkpoint = turn
        ? [59, k - 1, k + 11, k + 119]
        : name === 'steer'
          ? [11, 119, 131, 143]
          : [11, 59];
      if (end || checkpoint.includes(i)) samples.push(row());
      if (end) break;
    }
    if (name === 'brake') assert(v.speedMs <= 1);
    if (name === 'steer') assert(yawFlip > 0 && steerFlip > 0);
    return {
      name,
      ...finish(run),
      ...(turn && { crossings, missed }),
      ...(name === 'steer' && {
        steerFlip,
        yawFlip,
        kg: p.massKg,
        z: p.comOffsetZM,
        height: p.massDistribution?.cgHeightM,
        inertia: sim['rig']['chassisBody'].principalInertia(),
      }),
      samples,
    };
  } finally {
    sim.dispose();
  }
}

async function series(create: typeof mountainSimulation) {
  const base = await support(create);
  const tests = [];
  for (const name of ['steer', 'power', 'brake', 'entry'] as const)
    tests.push(await test(create, name));
  return { base, tests };
}
const before = await series(previous),
  after = await series(mountainSimulation);
const control = await test(centered, 'steer');
const mounted = after.tests[0]!;
for (const key of ['kg', 'z', 'height', 'commands'] as const)
  assert.equal(control[key], mounted[key]);
assert.equal(control.inertia!.z, mounted.inertia!.z);
assert(control.inertia!.y < mounted.inertia!.y);
for (const pair of [before, after])
  for (const r of pair.tests) {
    if (r.name === 'entry' && r.stats.ticks === 1200)
      assert.equal(r.commands, 'ae4f0c50c7c5c54c13c4154ddb36bbbf97cb9fe8fe349938933722fa57536d61');
    console.log(
      r.name,
      r.stats.ticks,
      r.stats.edge,
      r.stats.collisions,
      r.stats.light,
      r.stats.penalty,
    );
  }
save('fixed', {
  id,
  retired,
  revision: recordRevision(id),
  unchanged,
  tapeSource,
  input,
  k,
  before,
  after,
  control,
});
