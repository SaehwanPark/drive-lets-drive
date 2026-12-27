import { session } from '../cars/browser';
import { boards } from '../boards';
import type { pickup } from './pickup';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { strict as assert } from 'node:assert';

const root = process.argv[2];
assert(root);
mkdirSync(root, { recursive: true });
const ids = ['ff_exec', 'awd_hatch'] as const;
await session('curb', async (open) => {
  const page = await open();
  const api = await page.evaluateHandle(
    async (src): ReturnType<typeof pickup> => (await import(src)).pickup(),
    '/dev/av/street/pickup.ts',
  );
  const rows = [];
  for (const id of ids) {
    for (const tuned of [false, true]) {
      const row = await api.evaluate((ctx, p) => ctx.change(p.id, p.tuned), { id, tuned });
      rows.push(row);
      const pose = tuned ? 'side' : 'approach';
      await api.evaluate((ctx, side) => ctx.view(side), tuned);
      await page.screenshot({ path: join(root, id + '-' + pose + '.jpg'), quality: 96 });
    }
  }
  const complete = await api.evaluate((ctx) => ctx.complete());
  writeFileSync(join(root, 'results.json'), JSON.stringify({ complete, rows }, null, 2) + '\n');
  console.log(
    complete,
    rows.map((x) => [x.id, x.curb - x.body, x.safe - x.door]),
  );
  await api.evaluate((ctx) => ctx.dispose());
});
await boards(
  join(root, 'comparison'),
  ['approach', 'side'].map((pose, i) => ({
    refs: i ? [1, 2] : [0, 3],
    samples: ids.map((id) => join(root, id + '-' + pose + '.jpg')) as [string, string],
  })),
);
