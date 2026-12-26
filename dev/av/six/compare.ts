import { session } from '../cars/browser';
import type { space } from './space';
import assert from 'node:assert/strict';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
const root = process.argv[2]!;
const release = process.argv.includes('--release');
const revise = release || process.argv.includes('--revise');
await session('six', async (open) => {
  const page = await open();
  for (const id of ['r32', 'nsx'] as const) {
    const base = JSON.parse(readFileSync(join(root, 'base', id + '.json'), 'utf8'));
    for (const room of [true, false]) {
      if (release && room) continue;
      const dir = release
        ? join(root, 'final', 'fitted')
        : revise
          ? join(root, 'cabin', room ? 'structure' : 'partition')
          : join(root, 'space', room ? 'echo' : 'direct');
      mkdirSync(dir, { recursive: true });
      for (const test of ['road', 'turn', 'held', 'pass', 'return'] as const) {
        if (release && test === 'road') continue;
        const { trace, shifts, points, raw } = await page.evaluate(
          async ({ path, id, test, room, revise }): ReturnType<typeof space> =>
            (await import(path)).space(id, room, revise, test),
          { path: '/dev/av/six/space.ts', id, test, room, revise },
        );
        trace.forEach((row, i) => assert.deepEqual(row, base.trace[i]));
        assert.deepEqual(shifts, base.shifts);
        const file = join(dir, id + (test === 'road' ? '' : '-' + test));
        const bytes = Buffer.from(raw, 'base64');
        if (test === 'held') {
          const data = new Float32Array(bytes.buffer, bytes.byteOffset, bytes.byteLength / 4);
          writeFileSync(
            join(dir, id === 'r32' ? 'fixed.pcm' : 'v.pcm'),
            data.filter((_, k) => k % 2 === 0),
          );
        } else writeFileSync(file + '.pcm', bytes);
        writeFileSync(file + '.json', JSON.stringify(points));
      }
    }
  }
});
