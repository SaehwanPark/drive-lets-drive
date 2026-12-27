import { session } from '../cars/browser';
import { route } from './input';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import type { take } from './take';
const dir = process.argv[2]!;
await session('contacts', async (open) => {
  const page = await open();
  page.on('console', (m) => {
    if (m.type() === 'error') console.error(m.text().slice(0, 170));
  });
  const { master, meters, ...rest } = await page.evaluate(
    async ({ src, data }): ReturnType<typeof take> => (await import(src)).take(data),
    { src: '/dev/av/contact/take.ts', data: route(dir) },
  );
  writeFileSync(join(dir, 'contest.f32'), Buffer.from(master, 'base64'));
  writeFileSync(join(dir, 'meter.json.gz'), gzipSync(JSON.stringify(meters)));
  writeFileSync(join(dir, 'events.json'), JSON.stringify(rest, null, 2) + '\n');
  console.log(rest);
});
