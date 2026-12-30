// Short checks not requiring a second game drive. Run after fixed.ts.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { parseTrack } from '../../../src/shared/circuit/track';
import { chassisInertia } from '../../../src/physics/chassis-load';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { fleet } from '../../../src/shared/fleet';
import { STOCK_ASSISTS } from '../../../src/shared/driver-settings';
import { bench } from '../bench';
import { awd, type Awd } from '../phase79c/line';
import { fork, hillInput } from '../phase79c/measure';
import { stage } from './contact';

const root = process.argv[2];
assert(root);
const git = (...args: string[]) => execFileSync('git', args, { encoding: 'utf8' }).trim();
const source = git('rev-parse', 'HEAD'),
  base = git('-C', root, 'rev-parse', 'HEAD');
assert.equal(git('status', '--porcelain', '--', 'src', 'dev/mountain', 'public/circuits'), '');
assert.equal(git('-C', root, 'status', '--porcelain'), '');
assert.equal(base, 'cb540df0020dd10975ad4e9978212a1b572897a5');
const old: typeof mountainPreset = (
  await import(pathToFileURL(resolve(root, 'src/shared/mountain-cars.ts')).href)
).mountainPreset;
const unchanged = fleet.filter((id) => !awd.some((car) => id === car));
for (const id of unchanged) assert.deepEqual(mountainPreset(id), old(id));
const hill = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');

async function staticLoads(id: Awd) {
  const { p, sim, v, stage, drive } = await bench(id);
  try {
    stage(0);
    for (let i = 0; i < 360; i++) drive(0);
    const body = sim['rig']['chassisBody'];
    const actual = body.principalInertia(),
      installed = chassisInertia(p);
    for (const axis of ['x', 'y', 'z'] as const)
      assert(Math.abs(actual[axis] / installed[axis] - 1) < 1e-5);
    const load = v.wheels.map((w) => w.normalLoadN);
    const total = load.reduce((a, b) => a + b, 0),
      front = (load[0]! + load[1]!) / total;
    assert(Math.abs(total - p.massKg * 9.81) < p.massKg * 9.81 * 0.03);
    assert(Math.abs(front - p.massDistribution!.frontFraction) < 0.02);
    const unit = p.massDistribution!.powertrain!;
    const shifted = [-0.2, 0.2].map(
      (dz) =>
        chassisInertia({
          ...p,
          massDistribution: {
            ...p.massDistribution!,
            powertrain: { ...unit, centerZM: unit.centerZM + dz },
          },
        }).y,
    );
    return {
      kg: body.mass(),
      load,
      front,
      height: body.worldCom().y,
      previous: chassisInertia(old(id)),
      installed,
      shifted,
    };
  } finally {
    sim.dispose();
  }
}

// Reference is post(146) in fixed.ts. Do not let the driver replan after
// removing the retarding torque or the explicit stability term.
async function control(id: Awd, coast: boolean, pre: unknown) {
  const lab = await stage(mountainSimulation, id, hill, 1973);
  const { sim, v, p, stats } = lab;
  try {
    for (let i = 0; i < fork; i++) lab.step(hillInput('hold', i));
    assert.deepEqual(lab.boundary(), pre);
    const assists = { ...STOCK_ASSISTS };
    if (coast) {
      delete p.drivetrain.overrunCc;
      p.drivetrain.liftOffOversteerFactor = 0;
    } else assists.stability = 0;
    for (let i = fork; i < fork + 12; i++)
      lab.step(hillInput(coast ? 'lift' : 'exit', i), 0, assists);
    assert(
      v.gear === 1 && !stats.light && !stats.collisions && !stats.penalty && stats.edge === null,
    );
    const row = lab.row();
    if (coast) assert.deepEqual(row.coast, [0, 0]);
    return row;
  } finally {
    sim.dispose();
  }
}

// The 79A short split-surface slice, without the gearing or lap loops.
async function traction(offset: number) {
  const { sim, v, stage, drive } = await bench('r32');
  try {
    stage(21, 350, offset);
    let peak = 0,
      peakTick = -1,
      returned = -1;
    const rows = [];
    for (let i = 0; i < 210; i++) {
      const gas = i >= 90 && i < 150 ? 0.9 : 0;
      const request = drive(gas);
      const share = v.frontTorqueShare!;
      if (share > peak) {
        peak = share;
        peakTick = i;
      }
      if (i >= 150 && share === 0 && returned === -1) returned = i;
      if ([89, 101, 119, 149, 150].includes(i) || i === returned) {
        const grip = sim['rig']['drivetrainState'].centerGrip!;
        rows.push({
          i,
          gas,
          share,
          speed: v.speedKmh,
          next: { ...grip },
          nm: [request.front, request.rear],
          wheels: v.wheels.map((w) => [
            w.surface,
            w.normalLoadN,
            w.longitudinalForceN,
            w.lateralForceN,
            w.slipRatio,
          ]),
        });
      }
    }
    assert(peak > 0 && peak <= 0.5 && returned >= 150 && returned <= 206);
    assert.equal(
      rows.some((r) => r.wheels.some((w) => w[0] === 'grass')),
      offset > 0,
    );
    stage(0);
    assert.equal(v.frontTorqueShare, 0);
    assert.deepEqual(sim['rig']['drivetrainState'].centerGrip, {
      frontNm: 0,
      rearNm: 0,
      dry: false,
    });
    return { offset, peak, peakTick, returned, rows };
  } finally {
    sim.dispose();
  }
}
const rows = [];
for (const id of awd) {
  const fixed = JSON.parse(readFileSync('artifacts/phase79c-awd/' + id + '-fixed.json', 'utf8'));
  assert.equal(fixed.base, base);
  assert.equal(
    git('diff', '--name-only', fixed.source, 'HEAD', '--', 'src', 'public/circuits'),
    '',
  );
  const pre = fixed.after.find((r: { name: string }) => r.name === 'exit').pre;
  rows.push({
    id,
    parent: fixed.source,
    pre,
    static: await staticLoads(id),
    free: await control(id, true, pre),
    noStability: await control(id, false, pre),
  });
}
console.log(
  JSON.stringify(
    { base, source, unchanged, rows, traction: [await traction(0), await traction(11.86)] },
    (_key, n: unknown) => (typeof n === 'number' ? +n.toFixed(7) : n),
  ),
);
