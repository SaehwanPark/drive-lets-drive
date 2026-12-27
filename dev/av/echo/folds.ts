import { session } from '../cars/browser';
import type { arm } from './arm';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';

const adjust = process.argv.includes('--adjust');
const dir = join(process.argv[2]!, adjust ? 'adjust' : 'folds');
await session('echo', async (open) => {
  for (const up of [false, true]) {
    const page = await open();
    const scene = await page.evaluateHandle(
      async ({ path, up }): ReturnType<typeof arm> => (await import(path)).arm(up),
      { path: '/dev/av/echo/arm.ts', up },
    );
    const n = await scene.evaluate((f) => f.count);
    for (let i = 0; i < n; i++) {
      const { jpg, ...meta } = await scene.evaluate((f, j) => f.setup(j), i);
      for (const plan of adjust
        ? (['mirror', 'granite'] as const)
        : (['arc', 'sight', 'dry'] as const)) {
        const output = join(dir, plan);
        mkdirSync(output, { recursive: true });
        const { pcm, ...data } = await scene.evaluate((f, p) => f.record(p), plan);
        const tag = join(output, (up ? 'up-' : 'down-') + meta.key);
        const raw = Buffer.from(pcm, 'base64');
        assert.equal(raw.length, 144000 * 8);
        writeFileSync(tag + '.pcm', raw);
        writeFileSync(tag + '.jpg', Buffer.from(jpg, 'base64'));
        writeFileSync(tag + '.json', JSON.stringify({ ...meta, ...data }));
      }
      console.log(up, i);
    }
    await scene.evaluate((f) => f.close());
    await page.close();
  }
});
