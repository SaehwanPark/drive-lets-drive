import { session } from '../cars/browser';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { randomInt } from 'node:crypto';
import fixtures from './fixtures.json';
import type { stand, Variation } from './bench';
import type { stand as hybridStand } from '../hybrid/ear';
import type { stand as electricStand } from '../electric/ear';

import { isCar, type CarId } from '../../../src/shared/fleet';
const root = process.argv[2]!;
const selection = process.argv.find((s) => s.startsWith('--car='))?.slice(6);
if (selection !== undefined && !isCar(selection)) throw Error('unrecognised car');
const paired = process.argv.includes('--close-only');
const primary = process.argv.includes('--sound-only');
if (primary && (paired || !selection)) throw Error('One car required for a primary supplement');
if (paired && !selection) throw Error('One car required for a matched supplement');
const ids: (CarId | 'pitch')[] = selection ? [selection, 'pitch'] : ['r32', 'nsx', 'pitch'];
mkdirSync(root, { recursive: false });
const random = () => randomInt(1 << 24) / (1 << 24);
// Development A/B only. Never reuse these draws in a held-out ballot.
const alternative = process.argv.find((s) => s.startsWith('--elastic='))?.slice(10);
if (alternative && selection !== 'evo6') throw Error('unexpected pair');
const cases: Variation[] = alternative
  ? JSON.parse(readFileSync(join(alternative, 'variations.json'), 'utf8'))
  : fixtures.map(() => ({
      drift: (random() - 0.5) * 0.028,
      edge: (random() - 0.5) * 0.106,
      delay: random() * 6.28,
      phase: random(),
      lead: 62 + 2 * randomInt(21),
    }));
const records = [...cases.entries()].filter(([k]) => (primary ? k < 10 : !paired || k >= 10));
writeFileSync(
  join(root, 'variations.json'),
  JSON.stringify(paired || primary ? Object.fromEntries(records) : cases),
);
let patch = false;
await session(
  'timbre',
  async (open) => {
    const page = await open();
    if (selection === 'idr' || selection === 'one' || selection === 'evo') {
      const rig =
        selection !== 'idr'
          ? await page.evaluateHandle(
              async ({ path, model }): ReturnType<typeof hybridStand> =>
                (await import(path)).stand(model),
              { path: '/dev/av/hybrid/ear.ts', model: selection },
            )
          : await page.evaluateHandle(
              async (path): ReturnType<typeof electricStand> => (await import(path)).stand(),
              '/dev/av/electric/ear.ts',
            );
      for (const [k, variation] of records)
        for (const id of ids) {
          const raw = await rig.evaluate((b, v) => b.play(v.k, v.variation, v.pitch), {
            k,
            variation,
            pitch: id === 'pitch',
          });
          const sound = Buffer.from(raw, 'base64').subarray(variation.lead * 400 * 8);
          if (sound.length !== 144000 * 8) throw Error('duration');
          writeFileSync(join(root, id + '-' + k + '.pcm'), sound);
        }
      await rig.evaluate((b) => b.close());
      return;
    }
    const booth = await page.evaluateHandle(
      async ({ path, pass }): ReturnType<typeof stand> => (await import(path)).stand(pass),
      { path: '/dev/av/timbre/bench.ts', pass: process.argv.includes('--pass') },
    );
    for (const [k, variation] of records) {
      for (const id of ids) {
        const raw = await booth.evaluate(
          (b, { id, k, variation, selected }) =>
            b.play(id === 'pitch' ? selected : id, k, variation, id === 'pitch'),
          { id, k, variation, selected: selection || 'r32' },
        );
        const sound = Buffer.from(raw, 'base64').subarray(variation.lead * 400 * 8);
        if (sound.length !== 144000 * 8) throw Error('duration');
        writeFileSync(join(root, id + '-' + k + '.pcm'), sound);
      }
    }
    await booth.evaluate((b) => b.close());
    console.log(records.length, ids, await page.evaluate(() => navigator.userAgent));
  },
  alternative
    ? [
        {
          name: 'compare-elastic',
          enforce: 'pre',
          transform(src, id) {
            if (!id.includes('/src/audio/motor/pulse-processor.ts')) return;
            if (!src.includes('import { TwinScroll }')) return;
            patch = true;
            return src.replace(
              "import { TwinScroll } from './twin-scroll'",
              "import { Elastic as TwinScroll } from '/dev/av/four/pressure.ts'",
            );
          },
        },
      ]
    : [],
);
if (alternative && !patch) throw Error('missing alternative processor');
