import { session } from '../cars/browser';
import type { Point } from './grid';
import type { pitSound } from './bus';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync, gzipSync } from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { randomInt, createHash } from 'node:crypto';
const root = process.argv[2]!;
const tape: Point[] = JSON.parse(gunzipSync(readFileSync(join(root, 'clips.json.gz'))).toString());
const start = tape.slice(0, 72);
const pit = tape.filter((p) => p.distances[0]! >= 47).slice(0, 72);
const release = tape.slice(-72);
const frames = [...start, ...pit, ...release];
const first = randomInt(2);
await session('paddock', async (open) => {
  const page = await open();
  for (const plan of ['before', 'arcade', 'gallery'] as const) {
    const { raw, levels, events } = await page.evaluate(
      async ({ src, plan, frames }): ReturnType<typeof pitSound> =>
        (await import(src)).pitSound(frames, plan),
      { src: '/dev/av/gp/bus.ts', frames, plan },
    );
    const dst = join(
      root,
      plan === 'before' ? 'before' : (plan === 'arcade') === !!first ? 'X' : 'Y',
    );
    const input = Buffer.from(raw, 'base64');
    execFileSync(
      'ffmpeg',
      [
        '-v',
        'error',
        '-f',
        'f32le',
        '-ar',
        '48000',
        '-ac',
        '2',
        '-i',
        'pipe:0',
        '-c:a',
        'pcm_f32le',
        '-y',
        dst + '.wav',
      ],
      { input },
    );
    writeFileSync(
      dst + '.json.gz',
      gzipSync(
        JSON.stringify({
          plan,
          events,
          levels,
          sha256: createHash('sha256').update(input).digest('hex'),
        }),
      ),
    );
  }
  await page.close();
});
