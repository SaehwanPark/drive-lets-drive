import { session } from '../cars/browser';
import type { bench, Rig } from './bench';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';

const root = process.argv[2]!,
  stage = process.argv[3]!;
const choices = process.argv.slice(4) as Rig[];
import { motorFaults } from './requests';
const server = motorFaults();
await session(
  'motor',
  async (open) => {
    const page = await open();
    page.on('console', (msg) => {
      if (msg.type() === 'error') console.error(msg.text().slice(0, 255));
    });
    for (const id of ['r32', 'nsx'] as const) {
      const base = JSON.parse(readFileSync(join(root, 'base', id + '.json'), 'utf8'));
      for (const kind of choices) {
        server.offline = ['missing', 'fixed', 'taper', 'plate', 'map'].includes(kind);
        const out = join(root, stage, kind);
        mkdirSync(out, { recursive: true });
        for (const test of ['pull', 'fixed', 'pause', 'reserve', 'check'] as const) {
          if (test === 'fixed' && id !== 'r32') continue;
          const { trace, shifts, bytes } = await page.evaluate(
            async ({ path, id, kind, test }): ReturnType<typeof bench> =>
              (await import(path)).bench(id, kind, test),
            { path: '/dev/av/motor/bench.ts', id, kind, test },
          );
          if (test !== 'reserve' && test !== 'check') {
            assert.deepEqual(shifts, base.shifts);
            trace.forEach((row, i) => assert.deepEqual(row, base.trace[i]));
          } else
            writeFileSync(join(out, id + '-' + test + '.json'), JSON.stringify({ shifts, trace }));
          const data = Buffer.from(bytes, 'base64');
          if (test === 'fixed') {
            const stereo = new Float32Array(data.buffer, data.byteOffset, data.length / 4);
            writeFileSync(
              join(out, 'fixed.pcm'),
              stereo.filter((_, i) => i % 2 === 0),
            );
          } else writeFileSync(join(out, id + (test === 'pull' ? '' : '-' + test) + '.pcm'), data);
        }
      }
    }
    if (server.offline || choices.includes('missing')) {
      assert(server.blocked >= 14);
      console.log({ blocked: server.blocked });
    }
    console.log(await page.evaluate(() => navigator.userAgent));
  },
  [server.plugin],
);
