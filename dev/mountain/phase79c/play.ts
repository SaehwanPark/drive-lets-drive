import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { chromium, type Browser } from 'playwright';
import { createServer, type Plugin } from 'vite';
import { DEFAULT_SETTINGS } from '../../../src/shared/driver-settings';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import { isVehicleId } from '../../../src/shared/presets';
import { awd, cars, shortCoastRun } from './line';
import type {} from './observe';

const git = (...args: string[]) => execFileSync('git', args, { encoding: 'utf8' }).trim();
const source = git('rev-parse', 'HEAD');
assert.equal(
  git(
    'status',
    '--porcelain',
    '--',
    'src',
    'public/circuits',
    'dev/mountain/phase79c',
    'package.json',
  ),
  '',
);
const hardware = execFileSync('sysctl', ['-n', 'machdep.cpu.brand_string'], {
  encoding: 'utf8',
}).trim();
assert.equal(hardware, 'Apple M1 Max');
const ids = process.argv.slice(2);
const allWheel = ids.every((id) => awd.some((c) => c === id));
const rearEngine = ids.length === 1 && ids[0] === 'rr_classic';
const short = ids.length === 1 && shortCoastRun(ids[0]!);
const dir = short
  ? 'artifacts/phase79e-coast'
  : 'artifacts/phase79c' + (rearEngine ? '-rr' : allWheel ? '-awd' : '');
mkdirSync(dir, { recursive: true });
assert(
  ids.length &&
    (short || rearEngine || allWheel || ids.every((id) => cars.some((c) => c === id))) &&
    new Set(ids).size === ids.length,
);
const hash = (bytes: Uint8Array) => createHash('sha256').update(bytes).digest('hex');
const course = hash(readFileSync('public/circuits/haruna.json'));
const observer: Plugin = {
  name: 'phase79c-drive',
  enforce: 'pre',
  transform(src, id) {
    if (!id.endsWith('/src/mountain-drive.tsx')) return;
    const code = src
      .replace(
        '  const session = runCenter(',
        '  const capture = observe(run,sim,renderer,settings,setup);\n  const session = runCenter(',
      )
      .replace('        run.tick(v);', '        run.tick(v);\n        capture(input);');
    assert(code.includes('const capture = observe(') && code.includes('capture(input)'));
    return "import {observe} from '../dev/mountain/phase79c/observe';\n" + code;
  },
};
const server = await createServer({
  plugins: [observer],
  server: { host: '127.0.0.1', port: 5197, strictPort: true, watch: null, hmr: false },
  logLevel: 'error',
});
let browser: Browser | undefined;
try {
  await server.listen();
  browser = await chromium.launch({
    channel: 'chrome',
    headless: true,
    args: ['--mute-audio'],
  });
  for (const id of ids) {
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
    });
    page.on('pageerror', (e) => {
      console.error(e.message);
      errors.push(e.message);
    });
    page.on('console', (m) => {
      if (m.type() === 'warning') warnings.add(m.text().slice(0, 120));
      if (m.type() === 'error') {
        console.error(m.text().slice(0, 160));
        errors.push(m.text().slice(0, 160));
      }
    });
    await page.addInitScript(
      (settings) => localStorage.setItem('drive-lets-drive:settings:v1', JSON.stringify(settings)),
      { ...DEFAULT_SETTINGS, language: 'ko', graphics: 'quality', muted: true },
    );
    try {
      await page.goto(server.resolvedUrls!.local[0]!);
      await page.locator('#loading').waitFor({ state: 'hidden' });
      await page.locator('.title-pass').click();
      await page.locator('.mp-car').selectOption(id);
      await page.locator('.mp-go').click();
      await page.waitForFunction(
        () => !!window.trial79 && document.getElementById('loading')?.hidden,
        null,
        { timeout: 120000 },
      );
      const start = await page.evaluate(() => window.trial79.info());
      console.log('start', JSON.stringify(start), [...assets]);
      assert.equal(start.id, id);
      if (short && isVehicleId(id)) assert.deepEqual(start.revision, recordRevision(id));
      if (rearEngine) assert.deepEqual(start.revision, { physics: 9, version: 2 });
      if (allWheel)
        assert.deepEqual(start.revision, { physics: 8, version: id === 'evo6' ? 3 : 2 });
      assert.deepEqual(start.viewport, [1440, 900, 1]);
      assert.deepEqual(start.canvas, [1440, 900]);
      assert(
        start.guide &&
          start.backend === 'WebGPU' &&
          start.graphics === 'quality' &&
          start.muted &&
          start.time === 'midday' &&
          start.mode === 'Sport',
      );
      await page.evaluate(() => window.trial79.start());
      const screens = [];
      for (const point of short
        ? [20, 440, 485, 540]
        : [20, 450, 950, 1450, 1889, 1975, 1988, 2069]) {
        await page.waitForFunction(
          (i) => window.trial79.stamp().index >= i || !!window.trial79.stamp().fault,
          point,
          { timeout: 360000, polling: point === 1975 || point === 1988 ? 'raf' : 350 },
        );
        const before = await page.evaluate(() => window.trial79.stamp());
        console.log(
          id,
          point,
          before.index,
          before.tick,
          before.speed.toFixed(2),
          before.fault,
          before.collisions,
        );
        assert(!before.fault && before.index >= point);
        if (point === 485 || point === 1975 || point === 1988) {
          const name = id + '-' + point + '.jpg';
          const bytes = await page.screenshot({
            type: 'jpeg',
            quality: 89,
            path: dir + '/' + name,
          });
          const after = await page.evaluate(() => window.trial79.stamp());
          screens.push({ name, sha256: hash(bytes), before, after });
        }
      }
      const { inputs, ...trace } = await page.evaluate(() => window.trial79.result());
      assert.equal(await page.evaluate(() => window.trial79.finished()), true);
      const sink = new Float64Array(inputs);
      const end = trace.rows.at(-1)!;
      assert.equal(end.tick - start.tick, sink.length / 6);
      const digest = createHash('sha256').update(sink).digest('hex');
      const result = {
        source,
        hardware,
        chrome: browser.version(),
        course,
        start,
        assets: [...assets],
        screens,
        ...trace,
        inputSha256: digest,
        errors,
        warnings: [...warnings],
      };
      writeFileSync(
        dir + '/' + id + '-game.json',
        JSON.stringify(result, (_key, x: unknown) => (typeof x === 'number' ? +x.toFixed(7) : x)) +
          '\n',
      );
      assert(!end.collisions && !end.cleanFault && !errors.length);
      assert([...assets].some((path) => path.endsWith('/' + id + '.glb')));
      assert(trace.windowStats.maxExcessN < 1e-6);
      console.log(id, 'end', trace.windowStats, digest, errors, [...warnings].slice(0, 4));
    } catch (e) {
      console.error(
        await page.evaluate(() => window.trial79?.info() ?? document.body.innerText.slice(-300)),
      );
      throw e;
    } finally {
      await context.close();
    }
  }
} finally {
  // Release the local listener even if the browser is slow to disconnect.
  await Promise.all([server.close(), browser?.close()]);
}
