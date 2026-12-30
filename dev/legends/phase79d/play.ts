import assert from 'node:assert/strict';
import { existsSync, writeFileSync } from 'node:fs';
import { chromium, type Browser } from 'playwright';
import { createServer, type Plugin } from 'vite';
import { DEFAULT_SETTINGS } from '../../../src/shared/driver-settings';
import { course, digest, dir, hardware, hash, source, car } from './source';
import { modelFor } from '../../../src/shared/vehicle-media';
import { writeFrames } from './one-frames';
import type {} from './observe';

const observer: Plugin = {
  name: 'phase79d-drive',
  enforce: 'pre',
  transform(src, id) {
    if (!id.endsWith('/src/circuit-drive.tsx')) return;
    const code = src
      .replace(
        '  const session = runCenter(controls,',
        '  const capture = observe(sim, renderer, clock, setup, controls, key);\n  const session = runCenter(controls,',
      )
      .replace('      clock.tick(v);', '      clock.tick(v);\n      capture(raw);');
    assert(code.includes('const capture = observe(') && code.includes('capture(raw)'));
    return "import {observe} from '../dev/legends/phase79d/observe';\n" + code;
  },
};

assert(!existsSync(dir + 'game.json'), 'Keep the completed drive');
const server = await createServer({
  plugins: [observer],
  server: { host: '127.0.0.1', port: 5197, strictPort: true, watch: null, hmr: false },
  logLevel: 'error',
});
let browser: Browser | undefined;
try {
  await server.listen();
  browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--mute-audio'] });
  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    deviceScaleFactor: 1,
    locale: 'ko-KR',
  });
  const page = await context.newPage();
  const errors: string[] = [],
    warnings = new Set<string>(),
    assets = new Set<string>();
  page.on('response', (r) => {
    const path = new URL(r.url()).pathname;
    if (path.includes('/av/cars/') && path.endsWith('.glb') && r.ok()) assets.add(path);
    if (path.includes('/circuits/ghosts/')) errors.push('Unexpected ghost ' + path);
  });
  page.on('pageerror', (e) => {
    errors.push(e.message);
    console.error(e.message);
  });
  page.on('console', (m) => {
    if (m.type() === 'warning') warnings.add(m.text().slice(0, 140));
    if (m.type() === 'error') {
      errors.push(m.text().slice(0, 180));
      console.error(m.text().slice(0, 180));
    }
  });
  await page.addInitScript(
    (settings) => localStorage.setItem('drive-lets-drive:settings:v1', JSON.stringify(settings)),
    { ...DEFAULT_SETTINGS, language: 'ko', graphics: 'quality', muted: true },
  );
  try {
    await page.goto(server.resolvedUrls!.local[0]!);
    await page.locator('#loading').waitFor({ state: 'hidden' });
    await page.locator('.title-track').click();
    await page.locator('.ct-routes button').filter({ hasText: 'Nordschleife' }).click();
    await page
      .locator('.ct-selects select')
      .filter({ has: page.locator('option[value="' + car + '"]') })
      .selectOption(car);
    const menu = await page.locator('.ct-reference-heading').innerText();
    console.log('menu', menu);
    assert(menu.includes('AI 기록 없음'));
    await page.locator('.ct-go').click();
    await page.waitForFunction(
      () =>
        !!window.phase79d &&
        !!window.phase79d.info().attachment &&
        document.getElementById('loading')?.hidden,
      null,
      { timeout: 120000 },
    );
    const start = await page.evaluate(() => window.phase79d.info());
    console.log('start', start, [...assets]);
    assert.deepEqual(
      start.revision,
      car === 'evo'
        ? { physics: 14, version: 3 }
        : car === 'one'
          ? { physics: 12, version: 3 }
          : { physics: 10, version: 2 },
    );
    if (car === 'evo') assert(Math.abs(start.installedKg - 949) <= 2 ** -14);
    else assert.equal(start.installedKg, car === 'one' ? 1770 : 1090);
    assert.equal(start.attachment, car);
    assert.equal(start.guidePace, 'sport');
    assert.deepEqual(start.viewport, [1440, 900, 1]);
    assert.deepEqual(start.canvas, [1440, 900]);
    assert(
      start.id === car &&
        start.guide &&
        start.backend === 'WebGPU' &&
        start.graphics === 'quality' &&
        start.muted &&
        start.time === 'midday' &&
        start.mode === 'Sport' &&
        start.tick === 0 &&
        start.model > 0,
    );
    const model = modelFor(car)!.shell;
    assert([...assets].some((path) => path.endsWith('/' + model.path)));
    await page.evaluate(() => window.phase79d.start());
    const screens = [];
    for (const point of [20300, 20488, 20590, 20630, 20645]) {
      await page.waitForFunction(
        (s) =>
          window.phase79d.stamp().s >= s ||
          !!window.phase79d.stamp().fault ||
          window.phase79d.done(),
        point,
        { timeout: 120000, polling: 'raf' },
      );
      const before = await page.evaluate(() => window.phase79d.stamp());
      console.log(
        'Hohenrain',
        point,
        before.tick,
        before.s,
        before.speed,
        before.shaftKW,
        before.regenKW,
        before.fault,
      );
      if (before.fault || before.cleanFault) break;
      assert(before.s >= point);
      if (point === 20488 || point === 20630) {
        const name = car + '-' + point + '.jpg';
        const bytes = await page.screenshot({ type: 'jpeg', quality: 90, path: dir + name });
        const after = await page.evaluate(() => window.phase79d.stamp());
        screens.push({ name, sha256: hash(bytes), before, after });
      }
    }
    const { inputs, motion, ...trace } = await page.evaluate(() => window.phase79d.result());
    const { stats } = trace;
    assert.equal(stats.ticks * 5, inputs.length);
    assert.equal(stats.ticks, trace.events.end.tick - start.tick);
    const controls: number[][] = [];
    // Lossless runs, inclusive end tick followed by five raw control fields.
    for (let i = 0; i < inputs.length; i += 5) {
      const prior = controls.at(-1);
      if (prior && prior.slice(1).every((x, j) => x === inputs[i + j])) prior[0] = i / 5 + 1;
      else controls.push([i / 5 + 1, ...inputs.slice(i, i + 5)]);
    }
    const pack = 'frames' in trace ? writeFrames('game', trace) : undefined;
    const result = {
      source,
      model,
      pack,
      hardware,
      chrome: browser.version(),
      course,
      menu,
      start,
      assets: [...assets],
      screens,
      ...trace,
      frames: undefined,
      inputSha256: digest(inputs),
      motionSha256: digest(motion),
      errors,
      warnings: [...warnings],
      controls,
    };
    writeFileSync(dir + 'game.json', JSON.stringify(result) + '\n', { flag: 'wx' });
    console.log('end', stats, result.inputSha256, result.motionSha256, errors, [...warnings]);
    assert(!errors.length && !stats.faults && !stats.collisions);
    if ('up' in stats) {
      assert(car !== 'idr' && stats.up > 0 && stats.down > 0 && stats.peakTorqueErrorNm < 1e-6);
    } else assert(!stats.shifts);
    assert(stats.bothRegenTicks > 0 && stats.firstPowerAfter > stats.firstService);
    assert(
      stats.peakExcessN < 1e-6 &&
        stats.peakBlendErrorN < 1e-6 &&
        stats.peakSplitErrorKW < 1e-6 &&
        stats.peakEnergyErrorKWh < 1e-9,
    );
  } catch (e) {
    console.error(
      await page.evaluate(() => window.phase79d?.info() ?? document.body.innerText.slice(-700)),
    );
    throw e;
  } finally {
    await context.close();
  }
} finally {
  await Promise.all([server.close(), browser?.close()]);
}
process.exit(0);
