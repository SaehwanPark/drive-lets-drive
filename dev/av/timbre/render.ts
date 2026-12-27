import { session } from '../cars/browser';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { randomInt } from 'node:crypto';
import fixtures from './fixtures.json';
import type { stand } from './bench';

const root = process.argv[2]!;
mkdirSync(root, { recursive: false });
const random = () => randomInt(1 << 24) / (1 << 24);
const cases = fixtures.map(() => ({
  drift: (random() - 0.5) * 0.028,
  edge: (random() - 0.5) * 0.106,
  delay: random() * 6.28,
  phase: random(),
  lead: 62 + 2 * randomInt(21),
}));
writeFileSync(join(root, 'variations.json'), JSON.stringify(cases));
await session('timbre', async (open) => {
  const page = await open();
  const booth = await page.evaluateHandle(
    async ({ path, pass }): ReturnType<typeof stand> => (await import(path)).stand(pass),
    { path: '/dev/av/timbre/bench.ts', pass: process.argv.includes('--pass') },
  );
  for (const [k, variation] of cases.entries()) {
    for (const id of ['r32', 'nsx', 'pitch'] as const) {
      const raw = await booth.evaluate(
        (b, { id, k, variation }) =>
          b.play(id === 'pitch' ? 'r32' : id, k, variation, id === 'pitch'),
        { id, k, variation },
      );
      const sound = Buffer.from(raw, 'base64').subarray(variation.lead * 400 * 8);
      if (sound.length !== 144000 * 8) throw Error('duration');
      writeFileSync(join(root, id + '-' + k + '.pcm'), sound);
    }
  }
  await booth.evaluate((b) => b.close());
  console.log(cases.length, 'triples', await page.evaluate(() => navigator.userAgent));
});
