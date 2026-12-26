import { session } from '../cars/browser';
import { motorFaults } from '../motor/requests';
import type { ride } from './live';
import assert from 'node:assert/strict';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const root = process.argv[2]!;
const fault = motorFaults();
await session(
  'six',
  async (open) => {
    for (const offline of [false, true]) {
      const folder = join(root, 'final', offline ? 'native' : 'fitted');
      mkdirSync(folder, { recursive: true });
      fault.offline = offline;
      const page = await open();
      for (const id of ['r32', 'nsx'] as const) {
        const { raw, trace, shifts } = await page.evaluate(
          async ({ src, id, offline }): ReturnType<typeof ride> =>
            (await import(src)).ride(id, offline),
          { src: '/dev/av/six/live.ts', id, offline },
        );
        const ref = JSON.parse(readFileSync(join(root, 'base', id + '.json'), 'utf8'));
        assert.deepEqual(shifts, ref.shifts);
        assert.deepEqual(trace, ref.trace);
        writeFileSync(join(folder, id + '.pcm'), Buffer.from(raw, 'base64'));
        console.log(id, offline, shifts, trace.length);
      }
      await page.close();
    }
    assert.equal(fault.blocked, 2);
    writeFileSync(
      join(root, 'final', 'requests.json'),
      JSON.stringify({ blocked: fault.blocked, urls: fault.urls }),
    );
  },
  [fault.plugin],
);
