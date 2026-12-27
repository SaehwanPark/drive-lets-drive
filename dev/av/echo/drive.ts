import { session } from '../cars/browser';
import type { roll } from './roll';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync, gzipSync } from 'node:zlib';
import assert from 'node:assert/strict';
const woods = process.argv.includes('--woods');
const dir = join(process.argv[2]!, woods ? 'woods' : 'drive');
await session('echo', async (open) => {
  for (const up of [false, true]) {
    const d = up ? 'up' : 'down';
    const output = join(dir, d);
    mkdirSync(output, { recursive: true });
    const page = await open();
    const scene = await page.evaluateHandle(
      async ({ path, up, woods }): ReturnType<typeof roll> => (await import(path)).roll(up, woods),
      { path: '/dev/av/echo/roll.ts', up, woods },
    );
    const { stills, trace, ...info } = await scene.evaluate((f) => f.info);
    const expected = JSON.parse(
      gunzipSync(readFileSync('docs/data/av/68a/journey/' + d + '/running.json.gz')).toString(),
    ).trace;
    assert.equal(trace.length, expected.length);
    for (const [i, row] of trace.entries()) assert.deepEqual(row, expected[i], 'tick ' + i);
    console.log(d, trace.length, info.events.length);
    writeFileSync(join(output, 'run.json.gz'), gzipSync(JSON.stringify(info)));
    for (const [key, jpg] of Object.entries(stills))
      writeFileSync(join(output, key + '.jpg'), Buffer.from(jpg, 'base64'));
    for (const [pair, name] of (woods
      ? ['twin', 'mean', 'twin-tone', 'mean-tone']
      : ['mirror', 'granite', 'mirror-tone', 'granite-tone']
    ).entries()) {
      const chunks: Buffer[] = [];
      for (let from = 0; from < info.size; from += 48000 * 4)
        chunks.push(
          Buffer.from(
            await scene.evaluate((f, p) => f.chunk(p.pair, p.from), { pair, from }),
            'base64',
          ),
        );
      const raw = Buffer.concat(chunks);
      assert.equal(raw.length, info.size * 8);
      writeFileSync(join(output, name + '.pcm'), raw);
    }
    await page.close();
  }
});
