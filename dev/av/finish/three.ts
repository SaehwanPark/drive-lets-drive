// Independent three-car control. Identical pose, grey paint, unmarked
// plates, 5 mm/px and lighting. No body, camera or pose metadata is sent.
import { session } from '../cars/browser';
import type { studio } from '../cars/studio';
import { modelFor } from '../../../src/shared/vehicle-media';
import { mkdirSync, writeFileSync } from 'node:fs';
import { randomInt, randomBytes } from 'node:crypto';
import assert from 'node:assert/strict';

const root = process.argv[2];
assert(root);
mkdirSync(root, { recursive: true });
const draws = [
  ...[-1, 1].map((s) => [90 * s, randomInt(120, 570) / 1000]),
  ...[-1, 1].map((s) => [(s * randomInt(4430, 4571)) / 100, 0.08]),
  ...[-1, 1].map((s) => [(s * randomInt(5, 20)) / 1000, randomInt(20, 151) / 1000]),
] as [number, number][];
const key: Record<string, unknown> = {};
const trio = process.argv.includes('--sedans')
  ? (['gc8', 'awd_rally', 'evo6'] as const)
  : (['r32', 'nsx', 'fr_coupe'] as const);
await session('coupe-family', async (open) => {
  for (const id of trio) {
    const model = modelFor(id);
    const p = await open();
    const l = await p.evaluateHandle(
      async ({ src, id, file }): ReturnType<typeof studio> =>
        (await import(src)).studio(id, file, false),
      { src: '/dev/av/cars/studio.ts', id, file: model ? '/' + model.shell.path : '' },
    );
    for (const [i, angle] of draws.entries()) {
      const token = randomBytes(12).toString('hex');
      const photo = await l.evaluate(
        async (g, { i, angle }) => {
          const view = i < 2 ? 'side' : i < 4 ? 'back' : 'brake';
          const cv = document.createElement('canvas');
          cv.width = 1200;
          cv.height = 600;
          const ctx = cv.getContext('2d')!;
          const frames: ImageData[] = [];
          for (const silhouette of [false, true]) {
            const obj = new Image();
            obj.src = 'data:image/png;base64,' + (await g.draw(view, angle, false, silhouette));
            await obj.decode();
            ctx.drawImage(obj, 0, 0);
            frames.push(ctx.getImageData(0, 0, cv.width, cv.height));
          }
          const raw = frames[0]!,
            mask = frames[1]!.data;
          for (let j = 0; j < mask.length; j += 4) {
            const c =
              mask[j]! < 128
                ? Math.min(
                    254,
                    Math.round(
                      raw.data[j]! * 0.299 + raw.data[j + 1]! * 0.587 + raw.data[j + 2]! * 0.114,
                    ),
                  )
                : 255;
            raw.data[j] = raw.data[j + 1] = raw.data[j + 2] = c;
            raw.data[j + 3] = 255;
          }
          ctx.putImageData(raw, 0, 0);
          return cv.toDataURL().split(',')[1]!;
        },
        { i, angle },
      );
      writeFileSync(root + '/' + token + '.png', Buffer.from(photo, 'base64'));
      key[token] = { id, angle, i };
    }
    await l.evaluate((g) => g.dispose());
    await p.close();
  }
});
writeFileSync(root + '/key.json', JSON.stringify(key, null, 2) + '\n');
