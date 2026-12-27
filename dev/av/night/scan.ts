import { session } from '../cars/browser';
import { blankPlates } from '../blind/veil';
import { mkdirSync, writeFileSync, readFileSync, existsSync } from 'node:fs';
import { gzipSync, gunzipSync } from 'node:zlib';
import { join } from 'node:path';
import { combinations } from './session';
import type { stage, Plan } from './stage';
import assert from 'node:assert/strict';

const [folder, phase, slots, ...plans] = process.argv.slice(2) as [
  string,
  string,
  string,
  ...Plan[],
];
const dir = join(folder, phase);
await session('night', async (open) => {
  for (const j of slots.split('')) {
    const [id, leader] = combinations[Number(j)]!;
    for (const plan of plans) {
      const out = join(dir, plan, id + '-' + leader);
      if (existsSync(join(out, 'done.json'))) continue;
      mkdirSync(out, { recursive: true });
      const gl = process.env.NIGHT_GL === '1';
      const page = await open(gl);
      await blankPlates(page);
      await page.reload();
      await page.evaluate(() => {
        const base = document.createElement('base');
        base.href = '/';
        document.head.append(base);
      });
      const work = await page.evaluateHandle(
        async ({ path, id, leader, plan }): ReturnType<typeof stage> =>
          (await import(path)).stage(id, leader, false, plan),
        { path: '/dev/av/night/stage.ts', id, leader, plan },
      );
      await work.evaluate((g) => g.scan());
      const { trace, frames, info, pictures, backend, plates } = await work.evaluate((g) =>
        g.finish(),
      );
      assert(plates >= 2, 'plates ' + plates);
      assert.equal(backend, gl ? 'WebGPU→WebGL2' : 'WebGPU');
      const baseline = join(folder, 'design', 'base', id + '-' + leader, 'trace.json.gz');
      const bytes = Buffer.from(JSON.stringify(trace));
      if (existsSync(baseline))
        assert(gunzipSync(readFileSync(baseline)).equals(bytes), 'different inputs');
      writeFileSync(join(out, 'trace.json.gz'), gzipSync(bytes));
      writeFileSync(join(out, 'frames.json.gz'), gzipSync(JSON.stringify(frames)));
      for (const [k, jpg] of Object.entries(pictures))
        writeFileSync(join(out, k + '.jpg'), Buffer.from(jpg, 'base64'));
      const audio = [];
      for (let s = 0; s < 30; s += 3)
        audio.push(
          Buffer.from(await work.evaluate((g, n) => g.extract(1, n * 48000, 144000), s), 'base64'),
        );
      writeFileSync(join(out, 'ride.pcm'), Buffer.concat(audio));
      writeFileSync(join(out, 'done.json'), JSON.stringify({ info, backend, plates }));
      console.log(
        plan,
        id,
        leader,
        frames.length,
        plates,
        info.stats.map((s) => s.peak.toFixed(3)).join('/'),
      );
      await work.evaluate((g) => g.close());
      await page.close();
    }
  }
});
