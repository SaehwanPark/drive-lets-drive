import { session } from '../cars/browser';
import { visit, photo } from '../paddock/pages';
import { gunzipSync } from 'node:zlib';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import type { Page } from 'playwright';
import type { Trophy } from '../../../src/shared/trophies';
import type { fill, read } from './persist';

const dir = join(process.argv[2]!, 'whole');
mkdirSync(dir, { recursive: true });
async function retire(p: Page) {
  await visit(p, true, false);
  await p.locator('.title-track').click();
  await p.locator('.ct-battle').click();
  await p.locator('.ct-pair').waitFor();
  await p.locator('.ct-battle-route select').first().selectOption('3');
  await p.locator('.ct-go').click();
  const live = p.locator('.ct-duel-clock');
  await live.waitFor();
  await p.keyboard.down('w');
  await p.locator('.clean-status[data-state=active]').waitFor();
  await p.keyboard.up('w');
  await p.keyboard.press('Escape');
  await p.locator('.ct-retire').click();
  const end = p.locator('[data-verdict=fault]');
  await end.waitFor();
  await p.waitForFunction(
    () =>
      !document.querySelector('#canvas-root.with-instruments') &&
      document.activeElement?.classList.contains('ct-go'),
  );
  assert.equal(await p.locator('[role=dialog]').count(), 1);
  assert.equal(await p.locator('.drive-meter:visible').count(), 0);
  assert.equal(await p.locator('.clean-status[data-state=retire]:visible').count(), 1);
  await photo(p, dir, 'retired', '.ct-result');
  await p.keyboard.press('Enter');
  await live.waitFor();
  await p.waitForSelector('#canvas-root.with-instruments', { state: 'attached' });
  assert.equal(await end.count(), 0);
  await p.keyboard.down('w');
  await p.locator('.clean-status[data-state=active]').waitFor();
  await p.keyboard.up('w');
  await photo(p, dir, 'rematch', '.ct-live');
  await p.close();
}

async function restore(p: Page) {
  const set: Trophy[] = JSON.parse(
    gunzipSync(readFileSync('docs/data/drive/58b/earn-gpu.json.gz')).toString(),
  ).saved.items;
  const path = '/dev/av/flag/persist.ts';
  await visit(p);
  const before = await p.evaluate(
    async ({ path, set }): ReturnType<typeof fill> => (await import(path)).fill(set),
    { path, set },
  );
  assert.equal(before.length, 90);
  assert.equal(before[0]!.count, 1);
  assert.deepEqual(before.slice(1), set.slice(1));
  await p.reload();
  await p.locator('.title-trophies').click();
  const matrix = p.locator('.tc-matrix');
  await matrix.waitFor();
  const after = await p.evaluate(
    async (path): Promise<ReturnType<typeof read>> => (await import(path)).read(),
    path,
  );
  assert.deepEqual(after, before);
  const cells = await matrix
    .locator('[data-pick][data-owned=true]')
    .evaluateAll((a) => a.map((el) => el.getAttribute('data-pick')!).sort());
  assert.deepEqual(cells, set.map((a) => a.car + ':' + a.route).sort());
  await photo(p, dir, 'reloaded', '.trophy-case');
  writeFileSync(
    join(dir, 'awards.json'),
    JSON.stringify({
      first: after[0]!.count,
      cells,
      restored: true,
      sha256: createHash('sha256').update(JSON.stringify(after)).digest('hex'),
    }) + '\n',
  );
  await p.close();
}
await session('chequer', async (open) => {
  for (const [id, check] of Object.entries({ restore, retire })) {
    if (process.argv[3] && process.argv[3] !== id) continue;
    const p = await open();
    p.setDefaultTimeout(14000);
    try {
      await check(p);
    } catch (error) {
      console.log(id, (await p.locator('body').innerText()).slice(0, 280));
      throw error;
    }
  }
});
