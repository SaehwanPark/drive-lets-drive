import { session } from '../cars/browser';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import type { stand } from './ear';
import type { Variation } from '../timbre/bench';

const [, , root, from, stage] = process.argv;
if (!root || !from || !stage) throw Error('missing path');
const folder = join(root, stage);
mkdirSync(folder, { recursive: true });
const takes: Variation[] = JSON.parse(readFileSync(join(root, from, 'variations.json'), 'utf8'));
for (const test of ['bulkhead', 'trumpet']) {
  let applied = false;
  await session(
    'transfer',
    async (open) => {
      const page = await open();
      const booth = await page.evaluateHandle(
        async (path): ReturnType<typeof stand> => (await import(path)).stand('one'),
        '/dev/av/hybrid/ear.ts',
      );
      for (const k of [5, 13]) {
        const variation = takes[k]!;
        const bytes = await booth.evaluate((b, { k, variation }) => b.play(k, variation, false), {
          k,
          variation,
        });
        writeFileSync(
          join(folder, test + k + '.pcm'),
          Buffer.from(bytes, 'base64').subarray(variation.lead * 400 * 8),
          { flag: 'wx' },
        );
      }
      await booth.evaluate((b) => b.close());
      await page.close();
    },
    [
      {
        name: 'interior',
        enforce: 'pre',
        transform(src, id) {
          if (!id.endsWith('src/audio/motor/electric-position.ts')) return;
          applied = true;
          if (test === 'bulkhead') return src;
          src = src.replace('cabin ? 1.04', 'cabin ? 1.66').replace('cabin ? 15.7', 'cabin ? 6.4');
          return src
            .replace('private readonly bay;', 'private readonly bay;private readonly pipe;')
            .replace(
              'this.bay = new Partition(ctx, output);',
              `this.bay = new Partition(ctx, output);
         this.pipe=ctx.createGain();
         this.pipe.gain.value=0;
         this.rear.input.connect(this.pipe).connect(this.bay.input);`,
            )
            .replace(
              'if (this.bay && this.turbine && h) {',
              `if (this.bay && this.turbine && h) {
        this.pipe?.gain.setTargetAtTime(cabin?1.56:0,now,.016);`,
            );
        },
      },
    ],
  );
  if (!applied) throw Error('unmodified source');
}
