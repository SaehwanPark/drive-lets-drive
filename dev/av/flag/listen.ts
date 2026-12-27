import { session } from '../cars/browser';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import type { renderCue } from './sounds';
await session('chequer', async (open) => {
  const p = await open();
  const raw = [];
  for (const kind of ['cancel', 'relay', 'flag'] as const) {
    const buffer = await p.evaluate(
      async ({ kind, path }): ReturnType<typeof renderCue> => (await import(path)).renderCue(kind),
      { kind, path: '/dev/av/flag/sounds.ts' },
    );
    if (kind === 'cancel') continue;
    const body = Buffer.from(buffer, 'base64');
    const id = createHash('sha256').update(body).digest('hex');
    raw.push({ body, kind, id });
  }
  raw.sort((a, b) => a.id.localeCompare(b.id));
  const dir = process.argv[2]!;
  for (const [index, s] of raw.entries()) writeFileSync(join(dir, 'XY'[index] + '.f32'), s.body);
  writeFileSync(
    join(dir, 'ear.json'),
    JSON.stringify(raw.map(({ kind, id }) => ({ kind, id }))) + '\n',
  );
  await p.close();
});
