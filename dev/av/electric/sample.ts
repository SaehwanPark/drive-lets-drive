import { session } from '../cars/browser';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { join } from 'node:path';
import type { render } from './booth';
import assert from 'node:assert/strict';

const root = process.argv[2]!,
  name = process.argv[3]!;
const original = JSON.parse(gunzipSync(readFileSync(join(root, 'chrome.json.gz'))).toString());
const folder = join(root, name);
mkdirSync(folder, { recursive: true });
await session('battery', async (open) => {
  const page = await open();
  const result = await page.evaluate(
    async (src): ReturnType<typeof render> => (await import(src)).render(),
    '/dev/av/electric/booth.ts',
  );
  assert.equal(result.trace.length, 1920);
  for (const [index, row] of result.trace.entries()) assert.deepEqual(row, original[index]);
  console.log('energy equal', result.trace.length);
  for (const mode of ['drive', 'left', 'right'] as const) {
    const x = Buffer.from(result[mode], 'base64');
    const signal = new Float32Array(x.buffer, x.byteOffset, x.length / 4);
    assert.equal(signal.length, 1920 * 800);
    const peak = signal.reduce((p, v) => Math.max(p, Math.abs(v)), 0);
    console.log(name, mode, peak);
    assert(peak > 0 && peak < 1);
    writeFileSync(join(folder, mode + '.pcm'), x, { flag: 'wx' });
  }
  writeFileSync(join(folder, 'positions.json'), JSON.stringify(result.points));
  await page.close();
});
