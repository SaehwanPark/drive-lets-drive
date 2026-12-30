// All three fixed exits reached grass just before the 500 ms cut. Check
// what happens next without changing pedals or comparing post-impact forces.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { parseTrack } from '../../../src/shared/circuit/track';
import { awd } from '../phase79c/line';
import { fork, hillInput } from '../phase79c/measure';
import { stage } from './contact';

const git = (...args: string[]) => execFileSync('git', args, { encoding: 'utf8' }).trim();
assert.equal(git('status', '--porcelain', '--', 'src', 'dev/mountain', 'public/circuits'), '');
const source = git('rev-parse', 'HEAD');
const hill = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const rows = [];
for (const id of awd) {
  const fixed = JSON.parse(readFileSync('artifacts/phase79c-awd/' + id + '-fixed.json', 'utf8'));
  assert.equal(
    git('diff', '--name-only', fixed.source, 'HEAD', '--', 'src', 'public/circuits'),
    '',
  );
  const ref = fixed.after.find((p: { name: string }) => p.name === 'exit');
  assert(ref.stats.edge !== null && !ref.stats.collisions && ref.stats.ticks === fork + 60);
  const { sim, step, inputs, stats, boundary, row } = await stage(
    mountainSimulation,
    id,
    hill,
    1973,
  );
  try {
    for (let i = 0; i < ref.stats.ticks; i++) {
      if (i === fork) assert.deepEqual(boundary(), ref.pre);
      step(hillInput('exit', i));
    }
    assert.equal(inputs.copy().digest('hex'), ref.commands);
    const cut = row();
    const rounded = JSON.parse(
      JSON.stringify(cut, (_key, n: unknown) => (typeof n === 'number' ? +n.toFixed(7) : n)),
    );
    assert.deepEqual(rounded, ref.samples.at(-1));
    let previous = cut;
    while (stats.ticks < fork + 120 && !stats.collisions && !stats.penalty) {
      previous = row();
      step(hillInput('exit', stats.ticks));
    }
    rows.push({
      id,
      parent: fixed.source,
      matched: ref.commands,
      previous,
      end: row(),
      collisions: stats.collisions,
      penalty: stats.penalty,
    });
  } finally {
    sim.dispose();
  }
}
console.log(
  JSON.stringify({ source, rows }, (_key, n: unknown) =>
    typeof n === 'number' ? +n.toFixed(7) : n,
  ),
);
