import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { gzipSync, gunzipSync } from 'node:zlib';
import { cycle } from './trace';

const file = process.argv[2]!;
const rows = await cycle(() => {});
const col = (i: number) => rows.map((r) => r[i]!);
for (const r of rows) {
  assert(Math.abs(r[13]! + r[14]! - r[15]! + r[16]! - 165) < 1e-8);
  assert(Math.abs(r[17]! - r[18]! - r[19]!) < 1e-7);
  assert(Math.abs(r[12]! - (0.37 - 0.335 * r[11]!)) < 1e-12);
  assert(
    r[9]! >= 0 && r[9]! <= 500.001 && r[10]! >= 0 && r[10]! <= 320.001 && r[9]! * r[10]! === 0,
  );
}
console.log(
  'ticks, peak speed, power, recovered kWh, final speed, battery, open ticks',
  rows.length,
  Math.max(...col(3)),
  Math.max(...col(9)),
  col(15).at(-1),
  col(3).at(-1),
  col(13).at(-1),
  col(11).filter((x) => x === 1).length,
);
assert(col(11).includes(1) && Math.max(...col(10)) > 310);
if (process.argv.includes('--save'))
  writeFileSync(file, gzipSync(JSON.stringify(rows)), { flag: 'wx' });
else assert.deepEqual(rows, JSON.parse(gunzipSync(readFileSync(file)).toString()));
