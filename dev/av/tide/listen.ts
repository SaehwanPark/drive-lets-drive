import { session } from '../cars/browser';

import type { crossingMix } from './bus';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync, gzipSync } from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { randomInt, createHash } from 'node:crypto';
const root = process.argv[2]!;

import type { Point } from './route';
const tape = (key: string): Point[] =>
  JSON.parse(gunzipSync(readFileSync(join(root, key + '.json.gz'))).toString()).path;
const yard = tape('yard');
const frames = [
  ...tape('arch'),
  ...tape('merge').slice(100),
  ...yard.slice(144, 259),
  ...yard.slice(350, 396),
  ...yard.slice(464, 500),
];
const first = randomInt(2);

for (const plan of ['before', 'stone', 'steel'] as const) {
  await session('paddock', async (open) => {
    const page = await open();
    const { raw, levels, events } = await page.evaluate(
      async ({ src, plan, frames }): ReturnType<typeof crossingMix> =>
        (await import(src)).crossingMix(frames, plan),
      { src: '/dev/av/tide/bus.ts', frames, plan },
    );
    const dst = join(
      root,
      plan === 'before' ? 'before' : (plan === 'stone') === !!first ? 'X' : 'Y',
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
    await page.close();
  });
}
