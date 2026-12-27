import { session } from '../cars/browser';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import type { stand } from './ear';
import assert from 'node:assert/strict';

const [, , root, model] = process.argv;
assert(root && (model === 'one' || model === 'evo'));
const folder = join(root, 'diagnose');
mkdirSync(folder, { recursive: true });
await session('interruption', async (open) => {
  const page = await open();
  const data = await page.evaluate(
    async ({ model, path }) => {
      const booth: Awaited<ReturnType<typeof stand>> = await (await import(path)).stand(model);
      try {
        return await booth.play(
          3,
          { lead: 180, drift: -0.008, phase: 0.32, delay: 2.41, edge: 0.01 },
          false,
          true,
        );
      } finally {
        booth.close();
      }
    },
    { model, path: '/dev/av/hybrid/ear.ts' },
  );
  const buf = Buffer.from(data, 'base64');
  const wave = new Float32Array(buf.buffer, buf.byteOffset, buf.length / 4);
  function level(a: number, b: number) {
    const x = wave.subarray(Math.round(a * 96000), Math.round(b * 96000));
    return Math.sqrt(x.reduce((s, v) => s + v * v, 0) / x.length);
  }
  const levels = [level(0.18, 0.36), level(0.92, 1.08), level(1.36, 1.5)];
  assert(levels[0]! > 0.005 && levels[1]! < 1e-6 && levels[2]! > 0.005);
  console.log(levels);
  writeFileSync(join(folder, 'signal.pcm'), buf, { flag: 'wx' });
  writeFileSync(join(folder, 'drop.json'), JSON.stringify(levels));
  await page.close();
});
