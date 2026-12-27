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
          if (
            draft &&
            id.includes('/src/renderer/') &&
            [
              'renderer-controller.ts',
              'scene-builder.ts',
              'training-yard.ts',
              'river-kit.ts',
              'riverfront.ts',
              'city-skyline.ts',
            ].includes(file)
          )
            return execFileSync('git', ['show', 'f6923f01:src/renderer/' + file], {
              encoding: 'utf8',
            });
          if (plan === 'opal' && id.includes('/src/renderer/')) {
            const source = () => readFileSync(id, 'utf8');
            if (file === 'river-kit.ts')
              return source()
                .replace('0xffac57', '0x3ca4fc')
                .replace('0xffbe6d', '0x64cbff')
                .replace('0x254659', '0x185771')
                .replace(/0?\.236\s*\*\s*night/, '0.84 * night')
                .replace(/night\s*\*\s*0?\.259/, 'night*.411')
                .replace('11.13, 7.08', '6.52, 5.21');
            if (file === 'training-yard.ts')
              return source()
                .replace('#939596', '#80a0b2')
                .replace('#505353', '#355971')
                .replace('0xffb62d', '0x32e4ee')
                .replace('0xffb648', '0x29deee')
                .replace('i % 5 === 1', 'i % 3 === 1')
                .replace('0xe9ece6', '0xffbf49');
            if (file === 'renderer-controller.ts') return source().replace('1180', '875');
          }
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
