import { createHash } from 'node:crypto';
import { session } from '../cars/browser';
import type { lane } from './scene';
import type { Point } from './grid';
import { gunzipSync } from 'node:zlib';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
const root = process.argv[2]!;
const take: Record<string, Point> = JSON.parse(
  gunzipSync(readFileSync(join(root, 'stills.json.gz'))).toString(),
);
const points = Object.fromEntries(process.argv[3]!.split(',').map((tag) => [tag, take[tag]!]));
const anchors = new Map();
for (const plan of process.argv.slice(4)) {
  const dir = join(root, plan);
  mkdirSync(dir, { recursive: true });
  const study = ['frame', 'foil'].includes(plan) ? readFileSync(join(dir, 'gp.glb')) : undefined;
  await session(
    'paddock',
    async (open) => {
      const page = await open();
      page.on('console', (m) => {
        if (m.type() === 'error') console.error(m.text().slice(0, 220));
      });
      if (study) await page.route('**/av/venues/gp.glb', (r) => r.fulfill({ body: study }));
      if (['old', 'gallery', 'scars', 'missing'].includes(plan))
        await page.route('**/av/venues/gp.glb', (r) => r.fulfill({ body: 'incomplete' }));
      if (plan === 'missing')
        await page.route('**/audio/circuit-tribune.ogg', (r) => r.fulfill({ body: 'truncated' }));
      const views = await page.evaluate(
        async ({ src, plan, points }): ReturnType<typeof lane> =>
          (await import(src)).lane(points, plan),
        { src: '/dev/av/gp/scene.ts', points, plan },
      );
      for (const { tag, jpg, kit, ...meta } of views) {
        assert.equal(kit, !['old', 'gallery', 'scars', 'missing'].includes(plan), plan);
        const fixed = { ...meta, boards: undefined, recovery: undefined };
        if (anchors.has(tag)) assert.deepEqual(anchors.get(tag), fixed);
        anchors.set(tag, fixed);
        writeFileSync(join(dir, tag + '.jpg'), Buffer.from(jpg, 'base64'));
        writeFileSync(join(dir, tag + '.json'), JSON.stringify({ kit, ...meta }) + '\n');
        console.log(plan, tag, meta.tick, kit);
      }
      await page.close();
    },
    [
      {
        name: 'GP proposals',
        enforce: 'pre',
        load(id) {
          if (plan === 'twin' && id.endsWith('/src/renderer/gp-marker.ts'))
            return "export * from '/dev/av/gp/pair.ts'";
          if (plan === 'strip' && id.endsWith('/src/renderer/gp-repairs.ts'))
            return "export * from '/dev/av/gp/strip.ts'";
          if (study && id.endsWith('/src/shared/venue-media.json'))
            return JSON.stringify({
              gp: {
                path: 'av/venues/gp.glb',
                bytes: study.length,
                sha256: createHash('sha256').update(study).digest('hex'),
              },
            });
        },
      },
    ],
  );
}
