import { session } from '../cars/browser';
import { motorFaults } from './requests';
import type { exercise } from './suspend';
import { writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';

const server = motorFaults();
await session(
  'motor',
  async (open) => {
    const page = await open();
    const results = [];
    for (const id of ['r32', 'nsx'] as const) {
      server.offline = true;
      const instrument = await page.evaluateHandle(
        async ({ path, id }): ReturnType<typeof exercise> => (await import(path)).exercise(id),
        { path: '/dev/av/motor/suspend.ts', id },
      );
      server.offline = false;
      const report = await instrument.evaluate((exp) => exp.resume());
      results.push({ id, ...report });
      await instrument.dispose();
    }
    const { urls, blocked } = server;
    assert.equal(blocked, 2);
    assert.equal(urls.filter((u) => u.includes('attempt=1')).length, 2);
    const evidence = { urls, blocked, results };
    writeFileSync(process.argv[2]!, JSON.stringify(evidence, null, 2) + '\n');
    console.log(evidence);
  },
  [server.plugin],
);
