import { session } from '../cars/browser';
import { motorFaults } from '../motor/requests';
import type { arm } from './arm';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
const dir = join(process.argv[2]!, 'recovery');
const fault = motorFaults();
await session(
  'echo',
  async (open) => {
    for (const up of [false, true]) {
      fault.offline = true;
      const dest = join(dir, up ? 'up' : 'down');
      mkdirSync(dest, { recursive: true });
      const page = await open();
      await page.mouse.click(40, 40);
      const scene = await page.evaluateHandle(
        async ({ path, up }): ReturnType<typeof arm> => (await import(path)).arm(up),
        { path: '/dev/av/echo/arm.ts', up },
      );
      const audio = await scene.evaluateHandle((f) => f.live());
      const results = [];
      for (const [phase, index] of [
        ['missing', 8],
        ['blocked', 0],
        ['retry', 1],
        ['return', 9],
        ['quiet', 8],
        ['solo', 8],
        ['pause', 8],
        ['resume', 7],
        ['fault', 10],
        ['restore', 10],
        ['fold', 2],
        ['restart', 8],
      ] as const) {
        const { jpg, ...meta } = await scene.evaluate((f, j) => f.setup(j), index);
        if (phase === 'retry') fault.offline = false;
        const data = await audio.evaluate((a, p) => a.check(p), phase);
        results.push({ ...meta, ...data });
        if (['missing', 'retry', 'return', 'fault', 'restore', 'restart'].includes(phase))
          writeFileSync(join(dest, phase + '.jpg'), Buffer.from(jpg, 'base64'));
        console.log(up, phase, data.weight, data.voices);
      }
      assert.equal(await audio.evaluate((a) => a.close()), 'closed');
      writeFileSync(join(dest, 'live.json'), JSON.stringify(results));
      await scene.evaluate((f) => f.close());
      await page.close();
    }
    assert.equal(fault.blocked, 2);
    assert.equal(fault.urls.filter((s) => s.includes('attempt=1')).length, 2);
    writeFileSync(
      join(dir, 'network.json'),
      JSON.stringify({ blocked: fault.blocked, urls: fault.urls }),
    );
  },
  [fault.plugin],
);
