import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { session, game } from '../cars/browser';
import { modelFor } from '../../../src/shared/vehicle-media';
import { isCar } from '../../../src/shared/fleet';
import type { original } from './old';
import assert from 'node:assert/strict';

const root = process.argv[2]!;
mkdirSync(root, { recursive: true });
await session('motor', async (open) => {
  for (const id of process.argv.length > 3 ? process.argv.slice(3) : ['r32', 'nsx']) {
    assert(isCar(id));
    const page = await open();
    const { bytes, shifts, trace } = await page.evaluate(
      async ({ path, id }): ReturnType<typeof original> => (await import(path)).original(id),
      { path: '/dev/av/motor/old.ts', id },
    );
    const v = await game(page, id, 0, false, false, !!modelFor(id));
    const first = shifts[0]!;
    console.log(id, shifts, trace[first - 1]?.slice(4, 7));
    const at = [
      Math.floor(first / 2) * 2,
      Math.ceil((first + 1) / 2) * 2,
      Math.ceil((first + 1) / 2) * 2 + 18,
      638,
      650,
      738,
      746,
    ];
    let tick = 0;
    for (const [i, t] of at.entries()) {
      const shot = await v.evaluate(
        (car, n) => {
          car.drive(n[0]!, false, 0, n[1]);
          return car.photo().picture;
        },
        [t - tick, t > 638 && t <= 738 ? 0 : 1],
      );
      tick = t;
      writeFileSync(join(root, id + i + '.png'), Buffer.from(shot, 'base64'));
    }
    const result = await v.evaluate((car) => car.finish());
    result.trace.forEach((row, i) => assert.deepEqual(row, trace[i]!.slice(0, 8)));
    assert.deepEqual(
      result.shifts,
      shifts.filter((s) => s <= tick),
    );
    writeFileSync(join(root, id + '.pcm'), Buffer.from(bytes, 'base64'));
    writeFileSync(
      join(root, id + '.json'),
      JSON.stringify({ at, shifts, trace, backend: result.backend }),
    );
    await page.close();
  }
});
