import { session } from '../cars/browser';
import { motorFaults } from './requests';
import type { exercise } from './suspend';
import { writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';

import { isCar } from '../../../src/shared/fleet';
const server = motorFaults();
const ids = process.argv.length > 3 ? process.argv.slice(3) : ['r32', 'nsx'];
await session(
  'motor',
  async (open) => {
    const page = await open();
    const results = [];
    for (const id of ids) {
      assert(isCar(id));
      server.offline = true;
      const instrument = await page.evaluateHandle(
        async ({ path, id, stereo }): ReturnType<typeof exercise> =>
          (await import(path)).exercise(id, stereo),
        { path: '/dev/av/motor/suspend.ts', id, stereo: process.argv.length > 3 },
      );
      server.offline = false;
      const report = await instrument.evaluate((exp) => exp.resume());
      results.push({ id, ...report });
      await instrument.dispose();
    }
    const { urls, blocked } = server;
    assert.equal(blocked, ids.length);
    assert.equal(urls.filter((u) => u.includes('attempt=1')).length, ids.length);
    const evidence = { urls, blocked, results };
    writeFileSync(process.argv[2]!, JSON.stringify(evidence, null, 2) + '\n');
    console.log(evidence);
  },
  [server.plugin],
);
