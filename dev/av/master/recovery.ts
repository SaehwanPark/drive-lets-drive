// One isolated old-profile visit, a broken import, the valid replacement and two ghost bindings.
import assert from 'node:assert/strict';
import { gunzipSync } from 'node:zlib';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium, type Page } from 'playwright';
import { productionSite } from '../../browser/production';
import { uncachedNavigations } from '../../art/served';
import { build, folder, hash, viewport } from '../../mountain/site';
import { archived, installPersonal, verifyPersonal } from '../../drive/previous';
import { photo } from '../paddock/pages';
import { previousId } from '../../../src/shared/storage-keys';
import { SAVE_KEY } from '../../../src/progression-store';
import { SETTINGS_KEY } from '../../../src/settings-store';
import { parseTrophySlot, trophyPrefix } from '../../../src/trophy-store';

const out = join(folder, '..', 'recovery');
const fixtures = 'docs/data/drive/61a/';
const source = readFileSync(fixtures + 'saves.json.gz');
const prior: { storage: Record<string, string>; backup: string } = JSON.parse(
  gunzipSync(source).toString(),
)[2];
const state = { ...prior.storage };
const save = previousId + ':progression:v1';
const options = previousId + ':settings:v1';
// Start one purchase earlier so a no-op cannot be mistaken for a successful restore.
state[save] = state[save + ':previous']!;
state[options] = JSON.stringify({ ...JSON.parse(state[options]!), graphics: 'quality' });
const before = JSON.parse(state[save]);
const after = JSON.parse(prior.backup);
const personal = archived().filter((row) => row.car === 'ff_compact');
const invalid = JSON.stringify({
  ...after,
  progress: { ...after.progress, wallet: after.progress.wallet + 1 },
});
const problems: string[] = [];
const dump = (file: string, obj: unknown) =>
  writeFileSync(join(out, file + '.json'), JSON.stringify(obj, null, 2) + '\n');

async function career(page: Page) {
  return page.evaluate(
    ({ key, prefix }) => {
      const items = Object.entries(localStorage)
        .filter(([k]) => k.startsWith(prefix))
        .sort();
      return { progress: JSON.parse(localStorage.getItem(key)!), items };
    },
    { key: SAVE_KEY, prefix: trophyPrefix },
  );
}

async function restore(page: Page) {
  const control = page.locator('.title-trophies strong');
  await control.waitFor();
  assert.equal(await control.textContent(), '3/90');
  const old = await career(page);
  assert.deepEqual(old.progress, before);
  await installPersonal(page, personal);
  await page.locator('.title-links button').nth(1).click();
  const modal = page.locator('.backup-menu');
  const input = modal.locator('input[type=file]');
  const inspect = (content: string) =>
    input.setInputFiles({
      name: 'previous.json',
      mimeType: 'application/json',
      buffer: Buffer.from(content),
    });
  await inspect(invalid);
  await modal.getByText(/다운로드 이후 파일이 변경/).waitFor();
  assert.equal(await modal.locator('.backup-summary').count(), 1);
  assert.deepEqual(await career(page), old);
  await photo(page, out, 'broken', '.backup-menu');
  await inspect(prior.backup);
  await modal.locator('.backup-summary').nth(1).waitFor();
  await photo(page, out, 'proposed', '.backup-menu');
  await modal.locator('footer .hud-btn-primary').click();
  await modal.locator('[role=status]').waitFor();
  await photo(page, out, 'restored', '.backup-menu');
  // Finish reading dynamic body and KTX2 response IDs before navigation discards them.
  await page.waitForLoadState('networkidle');
  await page.reload();
  await control.waitFor();
  assert.equal(await control.textContent(), '3/90');
  const restored = await career(page);
  assert.deepEqual(restored.progress, after.progress);
  for (const t of after.trophies) {
    const stored = restored.items.find(([key]) => key === trophyPrefix + t.route + ':' + t.car);
    assert(stored);
    assert.deepEqual(parseTrophySlot(stored[1], t.route + ':' + t.car), t);
  }
  assert.equal(restored.items.length, after.trophies.length);
  const settings = await page.evaluate((k) => JSON.parse(localStorage.getItem(k)!), SETTINGS_KEY);
  assert.deepEqual(settings, JSON.parse(state[options]!));
  return {
    saved: hash(source),
    backup: hash(prior.backup),
    broken: hash(invalid),
    before,
    restored,
    settings,
  };
}

async function visit(p: Page, url: string) {
  const proof = await uncachedNavigations(p, url);
  assert(proof);
  await p.goto(url);
  const recovery = await restore(p);
  dump('career', recovery);
  const ghosts = [];
  for (const row of personal) {
    const pass = row.id !== 'gp';
    await p.locator(pass ? '.title-pass' : '.title-track').click();
    if (pass) {
      await p.locator('.mp-rule').selectOption('solo');
      await p.locator('.mp-roster button').first().click();
      await p.locator('.mp-car').selectOption(row.car);
    }
    await p.locator(pass ? '.mp-go' : '.ct-go').click();
    const hud = p
      .locator(pass ? '.mp-ghost' : '.ct-ghost-source')
      .filter({ hasText: pass ? /^개인 고스트 · ON\b/ : /^개인 최고 고스트$/ });
    await hud.waitFor();
    const bytes = await verifyPersonal(p, row);
    const ghost = {
      id: row.id,
      car: row.car,
      time: row.record.time,
      shown: await hud.innerText(),
      bytes,
      sha256: hash(Buffer.from(row.bytes, 'base64')),
    };
    ghosts.push(ghost);
    await photo(p, out, 'ghost-' + row.id);
    console.log(row.id, bytes, ghost.shown);
    await p.waitForLoadState('networkidle');
    await p.goto(url);
    await p.locator('.title-trophies').waitFor();
  }
  assert.equal(ghosts.length, 2);
  assert.deepEqual(await career(p), recovery.restored);
  const untouched = await p.evaluate(
    (prefix) =>
      Object.fromEntries(Object.entries(localStorage).filter(([k]) => k.startsWith(prefix))),
    previousId + ':',
  );
  for (const [k, v] of Object.entries(state)) assert.equal(untouched[k], v, k);
  dump('preserved', {
    recovery,
    ghosts,
    problems,
    viewport,
    chrome: p.context().browser()?.version(),
  });
  assert.deepEqual(problems, []);
  dump('receipt', await proof());
}

assert(process.env.DRIVE_CANDIDATE && !process.env.DRIVE_URL);
assert(!existsSync(out));
mkdirSync(out, { recursive: true });
process.env.DRIVE_BUILD_DIR = build;
const site = await productionSite();
const browser = await chromium.launch({ channel: 'chrome' });
try {
  const context = await browser.newContext({
    viewport,
    deviceScaleFactor: 1,
    storageState: {
      cookies: [],
      origins: [
        {
          origin: new URL(site.url).origin,
          localStorage: Object.entries(state).map(([name, value]) => ({ name, value })),
        },
      ],
    },
  });
  const p = await context.newPage();
  p.setDefaultTimeout(14000);
  p.on('pageerror', (e) => {
    problems.push(e.message);
    console.error(e.message);
  });
  try {
    await visit(p, site.url);
  } catch (err) {
    console.log((await p.locator('body').innerText()).slice(-500));
    await photo(p, out, 'error');
    throw err;
  }
} finally {
  await browser.close();
  await site.close();
}
