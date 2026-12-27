import { session } from '../cars/browser';
import { combinations } from './session';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import type { isolate } from './isolate';
const data: Awaited<ReturnType<typeof isolate>>[] = [];
await session('night-mix', async (open) => {
  for (const [id, leader] of combinations) {
    const page = await open();
    const receipt = await page.evaluate(
      async ({ id, leader, path }): ReturnType<typeof isolate> =>
        (await import(path)).isolate(id, leader),
      { id, leader, path: '/dev/av/night/isolate.ts' },
    );
    await page.close();
    assert.deepEqual(receipt.on.shifts, receipt.off.shifts);
    assert(receipt.bypass.peak === 0 && receipt.music.rms > 0.01);
    data.push(receipt);
    console.log(id, leader, receipt.dry, receipt.traffic);
  }
});
writeFileSync(join(process.argv[2]!, 'buses.json'), JSON.stringify(data));
