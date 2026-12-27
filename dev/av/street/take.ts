import { session } from '../cars/browser';
import type { drive } from './drive';
import type { VehicleId } from '../../../src/shared/types';
import { VEHICLE_PRESET_ORDER } from '../../../src/shared/presets';
import { join } from 'node:path';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { gzipSync, gunzipSync } from 'node:zlib';
import { strict as assert } from 'node:assert';

const [folder, stage, ...cars] = process.argv.slice(2);
assert(folder && (stage === 'before' || stage === 'after'));
const old = stage === 'before';
await session('street', async (open) => {
  const page = await open();
  for (const name of cars) {
    const id = VEHICLE_PRESET_ORDER.find((x) => x === name);
    assert(id);
    const dir = join(folder, id, 'audio', stage);
    mkdirSync(dir, { recursive: true });
    for (const tuned of [false, true]) {
      const take = tuned ? 'tuned' : 'stock';
      const { raw, ...physics } = await page.evaluate(
        async ({
          src,
          id,
          tuned,
          old,
        }: {
          src: string;
          id: VehicleId;
          tuned: boolean;
          old: boolean;
        }): ReturnType<typeof drive> => (await import(src)).drive(id, tuned, old),
        { src: '/dev/av/street/drive.ts', id, tuned, old },
      );
      const trace = take + '.json.gz',
        file = take + '.pcm';
      const data = Buffer.from(raw, 'base64');
      if (!old) {
        const base = join(dir, '../before');
        assert.deepEqual(
          physics,
          JSON.parse(gunzipSync(readFileSync(join(base, trace))).toString()),
        );
        assert(!data.equals(readFileSync(join(base, file))));
      }
      assert(data.length === 384000 * 8 && physics.trace.length === 960);
      writeFileSync(join(dir, trace), gzipSync(JSON.stringify(physics)));
      writeFileSync(join(dir, file), data);
      console.log(id, stage, take, physics.shifts, physics.trace.at(-1)?.[4]);
    }
  }
});
