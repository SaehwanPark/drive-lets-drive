// One second of common full pedal from the same 12 m/s pose as the brake runs.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { straight } from '../../legends/straight';
import { awd, type Awd } from '../phase79c/line';
import { stage } from './contact';

const root = process.argv[2];
assert(root);
const git = (...args: string[]) => execFileSync('git', args, { encoding: 'utf8' }).trim();
const source = git('rev-parse', 'HEAD'),
  base = git('-C', root, 'rev-parse', 'HEAD');
assert.equal(base, 'cb540df0020dd10975ad4e9978212a1b572897a5');
assert.equal(git('status', '--porcelain', '--', 'src', 'dev/mountain'), '');
assert.equal(git('-C', root, 'status', '--porcelain'), '');
const previous: typeof mountainSimulation = (
  await import(pathToFileURL(resolve(root, 'src/mountain-simulation.ts')).href)
).mountainSimulation;
const road = straight();
for (const point of road.points) point.left = point.right = 12;
async function power(id: Awd, create: typeof mountainSimulation) {
  const { sim, v, initial, stats, step, inputs, row } = await stage(create, id, road, 350);
  try {
    const samples = [];
    for (let i = 0; i < 120; i++) {
      const gear = v.gear;
      step([1, 0, 0]);
      if (i === 11 || i === 59 || i === 119 || v.gear !== gear) samples.push(row());
    }
    assert(!stats.light && !stats.collisions && !stats.penalty && stats.edge === null);
    assert(stats.residualNm < 1e-6 && stats.excessN < 1e-6);
    return { id, initial, stats, commands: inputs.digest('hex'), samples };
  } finally {
    sim.dispose();
  }
}
const before = [],
  after = [];
for (const id of awd) {
  before.push(await power(id, previous));
  after.push(await power(id, mountainSimulation));
}
for (const passes of [before, after])
  for (const p of passes) {
    assert.equal(p.initial.pose, before[0]!.initial.pose);
    assert.equal(p.commands, before[0]!.commands);
  }
console.log(
  JSON.stringify({ source, base, before, after }, (k, x: unknown) =>
    typeof x === 'number' && !['excessN', 'residualNm'].includes(k) ? +x.toFixed(7) : x,
  ),
);
