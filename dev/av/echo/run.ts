import { session } from '../cars/browser';
import type { bench, variants } from './bench';
import { cameraViews } from '../../../src/shared/drive-view';
import assert from 'node:assert/strict';
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';

const [root, stage, ...names] = process.argv.slice(2) as [
  string,
  string,
  ...(keyof typeof variants | 'dry')[],
];
const originals = JSON.parse(gunzipSync(readFileSync('docs/data/av/68a/takes.json.gz')).toString());
const hold = stage === 'reserved';
await session('echo', async (open) => {
  for (const id of ['r32', 'nsx'] as const)
    for (const up of [false, true]) {
      const page = await open();
      const game = await page.evaluateHandle(
        async ({ path, id, up }): ReturnType<typeof bench> => (await import(path)).bench(id, up),
        { path: '/dev/av/echo/bench.ts', id, up },
      );
      const refs = new Map();
      for (const name of names) {
        const dir = join(root, stage, name);
        mkdirSync(dir, { recursive: true });
        for (const view of cameraViews) {
          const { raw, samples } = await game.evaluate(
            (b, { name, view, hold }) => b.play(name, view, hold),
            { name, view, hold },
          );
          const sound = Buffer.from(raw, 'base64');
          assert.equal(sound.length, samples.length * 168000 * 8);
          for (const [j, { jpg, ...meta }] of samples.entries()) {
            const tag = [id, up ? 'up' : 'down', view, meta.k].join('-');
            const file = join(dir, tag);
            const key = 'before/road/' + id + (up ? '-up-night/' : '-down-day/') + meta.k;
            if (originals[key]) assert.deepEqual(meta.trace, originals[key][1].trace);
            if (refs.has(tag)) assert.deepEqual(meta, refs.get(tag));
            else refs.set(tag, meta);
            writeFileSync(file + '.json', JSON.stringify(meta));
            writeFileSync(file + '.jpg', Buffer.from(jpg, 'base64'));
            writeFileSync(
              file + '.pcm',
              sound.subarray((168000 * j + 24000) * 8, (j + 1) * 168000 * 8),
            );
          }
        }
        console.log(id, up, name, refs.size);
      }
      await game.evaluate((b) => b.close());
      await page.close();
    }
});
