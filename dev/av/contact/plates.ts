import { session } from '../cars/browser';
import { boards } from '../boards';
import type { stills } from './stills';
import { route } from './input';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const dir = process.argv[2]!;
const root = join(dir, 'images');
mkdirSync(root, { recursive: true });
await session('contacts', async (open) => {
  const page = await open();
  const frames = await page.evaluate(
    async ({ src, data }): ReturnType<typeof stills> => (await import(src)).stills(data),
    { src: '/dev/av/contact/stills.ts', data: route(dir) },
  );
  const records = frames.map(({ photo, ...s }) => {
    writeFileSync(join(root, s.tag + '.jpg'), Buffer.from(photo, 'base64'));
    return s;
  });
  console.log(records);
  writeFileSync(join(root, 'ticks.json'), JSON.stringify(records, null, 2) + '\n');
});
const pair = (a: string, b: string): [string, string] => [
  join(root, a + '.jpg'),
  join(root, b + '.jpg'),
];
await boards(join(dir, 'stages'), [
  { refs: [0, 6], samples: pair('line72', 'line73') },
  { refs: [1, 3], samples: pair('kerb20', 'wall50') },
  { refs: [7, 2], samples: pair('line141', 'kerb96') },
]);
