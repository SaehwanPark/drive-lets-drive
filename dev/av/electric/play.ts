import { session } from '../cars/browser';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { join } from 'node:path';
import type { study } from './lab';
const detail = process.argv.includes('--detail');
const root = process.argv[2]!,
  dest = join(root, detail ? 'detail' : 'instrument');
mkdirSync(dest, { recursive: true });
const trace = JSON.parse(gunzipSync(readFileSync(join(root, 'chrome.json.gz'))).toString());
await session('winding', async (open) => {
  const page = await open();
  for (const key of detail
    ? (['slots', 'aperture'] as const)
    : (['winding', 'resonance'] as const)) {
    const data = await page.evaluate(
      async ({ trace, key, path }): ReturnType<typeof study> =>
        (await import(path)).study(trace, key),
      { trace, key, path: '/dev/av/electric/lab.ts' },
    );
    writeFileSync(join(dest, key + '.pcm'), Buffer.from(data, 'base64'));
  }
});
