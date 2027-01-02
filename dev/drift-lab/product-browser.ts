// One actual browser entry-point smoke, no frame-rate or resolution matrix.
import { createServer } from 'vite';
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import { mkdirSync, writeFileSync } from 'node:fs';
import { SETTINGS_KEY } from '../../src/settings-store';
import { MOUNTAIN_SELECTION_KEY } from '../../src/mountain-selection';
import { DEFAULT_SETTINGS } from '../../src/shared/driver-settings';

const dir = 'artifacts/drift-lab80/product-browser';
mkdirSync(dir, { recursive: true });
const server = await createServer({ server: { host: '127.0.0.1', port: 4198, strictPort: true } });
await server.listen();
const browser = await chromium.launch({
  channel: 'chrome',
  headless: true,
  args: ['--mute-audio'],
});
const page = await browser.newPage({
  viewport: { width: 1440, height: 900 },
  deviceScaleFactor: 1,
});
const errors: string[] = [];
page.on('pageerror', (e) => errors.push(e.message));
try {
  await page.addInitScript(
    ({ keys, settings }) => {
      localStorage.setItem(keys[0]!, JSON.stringify(settings));
      localStorage.setItem(
        keys[1]!,
        JSON.stringify({ car: 'nsx', filter: 'sports', last: { sports: 'nsx' } }),
      );
    },
    {
      keys: [SETTINGS_KEY, MOUNTAIN_SELECTION_KEY],
      settings: {
        ...DEFAULT_SETTINGS,
        driftEnabled: true,
        driftKey: 'KeyX',
        graphics: 'quality',
        muted: true,
      },
    },
  );
  await page.goto(server.resolvedUrls!.local[0]!, { waitUntil: 'domcontentloaded' });
  await page.locator('.title-pass').waitFor({ timeout: 120000 });
  // The initial title may still be inert during its WebGPU setup. Click
  // the actual menu button after it becomes an actionable target.
  console.log('title shown');
  await page.locator('.title-pass').click({ timeout: 60000 });
  await page.locator('.mp-go').waitFor({ timeout: 90000 });
  console.log('mountain menu shown');
  const box = page.getByLabel('드리프트 자유주행 · 기록/고스트/트로피 없음');
  await box.check();
  assert.equal(await box.isChecked(), true);
  await page.screenshot({ path: dir + '/menu.jpg', type: 'jpeg', quality: 90 });
  await page.locator('.mp-go').click();
  await page.getByText('드리프트 보조 · 미기록', { exact: false }).waitFor({ timeout: 120000 });
  await page.locator('.mp-speed .meter-digits').waitFor();
  // InputAdapter attaches only after the first GPU frame is submitted.
  await page.locator('#loading').waitFor({ state: 'hidden', timeout: 120000 });
  await page.bringToFront();
  await page.mouse.move(710, 440);
  console.log('unranked full drive loaded and input unlocked');
  // Accelerate from the real full-course spawn, not injected state.
  await page.keyboard.down('w');
  await page.waitForFunction(
    () => Number(document.querySelector('.mp-speed .meter-digits')?.textContent) > 42,
    undefined,
    { timeout: 60000 },
  );
  await page.keyboard.up('w');
  const speed = Number(await page.locator('.mp-speed .meter-digits').textContent());
  await page.keyboard.down('x');
  await page.keyboard.down('d');
  await page.locator('.drift-notice').waitFor({ timeout: 5000 });
  const active = await page.locator('.drift-notice').textContent();
  assert.match(active ?? '', /드리프트 보조/);
  await page.screenshot({ path: dir + '/drive.jpg', type: 'jpeg', quality: 90 });
  await page.keyboard.up('x');
  await page.keyboard.up('d');
  await page.keyboard.press('Escape');
  await page.getByText('산길 메뉴', { exact: true }).waitFor();
  await page.getByText('산길 메뉴', { exact: true }).click();
  await page.locator('.mp-go').waitFor();
  const state = await page.evaluate(() => ({
    webGPU: 'gpu' in navigator,
    canvas: document.querySelector('#canvas-root canvas')?.getAttribute('width'),
    dpr: devicePixelRatio,
  }));
  assert.deepEqual(errors, []);
  writeFileSync(
    dir + '/result.json',
    JSON.stringify(
      {
        fullUnranked: true,
        realKeyboardActivation: active,
        speed,
        returnedToMenu: true,
        errors,
        state,
        viewport: { width: 1440, height: 900 },
        muted: true,
      },
      null,
      2,
    ),
  );
  console.log(JSON.stringify({ active, speed, errors, state }));
} catch (e) {
  console.log(
    'browser smoke stopped',
    await page
      .locator('body')
      .innerText()
      .catch(() => ''),
    errors,
  );
  await page.screenshot({ path: dir + '/failure.jpg', type: 'jpeg', quality: 75 }).catch(() => {});
  throw e;
} finally {
  await page.keyboard.up('w').catch(() => {});
  await page.keyboard.up('x').catch(() => {});
  await page.keyboard.up('d').catch(() => {});
  await browser.close();
  await server.close();
}
