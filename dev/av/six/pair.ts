import { session } from '../cars/browser';
import { motorFaults } from '../motor/requests';
import type { duet } from './duet';
import assert from 'node:assert/strict';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const root = join(process.argv[2]!, 'duet');
const fault = motorFaults();
const references = new Map();
await session(
  'six',
  async (open) => {
    for (const gl of [false, true]) {
      for (const id of process.argv.includes('--manthey')
        ? (['gt2', 'gt3'] as const)
        : (['r32', 'nsx'] as const)) {
        fault.offline = true;
        const page = await open(gl);
        const folder = join(root, (gl ? 'gl-' : 'gpu-') + id);
        mkdirSync(folder, { recursive: true });
        await page.mouse.click(50, 50);
        const game = await page.evaluateHandle(
          async ({ src, id }): ReturnType<typeof duet> => (await import(src)).duet(id),
          { src: '/dev/av/six/duet.ts', id },
        );
        const frames = [];
        for (const phase of ['missing', 'retry', 'error', 'restore'] as const) {
          fault.offline = phase === 'missing';
          const { jpg, ...data } = await game.evaluate((g, p) => g.show(p), phase);
          writeFileSync(join(folder, phase + '.jpg'), Buffer.from(jpg, 'base64'));
          frames.push(data);
        }
        const meta = await game.evaluate((g) => g.finish());
        assert.equal(meta.backend, gl ? 'WebGPU→WebGL2' : 'WebGPU');
        if (!gl) references.set(id, meta.trace);
        else assert.deepEqual(meta.trace, references.get(id));
        writeFileSync(join(folder, 'session.json'), JSON.stringify({ frames, ...meta }));
        console.log(
          meta.backend,
          id,
          frames.map((f) => f.voices),
          meta.closed,
        );
        await page.close();
      }
    }
    assert.equal(fault.blocked, 4);
    assert.equal(fault.urls.filter((x) => x.includes('attempt=1')).length, 4);
    writeFileSync(
      join(root, 'requests.json'),
      JSON.stringify({ blocked: fault.blocked, urls: fault.urls }),
    );
  },
  [fault.plugin],
);
