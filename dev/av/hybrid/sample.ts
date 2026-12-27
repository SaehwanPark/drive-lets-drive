import { session } from '../cars/browser';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';
import { join } from 'node:path';
import type { record } from './road';
import assert from 'node:assert/strict';

const [, , folder, car, stage] = process.argv;
assert(folder && (car === 'one' || car === 'evo') && (stage === 'before' || stage === 'after'));
mkdirSync(folder, { recursive: true });
const original = join(folder, 'power.json.gz');
await session('dual', async (open) => {
  const page = await open();
  const { trace, drive } = await page.evaluate(
    async ({ car, src }): ReturnType<typeof record> => (await import(src)).record(car),
    { car, src: '/dev/av/hybrid/road.ts' },
  );
  assert.equal(trace.length, 1920);
  if (stage === 'before') {
    const capacity = car === 'one' ? 8.4 : 6;
    const flap = car === 'one' ? 0.49 : 0.105;
    for (const [i, r] of trace.entries()) {
      assert(r[0] === i + 1 && Math.abs(r[13]! + r[14]! - r[15]! + r[16]! - capacity) < 1e-9);
      assert(Math.abs(r[17]! - r[18]! - r[19]!) < 1e-7 && r[10]! * r[9]! === 0);
      assert(
        Math.abs(r[12]! - 0.37 + 0.335 * r[11]!) < 1e-9 &&
          Math.abs(r[27]! - flap * (1 - r[11]!)) < 1e-9,
      );
      assert(Math.abs(r[21]! + r[22]! + r[23]! - r[26]!) < 1e-7 && r[24]! * r[25]! === 0);
    }
    const shifts = trace.filter(
      (r, i) => i > 0 && r[7]! > trace[i - 1]![7]! && r[1]! > 0.7 && r[3]! > 30,
    );
    console.log(
      'shifts [tick, gear, front rpm, engine rpm, mechanical, front kW]',
      shifts.map((r) => [0, 7, 8, 20, 21, 23].map((k) => +r[k]!.toFixed(4))),
    );
    assert(shifts.length && trace.some((r) => r[11] === 1) && trace.some((r) => r[10]! > 0));
    console.log('final', trace.at(-1)!.slice(13, 17));
    writeFileSync(original, gzipSync(JSON.stringify(trace)), { flag: 'wx' });
  } else assert.deepEqual(trace, JSON.parse(gunzipSync(readFileSync(original)).toString()));
  const raw = Buffer.from(drive, 'base64');
  const signal = new Float32Array(raw.buffer, raw.byteOffset, raw.length / 4);
  const peak = signal.reduce((n, v) => Math.max(n, Math.abs(v)), 0);
  assert(signal.length === 1920 * 800 && peak > 0 && peak < 1);
  console.log(stage, trace.length, peak);
  writeFileSync(join(folder, stage + '.pcm'), raw, { flag: 'wx' });
  await page.close();
});
