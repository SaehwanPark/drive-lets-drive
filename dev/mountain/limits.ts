import { readFileSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { guideBinding } from '../../src/shared/circuit/guide-binding';
import { originalRevision } from '../../src/shared/circuit/revisions';
import { instrument } from '../duel/dynamometer';
import { mountainModels, mountainPreset } from '../../src/shared/mountain-cars';
import { STOCK_ASSISTS } from '../../src/shared/driver-settings';

const target = 'src/data/generated/mountain-limits.json';
const args = process.argv.slice(2).filter((arg) => arg !== '--write');
const ids = args.length ? mountainModels.filter((id) => id === args[1]) : mountainModels;
if (args.length && (args.length !== 2 || args[0] !== '--car' || ids.length !== 1))
  throw Error('Expected --car <stock id>');
const previous = JSON.parse(readFileSync(target, 'utf8'));
const rig = await instrument();
try {
  const rows = Object.fromEntries(
    ids.map((id) => {
      const preset = mountainPreset(id),
        spec = preset.mountain!;
      const result = rig.measure({
        preset,
        mode: 'Sport',
        parts: null,
        assists: STOCK_ASSISTS,
        physics: spec.physics,
      });
      const { launchKmh, bands, trace } = result;
      const row = {
        physics: spec.physics,
        version: spec.version,
        trace,
        launch: Math.round(launchKmh * 10),
        lateral: bands.flatMap((b) => [Math.round(10 * b.lateralKmh), Math.round(100 * b.lateral)]),
        braking: bands.flatMap((b) => [Math.round(10 * b.brakeKmh), Math.round(100 * b.brake)]),
      };
      console.log(
        id,
        trace,
        'accepted at each speed',
        bands.map((b) => b.accepted),
      );
      return [
        id,
        originalRevision(id, spec)
          ? row
          : { ...row, binding: guideBinding(preset, 'Sport', STOCK_ASSISTS, row) },
      ];
    }),
  );
  const result = args.length ? { ...previous, ...rows } : rows;
  if (process.argv.includes('--write'))
    writeFileSync(target, JSON.stringify(result, null, 2) + '\n');
  else assert.deepEqual(result, previous);
  console.log(ids.length, 'stock cars, 8 speed bands');
} finally {
  rig.dispose();
}
