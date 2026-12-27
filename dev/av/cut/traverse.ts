import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import assert from 'node:assert/strict';
import { session } from '../cars/browser';
import type { traverse } from './move';
await session('bend-drive', async (open) => {
  for (const up of [false, true]) {
    const dir = join(process.argv[2]!, 'journey', up ? 'up' : 'down');
    mkdirSync(dir, { recursive: true });
    let source;
    for (const fitted of [false, true]) {
      const page = await open();
      if (!fitted) await page.route('**/av/haruna/*.glb', (r) => r.fulfill({ status: 404 }));
      const {
        trace,
        frames,
        stills,
        fitted: actual,
      } = await page.evaluate(
        async ({ path, up }): ReturnType<typeof traverse> => (await import(path)).traverse(up),
        { path: '/dev/av/cut/move.ts', up },
      );
      assert.equal(fitted, actual);
      console.log(
        up,
        fitted,
        trace.length,
        frames.length,
        Math.max(...trace.map((t) => t[14]!)),
        Math.min(...trace.map((t) => t[13]!)),
      );
      assert.equal(Math.max(...trace.map((t) => t[14]!)), 0);
      assert.equal(Math.min(...trace.map((t) => t[13]!)), 4);
      if (!source) source = { trace, frames };
      else assert.deepEqual({ trace, frames }, source);
      const name = fitted ? 'running' : 'fallback';
      writeFileSync(
        join(dir, name + '.json.gz'),
        gzipSync(JSON.stringify({ trace, frames }), { level: 9 }),
      );
      for (const [k, data] of Object.entries(stills))
        writeFileSync(join(dir, name + '-' + k + '.jpg'), Buffer.from(data, 'base64'));
      await page.close();
    }
  }
});
