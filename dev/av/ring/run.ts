import { createHash } from 'node:crypto';
import { session } from '../cars/browser';
import type { road } from './scene';
import type { Spot } from './drive';
import { gunzipSync } from 'node:zlib';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
const root = process.argv[2]!;
const take: Record<string, Spot> = JSON.parse(
  gunzipSync(readFileSync(join(root, 'stills.json.gz'))).toString(),
);
const points = process.argv[3]!.split(',').map((tag) => ({
  ...take[tag === 'ghost' ? 'bank' : tag]!,
  tag,
}));
const anchors = new Map();
for (const plan of process.argv.slice(4)) {
  const dir = join(root, plan);
  mkdirSync(dir, { recursive: true });
  const sketch = ['old', 'edge', 'ridge'].includes(plan);
  const study = ['larch', 'orchard', 'witness', 'glass'].includes(plan)
    ? readFileSync(join(dir, 'ring.glb'))
    : undefined;
  await session(
    'paddock',
    async (open) => {
      for (const id of ['north', 'south']) {
        const samples = points.filter((p) => p.id === id);
        if (!samples.length) continue;
        const page = await open();
        page.on('console', (m) => {
          if (m.type() === 'error') console.error(m.text().slice(0, 220));
        });
        if (study) await page.route('**/av/venues/ring.glb', (r) => r.fulfill({ body: study }));
        if (sketch || plan === 'broken')
          await page.route('**/av/venues/ring.glb', (r) => r.fulfill({ body: 'truncated' }));
        const output = await page.evaluate(
          async ({ src, samples, plan }): ReturnType<typeof road> =>
            (await import(src)).road(samples, plan),
          { src: '/dev/av/ring/scene.ts', samples, plan },
        );
        for (const { tag, jpg, kit, ...meta } of output) {
          assert.equal(kit, !sketch && plan !== 'broken', plan);
          if (anchors.has(tag)) assert.deepEqual(anchors.get(tag), meta);
          anchors.set(tag, meta);
          writeFileSync(join(dir, tag + '.jpg'), Buffer.from(jpg, 'base64'));
          writeFileSync(join(dir, tag + '.json'), JSON.stringify({ kit, ...meta }) + '\n');
          console.log(plan, tag, meta.tick, kit);
        }
        await page.close();
      }
    },
    [
      {
        name: 'Eifel alternatives',
        enforce: 'pre',
        load(id) {
          if (
            (sketch || plan === 'larch' || plan === 'orchard') &&
            id.endsWith('/src/renderer/circuit-asphalt.ts')
          )
            return readFileSync(id, 'utf8').replace(
              /concreteMix\(track,\s*resources\)/,
              'vec3(.365,.333,.272)',
            );
          if (plan === 'glass' && id.endsWith('/src/renderer/karussell.ts'))
            return `export * from '/dev/av/ring/glaze.ts'`;
          if (
            ['larch', 'orchard', 'witness', 'glass', 'masked'].includes(plan) &&
            id.endsWith('/src/renderer/circuit-signs.ts')
          )
            return readFileSync(id, 'utf8').replace('of plan.names)', 'of plan.names.slice(0,0))');
          if (plan === 'ridge' && id.endsWith('/src/renderer/circuit-grove.ts'))
            return (
              "import {ridge} from '/dev/av/ring/ridge.ts';\n" +
              readFileSync(id, 'utf8').replace(
                'let grade:',
                'const tree=ridge(track,kind,x,z);if(tree?.hide)return;if(tree){kind=tree.kind;h*=tree.h;tint=tree.tint;}let grade:',
              )
            );
          if (study && id.endsWith('/src/shared/venue-media.json'))
            return JSON.stringify({
              ...JSON.parse(readFileSync(id, 'utf8')),
              ring: {
                path: 'av/venues/ring.glb',
                bytes: study.length,
                sha256: createHash('sha256').update(study).digest('hex'),
              },
            });
        },
      },
    ],
  );
}
