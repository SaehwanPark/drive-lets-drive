import { session } from '../cars/browser';
import type { Spot } from './drive';
import type { slabs } from './bus';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync, gzipSync } from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { randomInt, createHash } from 'node:crypto';
const root = process.argv[2]!;
const tape: Spot[] = JSON.parse(gunzipSync(readFileSync(join(root, 'clips.json.gz'))).toString());
const frames = tape;
const first = randomInt(2);

for (const plan of ['before', 'box', 'axles'] as const) {
  await session(
    'paddock',
    async (open) => {
      const page = await open();
      const { raw, levels, events } = await page.evaluate(
        async ({ src, plan, frames }): ReturnType<typeof slabs> =>
          (await import(src)).slabs(frames, plan),
        { src: '/dev/av/ring/bus.ts', frames, plan },
      );
      const dst = join(
        root,
        plan === 'before' ? 'before' : (plan === 'box') === !!first ? 'X' : 'Y',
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
    },
    [
      {
        name: 'cabin',
        enforce: 'pre',
        load(id) {
          if (plan === 'box' && id.endsWith('/src/audio/drive-sound.ts'))
            return readFileSync(id, 'utf8').replace(
              "import { SlabJoints } from './slab-joints';",
              "import { Chamber as SlabJoints } from '/dev/av/ring/box.ts';",
            );
        },
      },
    ],
  );
}
