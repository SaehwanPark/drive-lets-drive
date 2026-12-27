import { session } from '../cars/browser';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import type { equalSpeed } from './brake';
const dir = process.argv[2]!;
const rear = process.argv.includes('--manthey');
const ids = rear
  ? (['gt2', 'gt3'] as const)
  : process.argv.includes('--natural')
    ? (['ae86', 'evo6', 'gc8'] as const)
    : (['evo6', 'ae86', 'gc8'] as const);
mkdirSync(join(dir, 'rpm'), { recursive: true });
await session('equal-rpm', async (open) => {
  for (const rpm of rear ? [4000, 7000] : [4000])
    for (const id of ids) {
      const out = join(dir, 'rpm', rear ? String(rpm) : '');
      mkdirSync(out, { recursive: true });
      const p = await open();
      const { raw, shifts, trace, ...data } = await p.evaluate(
        async ({ id, path, rpm }): ReturnType<typeof equalSpeed> =>
          (await import(path)).equalSpeed(id, rpm),
        { id, rpm, path: '/dev/av/four/brake.ts' },
      );
      const ref = JSON.parse(readFileSync(join(dir, 'base', id + '.json'), 'utf8'));
      assert.deepEqual(shifts, ref.shifts);
      assert.deepEqual(trace, ref.trace);
      assert.equal(data.pressures.length, 480);
      const bytes = Buffer.from(raw, 'base64');
      assert.equal(bytes.length, 384000 * 8);
      writeFileSync(join(out, id + '.pcm'), bytes);
      writeFileSync(join(out, id + '.json'), JSON.stringify(data) + '\n');
      console.log(
        id,
        data.induction,
        data.worklet,
        data.pressures[120],
        data.pressures[126],
        data.pressures[158],
      );
      await p.close();
    }
});
