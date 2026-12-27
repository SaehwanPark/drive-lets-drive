import { session } from '../cars/browser';
import type { route } from './scene';
import type { Plan } from './sketch';
import { createHash } from 'node:crypto';
import media from '../../../src/shared/haruna-media.json';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
const root = process.argv[2]!;
const list = process.argv[3]!.split(',').map((s) => {
  const [place, time, direction] = s.split('/');
  return { k: Number(place), night: time === 'n', up: direction === 'u' };
});
const poses = new Map<string, number[][]>();
for (const plan of process.argv.slice(4) as Plan[]) {
  const dir = join(root, plan);
  mkdirSync(dir, { recursive: true });
  const study = ['shelf', 'crown', 'street', 'garden'].includes(plan)
    ? readFileSync(join(dir, 'landscape.glb'))
    : undefined;
  await session(
    'ridge',
    async (open) => {
      for (const up of new Set(list.map((o) => o.up))) {
        const page = await open();
        page.on('console', (m) => {
          if (m.type() === 'error') console.error(m.text().slice(0, 240));
        });
        if (study)
          await page.route('**/av/haruna/landscape.glb', (r) => r.fulfill({ body: study }));
        else if (plan !== 'full' && plan !== 'ray')
          await page.route('**/av/haruna/landscape.glb', (r) => r.fulfill({ body: 'truncated' }));
        const game = await page.evaluateHandle(
          async ({ src, up, plan }): ReturnType<typeof route> =>
            (await import(src)).route(up, plan),
          { src: '/dev/av/ridge/scene.ts', up, plan },
        );
        for (const point of list.filter((p) => p.up === up)) {
          const { jpg, meta, rolling } = await game.evaluate(
            (g, p) => g.still(p.k, p.night),
            point,
          );
          const tag = point.k + (point.night ? '-night' : '-day') + (up ? '-up' : '-down');
          assert(meta.bend && meta.backend === 'WebGPU', JSON.stringify([meta.backend, meta.bend]));
          assert.equal(
            meta.ridge,
            ['full', 'shelf', 'crown', 'street', 'garden', 'ray'].includes(plan),
            tag,
          );
          if (poses.has(tag)) assert.deepEqual(meta.trace, poses.get(tag));
          poses.set(tag, meta.trace);
          writeFileSync(join(dir, tag + '.jpg'), Buffer.from(jpg, 'base64'));
          for (const [n, shot] of rolling.entries())
            writeFileSync(join(dir, tag + '-' + (n + 1) + '.jpg'), Buffer.from(shot, 'base64'));
          writeFileSync(join(dir, tag + '.json'), JSON.stringify(meta) + '\n');
          console.log(plan, tag);
        }
        await game.evaluate((g) => g.close());
        await page.close();
      }
    },
    [
      {
        name: 'ridge-layouts',
        enforce: 'pre',
        load(id) {
          if (study && id.endsWith('/src/shared/haruna-media.json'))
            return JSON.stringify({
              ...media,
              landscape: {
                path: 'av/haruna/landscape.glb',
                bytes: study.length,
                sha256: createHash('sha256').update(study).digest('hex'),
              },
            });
        },
      },
    ],
  );
}
