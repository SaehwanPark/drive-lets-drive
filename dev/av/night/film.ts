import { session } from '../cars/browser';
import { film } from '../../duel/film';
import { existsSync, readFileSync, writeFileSync, mkdirSync, renameSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import { gzipSync, gunzipSync } from 'node:zlib';
import { combinations } from './session';
import type { stage } from './stage';
import assert from 'node:assert/strict';

const root = process.argv[2]!,
  slots = process.argv[3]!,
  hud = process.argv[4] === 'on';
const tag = hud ? 'on' : 'off';
const count = Number(process.env.PROBE_FRAMES ?? 1440);
const sha = (b: Buffer) => createHash('sha256').update(b).digest('hex');
await session('night-' + tag, async (open) => {
  for (const j of slots.split('')) {
    const [id, leader] = combinations[Number(j)]!;
    const role = id + '-' + leader;
    const dir = join(root, count === 1440 ? 'ride' : 'preview', role, tag);
    if (existsSync(join(dir, 'done.json'))) continue;
    mkdirSync(dir, { recursive: true });
    const page = await open();
    const work = await page.evaluateHandle(
      async ({ path, id, leader, hud }): ReturnType<typeof stage> =>
        (await import(path)).stage(id, leader, false, 'final', hud, hud),
      { path: '/dev/av/night/stage.ts', id, leader, hud },
    );
    await work.evaluate((g) => g.warm());
    const name = join(dir, 'working.mp4');
    const stream = await film(page, name);
    const hashes: string[] = [];
    let last = 0;
    try {
      for (let i = 0; i < count; i++) {
        const site = await work.evaluate((g) => g.advance(true));
        const image = await stream.take();
        hashes.push(sha(image));
        if (
          !i ||
          (last !== site && [1940, 1966, 1978, 1981, 1990, 2021, 2040].includes(site)) ||
          i === count - 1
        )
          writeFileSync(
            join(dir, i === 0 ? 'start.jpg' : i === count - 1 ? 'end.jpg' : site + '.jpg'),
            image,
          );
        last = site;
        if ((i + 1) % 240 === 0) console.log(role, tag, i + 1, site);
      }
    } finally {
      await stream.finish();
    }
    if (count !== 1440) {
      await work.evaluate((g) => g.close());
      await page.close();
      continue;
    }
    assert.equal(new Set(hashes).size, 1440, 'repeated frame');
    const { trace, frames, lamps, info, backend } = await work.evaluate((g) => g.finish());
    const raw = Buffer.from(JSON.stringify(trace));
    assert(
      gunzipSync(readFileSync(join(root, 'design', 'base', role, 'trace.json.gz'))).equals(raw),
      'trace drift',
    );
    assert.equal(lamps.length, 1440);
    assert.equal(info.path, hud ? '/audio/after-hours.ogg' : '');
    assert.equal(backend, 'WebGPU');
    assert(info.stats.every((s) => s.peak < 1));
    assert(info.stats.slice(6).every((s) => (hud ? s.rms > 0 : s.peak === 0)));
    const sounds: string[] = [];
    for (const channel of [0, 1, 2, 3]) {
      const chunks = [];
      for (let s = 6; s < 30; s += 3)
        chunks.push(
          Buffer.from(
            await work.evaluate((g, { p, s }) => g.extract(p, s * 48000, 144000), {
              p: channel,
              s,
            }),
            'base64',
          ),
        );
      const data = Buffer.concat(chunks);
      assert.equal(data.length, 24 * 48000 * 8);
      sounds.push(sha(data));
      if (channel === 0)
        execFileSync(
          'ffmpeg',
          [
            '-v',
            'error',
            '-y',
            '-f',
            'f32le',
            '-ar',
            '48000',
            '-ac',
            '2',
            '-i',
            'pipe:0',
            '-c:a',
            'pcm_s24le',
            join(dir, 'drive.wav'),
          ],
          { input: data },
        );
    }
    await work.evaluate((g) => g.close());
    await page.close();
    writeFileSync(join(dir, 'frames.json.gz'), gzipSync(JSON.stringify({ lamps, hashes, frames })));
    renameSync(name, join(dir, 'drive.mp4'));
    writeFileSync(
      join(dir, 'done.json'),
      JSON.stringify({
        role,
        hud,
        info,
        backend,
        sounds,
        trace: sha(raw),
        pictures: hashes.length,
      }),
    );
    console.log('sealed', role, tag, hashes.length, sounds.map((s) => s.slice(0, 10)).join('/'));
  }
});
