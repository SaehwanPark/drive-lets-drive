import { session } from '../cars/browser';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { join } from 'node:path';
import type { study, Type } from './lab';
const root = process.argv[2]!,
  dest = join(root, process.argv[3]!);
mkdirSync(dest, { recursive: true });
const trace = JSON.parse(gunzipSync(readFileSync(join(root, 'power/power.json.gz'))).toString());
await session('combustion', async (open) => {
  const page = await open();
  for (const key of process.argv.slice(4) as Type[]) {
    const data = await page.evaluate(
      async ({ trace, key, path }): ReturnType<typeof study> =>
        (await import(path)).study(trace, key),
      { trace, key, path: '/dev/av/hybrid/lab.ts' },
    );
    writeFileSync(join(dest, key + '.pcm'), Buffer.from(data.stereoPcm, 'base64'), { flag: 'wx' });
    writeFileSync(join(dest, key + '-stems.pcm'), Buffer.from(data.stems, 'base64'), {
      flag: 'wx',
    });
  }
  await page.close();
});
