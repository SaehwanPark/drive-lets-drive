import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { dir, hash } from './source';
import type { instrumentHybrid } from './one-sample';

export type Trace = ReturnType<ReturnType<typeof instrumentHybrid>['result']>;

// Decimal round trips include signed zero, so the motion digest can be
// reconstructed from plain CSV. A matched control only needs the energy
// suffix. In case of a mismatch retain its entire data set for diagnosis.
export function writeFrames(
  name: string,
  { columns, frames, mechanical }: Pick<Trace, 'columns' | 'frames' | 'mechanical'>,
  energyOnly = false,
) {
  const start = energyOnly ? mechanical : 0;
  const header = columns.slice(start);
  if (energyOnly) header.unshift('tick');
  const rows = [header.join(',')];
  for (const row of frames) {
    assert.equal(row.length, columns.length);
    assert(row.every(Number.isFinite));
    const sample = row.slice(start);
    if (energyOnly) sample.unshift(row[0]!);
    rows.push(sample.map((x) => (Object.is(x, -0) ? '-0' : String(x))).join(','));
  }
  const file = name + '.csv.gz',
    bytes = gzipSync(rows.join('\n') + '\n');
  writeFileSync(dir + file, bytes, { flag: 'wx' });
  return { file, sha256: hash(bytes), rows: frames.length, fields: header.length, energyOnly };
}
