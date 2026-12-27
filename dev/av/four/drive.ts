import { session } from '../cars/browser';
import { motorFaults } from '../motor/requests';
import type { ride, Native } from './live';
import { isCar } from '../../../src/shared/fleet';
import { mkdirSync, copyFileSync, writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';

const [root, stage, id] = process.argv.slice(2);
assert(root && (stage === 'finalsound' || stage === 'rescue') && id && isCar(id));
const fault = motorFaults();
const variants: Native[] = stage === 'rescue' ? ['spacing', 'flows'] : ['fitted', 'native'];
const folder = join(root, stage);
const ref = JSON.parse(readFileSync(join(root, 'base', id + '.json'), 'utf8'));
if (stage === 'finalsound') {
  mkdirSync(join(folder, 'prior'), { recursive: true });
  copyFileSync(join(root, 'base', id + '.pcm'), join(folder, 'prior', id + '.pcm'));
}
await session(
  'fours',
  async (open) => {
    for (const version of variants) {
      fault.offline = version !== 'fitted';
      const dir = join(folder, version);
      mkdirSync(dir, { recursive: true });
      for (const fixed of [false, true]) {
        const page = await open();
        const result: Awaited<ReturnType<typeof ride>> = await page.evaluate(
          async ({ src, id, version, fixed }): ReturnType<typeof ride> =>
            (await import(src)).ride(id, version, fixed),
          { src: '/dev/av/four/live.ts', id, version, fixed },
        );
        assert.deepEqual(result.trace, ref.trace);
        assert.deepEqual(result.shifts, ref.shifts);
        const bytes: Buffer = Buffer.from(result.raw, 'base64');
        assert.equal(bytes.length, 384000 * 2 * 4);
        if (fixed) {
          const x = new Float32Array(bytes.buffer, bytes.byteOffset, bytes.length / 4);
          writeFileSync(
            join(dir, 'fixed.pcm'),
            Float32Array.from({ length: 384000 }, (_, n) => (x[n * 2]! + x[n * 2 + 1]!) * 0.5),
          );
        } else writeFileSync(join(dir, id + '.pcm'), bytes);
        console.log(id, version, fixed, result.trace.length, result.shifts);
        await page.close();
      }
    }
    assert.equal(fault.blocked, stage === 'rescue' ? 4 : 2);
    writeFileSync(
      join(folder, 'requests.json'),
      JSON.stringify({ blocked: fault.blocked, urls: fault.urls }),
    );
  },
  [fault.plugin],
);
