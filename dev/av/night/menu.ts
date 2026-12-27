import { preview } from 'vite';
import { chromium } from 'playwright';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
import assert from 'node:assert/strict';
import { combinations } from './session';

const root = process.argv[2]!;
const server = await preview({
  build: { outDir: resolve(root, 'ship/dist') },
  preview: { host: '127.0.0.1', port: 4198 },
});
const browser = await chromium.launch({ channel: 'chrome' });
try {
  for (const [id, leader] of combinations) {
    const dir = join(root, 'menu', id + '-' + leader);
    mkdirSync(dir, { recursive: true });
    if (process.argv[3] && !process.argv[3].includes(id + '-' + leader)) continue;
    const gl = leader === (id === 'r32' ? 0 : 1);
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    if (gl)
      await page.addInitScript(() => Object.defineProperty(navigator, 'gpu', { value: undefined }));
    const errors: string[] = [],
      models = new Set<string>();
    page.on('pageerror', (e) => errors.push(e.message));
    page.on('response', (res) => {
      const path = new URL(res.url()).pathname;
      if (res.ok() && path.endsWith('.glb')) models.add(path.split('/').at(-1)!);
    });
    page.setDefaultTimeout(20000);
    await page.goto(server.resolvedUrls!.local[0]!);
    await page.locator('.title-pass').waitFor();
    await page.keyboard.press('h');
    const choose = (name: string, value: string) => page.locator('.mp-' + name).selectOption(value);
    await choose('rule', 'classic');
    await choose('car', id);
    await choose('opponent', id === 'r32' ? 'nsx' : 'r32');
    await choose('role', String(leader));
    await page.locator('select:has(option[value="late_night"])').selectOption('late_night');
    const storage = () =>
      page.evaluate(async () => [
        JSON.stringify(localStorage),
        JSON.stringify(sessionStorage),
        JSON.stringify(await indexedDB.databases()),
      ]);
    const original = await storage();
    await page.locator('.mp-go').press('Enter');
    await page.locator('.mp-tip').waitFor();
    const status = page.locator('.ct-duel-clock');
    const role = await status.innerText();
    assert.match(role, leader ? /후행/ : /선행/);
    await page.keyboard.down('w');
    await page.waitForFunction(() => !document.querySelector('.ct-banner')?.textContent);
    await page.screenshot({ path: join(dir, 'drive.jpg'), quality: 94 });
    await page.keyboard.up('w');
    await page.keyboard.press('Escape');
    await page.locator('.ct-retire').press('Enter');
    await page.locator('.ct-result').waitFor();
    await page.keyboard.press('r');
    await page.locator('.mp-tip').waitFor();
    assert.match(await status.innerText(), leader ? /후행/ : /선행/);
    await page.keyboard.press('r');
    await page.locator('.ct-result').waitFor();
    const verdict = await page.locator('.ct-verdict').innerText();
    assert.match(verdict, /복구/);
    await page.screenshot({ path: join(dir, 'result.jpg'), quality: 94 });
    await page.keyboard.press('Escape');
    await page.locator('.mp-go').waitFor();
    assert.deepEqual(await storage(), original);
    assert.deepEqual(errors, []);
    for (const name of ['r32.glb', 'nsx.glb', 'bend.glb'])
      assert(models.has(name), [...models].join(','));
    writeFileSync(
      join(dir, 'session.json'),
      JSON.stringify({ id, leader, gl, role, verdict, models: [...models], storage: true, errors }),
    );
    console.log(
      id,
      leader,
      gl,
      'retired, restarted, recovery forfeited, menu, independent storage',
    );
    await page.close();
  }
} finally {
  await browser.close();
  await server.close();
}
