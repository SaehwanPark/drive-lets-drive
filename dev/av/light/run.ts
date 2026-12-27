import { session } from '../cars/browser';
import type { city, hill, Plan } from './scene';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';

const dir = process.argv[2]!;
assert(dir);
for (const label of process.argv.slice(3)) {
  const plan = label as Plan;
  const root = join(dir, plan);
  mkdirSync(root, { recursive: true });
  await session(
    'illumination',
    async (open) => {
      for (const place of ['city', 'hill'] as const) {
        if (process.env.LIGHT_SCENE && process.env.LIGHT_SCENE !== place) continue;
        const page = await open();
        page.on('console', (m) => {
          if (m.type() === 'error') console.error(m.text().slice(0, 400));
        });
        const data = await page.evaluate(
          async ({ src, place, plan }) => {
            const module = (await import(src)) as { city: typeof city; hill: typeof hill };
            if (place === 'city') return { logs: {}, photos: { city: await module.city(plan) } };
            return module.hill(plan);
          },
          { src: '/dev/av/light/scene.ts', place, plan },
        );
        if (place === 'hill')
          writeFileSync(join(root, 'light.json'), JSON.stringify(data.logs, null, 2) + '\n');
        for (const [tag, image] of Object.entries(data.photos)) {
          writeFileSync(join(root, tag + '.jpg'), Buffer.from(image, 'base64'));
        }
        console.log(plan, place, Object.keys(data.photos));
        await page.close();
      }
    },
    [
      {
        name: 'lighting-proposals',
        enforce: 'pre',
        load(id) {
          if (plan === 'film' && id.endsWith('/src/renderer/surface-light.ts'))
            return "export * from '/dev/av/light/density.ts'";
          if (id.endsWith('/src/renderer/cabin-light.ts')) {
            if (plan === 'facet') return "export * from '/dev/av/light/ledge.ts'";
            if (plan === 'cluster') return "export * from '/dev/av/light/cluster.ts'";
          }
        },
      },
    ],
  );
}
