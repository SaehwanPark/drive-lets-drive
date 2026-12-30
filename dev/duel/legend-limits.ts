import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { guideBinding } from '../../src/shared/circuit/guide-binding';
import { legendPreset, legends } from '../../src/shared/circuit/legends';
import { originalRevision, recordRevision } from '../../src/shared/circuit/revisions';
import { STOCK_ASSISTS } from '../../src/shared/driver-settings';
import { instrument } from './dynamometer';

const target = 'src/data/generated/legend-limits.json';
const args = process.argv
  .slice(2)
  .filter((arg) => arg !== '--write' && arg !== '--one' && arg !== '--evo');
const id = legends.find((model) => model === args[1]);
if (args.length !== 2 || args[0] !== '--car' || !id) throw Error('Expected --car <legend>');
const revision = recordRevision(id);
assert(!originalRevision(id, revision), 'Original tables belong to the archive');
const previous = JSON.parse(readFileSync(target, 'utf8'));
const observe =
  process.argv.includes('--one') || process.argv.includes('--evo')
    ? (await import('../legends/phase79d/one-launch')).observeLaunch
    : undefined;
if (observe) assert.equal(id, process.argv.includes('--evo') ? 'evo' : 'one');
const rig = await instrument();
try {
  const preset = legendPreset(id);
  const { launchKmh, bands, trace } = rig.measure(
    {
      preset,
      mode: 'Sport',
      parts: null,
      assists: STOCK_ASSISTS,
      physics: revision.physics,
    },
    observe,
  );
  const row = {
    ...revision,
    trace,
    launch: Math.round(launchKmh * 10),
    lateral: bands.flatMap((b) => [Math.round(10 * b.lateralKmh), Math.round(100 * b.lateral)]),
    braking: bands.flatMap((b) => [Math.round(10 * b.brakeKmh), Math.round(100 * b.brake)]),
  };
  const profile = { ...row, binding: guideBinding(preset, 'Sport', STOCK_ASSISTS, row) };
  if (process.argv.includes('--write'))
    writeFileSync(target, JSON.stringify({ ...previous, [id]: profile }, null, 2) + '\n');
  else assert.deepEqual(previous[id], profile);
  console.log(
    id,
    trace,
    profile.binding,
    'accepted at each speed',
    bands.map((b) => b.accepted),
  );
} finally {
  rig.dispose();
}
