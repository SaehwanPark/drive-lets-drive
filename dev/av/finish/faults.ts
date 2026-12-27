import { session } from '../cars/browser';
import type { recovery } from './recovery';
import { mkdirSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const root = process.argv[2];
assert(root);
const manthey = process.argv.includes('--manthey');
const target = process.argv.includes('--ae86')
  ? 'ae86'
  : process.argv.includes('--evo6')
    ? 'evo6'
    : process.argv.includes('--gc8')
      ? 'gc8'
      : 'r32';
await session('finish-fault', async (open) => {
  for (const gl of [false, true])
    for (const id of manthey ? (['gt2', 'gt3'] as const) : ([target, 'nsx'] as const)) {
      const other =
        id === 'gt2'
          ? 'gt3'
          : id === 'gt3'
            ? 'gt2'
            : id === 'nsx' && target !== 'r32'
              ? target
              : undefined;
      const page = await open(gl);
      const { info, photos } = await page.evaluate(
        async ({ src, id, other }): ReturnType<typeof recovery> =>
          (await import(src)).recovery(id, other),
        { src: '/dev/av/finish/recovery.ts', id, other },
      );
      const dir = root + '/' + (gl ? 'gl' : 'gpu') + '/' + id;
      mkdirSync(dir, { recursive: true });
      writeFileSync(dir + '/info.json', JSON.stringify(info, null, 2) + '\n');
      for (const [name, data] of Object.entries(photos))
        writeFileSync(dir + '/' + name + '.jpg', Buffer.from(data, 'base64'));
      console.log(
        dir,
        info.spacing,
        info.released.disposed,
        Math.max(...info.gap.map(Math.abs)),
        Math.max(...info.gap1.map(Math.abs)),
      );
      await page.close();
    }
});
