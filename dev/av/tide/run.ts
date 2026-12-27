import { session } from '../cars/browser';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import type { Frame } from './route';
import type { riverView } from './scene';
const root = process.argv[2]!;
const take: Record<string, Frame> = Object.assign(
  {},
  ...['arch', 'merge', 'bank', 'yard'].map(
    (k) => JSON.parse(gunzipSync(readFileSync(join(root, k + '.json.gz'))).toString()).frames,
  ),
);
const shots = process.argv[3]!.split(',').map((tag) => ({ tag, frame: take[tag.split('-')[0]!]! }));
const anchor = new Map();
for (const plan of process.argv.slice(4)) {
  const dir = join(root, plan);
  mkdirSync(dir, { recursive: true });
  const draft = ['canopy', 'bow'].includes(plan) ? readFileSync(join(dir, 'river.glb')) : undefined;
  const missing = ['old', 'shade', 'stripe', 'broken'].includes(plan);
  await session(
    'paddock',
    async (open) => {
      for (const yard of [false, true]) {
        const each = shots.filter((s) => !s.frame.street === yard);
        if (!each.length) continue;
        const p = await open();
        p.on('console', (m) => {
          if (m.type() === 'error') console.error(m.text().slice(0, 260));
        });
        if (draft || missing)
          await p.route('**/av/venues/river.glb', (r) => r.fulfill({ body: draft ?? 'truncated' }));
        const rows = await p.evaluate(
          async ({ src, shots, yard, plan }): ReturnType<typeof riverView> =>
            (await import(src)).riverView(shots, yard, plan),
          { src: '/dev/av/tide/scene.ts', shots: each, yard, plan },
        );
        for (const { tag, meta, jpg, kit } of rows) {
          assert.equal(kit, !missing, plan + ' ' + tag);
          if (anchor.has(tag)) assert.deepEqual(anchor.get(tag), meta.eye);
          anchor.set(tag, meta.eye);
          writeFileSync(join(dir, tag + '.jpg'), Buffer.from(jpg, 'base64'));
          writeFileSync(join(dir, tag + '.json'), JSON.stringify({ ...meta, kit }) + '\n');
          console.log(plan, tag, meta.tick, kit);
        }
        await p.close();
      }
    },
    [
      {
        name: 'girder',
        enforce: 'pre',
        load(id) {
          const file = id.split('/').at(-1)!;
          if (
            missing &&
            plan !== 'broken' &&
            id.includes('/src/renderer/') &&
            [
              'renderer-controller.ts',
              'scene-builder.ts',
              'city-overlays.ts',
              'riverfront.ts',
              'body-reflection.ts',
              'city-skyline.ts',
            ].includes(file)
          )
            return execFileSync('git', ['show', '382fa398:src/renderer/' + file], {
              encoding: 'utf8',
            });
          if (draft && id.endsWith('/src/shared/venue-media.json'))
            return JSON.stringify({
              ...JSON.parse(readFileSync(id, 'utf8')),
              river: {
                path: 'av/venues/river.glb',
                bytes: draft.length,
                sha256: createHash('sha256').update(draft).digest('hex'),
              },
            });
        },
      },
    ],
  );
}
