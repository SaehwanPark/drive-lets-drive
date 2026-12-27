import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { session } from '../cars/browser';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import assert from 'node:assert/strict';
import type { streetView } from './scene';
import type { Still } from './fare';
const root = process.argv[2]!;
const take: Record<string, Still> = Object.assign(
  {},
  ...['fare', 'corner', 'pole', 'rails'].map((key) =>
    JSON.parse(gunzipSync(readFileSync(join(root, key + '.json.gz'))).toString()),
  ),
);
const shots = process.argv[3]!.split(',').map((tag) => ({ tag, frame: take[tag.split('-')[0]!]! }));
const anchor = new Map();
for (const plan of process.argv.slice(4)) {
  const dir = join(root, plan);
  mkdirSync(dir, { recursive: true });
  const draft = ['gaslight', 'gallery'].includes(plan)
    ? readFileSync(join(dir, 'market.glb'))
    : undefined;
  const missing = ['stool', 'display', 'old', 'broken'].includes(plan);
  await session(
    'paddock',
    async (open) => {
      const p = await open();
      p.on('console', (m) => {
        if (m.type() === 'error') console.error(m.text().slice(0, 256));
      });
      if (draft || missing)
        await p.route('**/av/venues/market.glb', (r) => r.fulfill({ body: draft ?? 'truncated' }));
      const output = await p.evaluate(
        async ({ src, shots, plan }): ReturnType<typeof streetView> =>
          (await import(src)).streetView(shots, plan),
        { src: '/dev/av/curb/scene.ts', shots, plan },
      );
      for (const { tag, jpg, kit, meta } of output) {
        assert.equal(kit, !missing);
        if (anchor.has(tag)) assert.deepEqual(anchor.get(tag), meta.eye);
        anchor.set(tag, meta.eye);
        writeFileSync(join(dir, tag + '.jpg'), Buffer.from(jpg, 'base64'));
        writeFileSync(join(dir, tag + '.json'), JSON.stringify({ kit, ...meta }) + '\n');
        console.log(plan, tag, meta.tick, kit);
      }
      await p.close();
    },
    [
      {
        name: 'section',
        enforce: 'pre',
        load(id) {
          if (draft && id.endsWith('/src/shared/venue-media.json'))
            return JSON.stringify({
              ...JSON.parse(readFileSync(id, 'utf8')),
              market: {
                path: 'av/venues/market.glb',
                bytes: draft.length,
                sha256: createHash('sha256').update(draft).digest('hex'),
              },
            });
          const file = id.split('/').at(-1)!;
          if (
            id.includes('/src/renderer/') &&
            [
              'shop-glass.ts',
              'traffic-signals.ts',
              'curb-marker.ts',
              'traffic-coachwork.ts',
              'plaza.ts',
              'embedded-track.ts',
              'waiting-passenger.ts',
            ].includes(file)
          ) {
            const prev = () =>
              execFileSync('git', ['show', '6fe14597:src/renderer/' + file], { encoding: 'utf8' });
            if (plan === 'ribbon') {
              if (file === 'shop-glass.ts')
                return prev()
                  .replace('gaze.mul(0.69)', 'gaze.mul(1.19)')
                  .replace(
                    'const ground =',
                    `const band=fract(y.mul(2.3)).sub(.5).abs();
             const burn=smoothstep(.029,.066,band).oneMinus().mul(smoothstep(.32,1.04,y)).mul(smoothstep(1.98,2.41,y).oneMinus());
             const ground =`,
                  )
                  .replace('night.mul(0.39)', 'night.mul(.88)')
                  .replace(
                    'drawn.mul(-0.83).add(1)));',
                    'drawn.mul(-.68).add(1))).add(vec3(.14,.305,.38).mul(night).mul(burn).mul(pane));',
                  );
              if (file === 'waiting-passenger.ts')
                return readFileSync(id, 'utf8')
                  .replace(/0xffdfa1/, '0xb9e0ff')
                  .replace(
                    /0\.02 \* night, 0\.011 \* night, 0\.004 \* night/,
                    '0.032*night,.062*night,.079*night',
                  );
              if (file === 'curb-marker.ts') return prev();
            }
            if (
              ['gaslight', 'gallery', 'old', 'stool', 'display', 'bare'].includes(plan) &&
              !(
                (plan === 'stool' && file === 'waiting-passenger.ts') ||
                (plan === 'display' && file === 'shop-glass.ts')
              )
            )
              return prev();
            if (plan === 'stool' && file === 'waiting-passenger.ts')
              return prev().replace(
                '0.02 * night, 0.011 * night, 0.004 * night',
                '0.18*night,.087*night,.016*night',
              );
            if (plan === 'display' && file === 'shop-glass.ts')
              return prev()
                .replace('gaze.mul(0.69)', 'gaze.mul(1.86)')
                .replace('night.mul(0.39)', 'night.mul(.94)')
                .replace('night.mul(-0.87)', 'night.mul(-.61)')
                .replace('drawn.mul(-0.83)', 'drawn.mul(-.13)')
                .replace('cabinet.mul(0.176)', 'cabinet.mul(.488)');
          }
        },
      },
    ],
  );
}
