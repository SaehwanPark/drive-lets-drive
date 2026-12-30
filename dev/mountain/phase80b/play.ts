import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync, readFileSync, existsSync } from 'node:fs';
import { chromium, type Browser } from 'playwright';
import { createServer, type Plugin } from 'vite';
import { DEFAULT_SETTINGS } from '../../../src/shared/driver-settings';
import { compare } from './check';

const file = 'artifacts/phase80b/drive.json';
mkdirSync('artifacts/phase80b', { recursive: true });
const source = execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
type Capture = Window['drift80'] & { source: string; label: string; errors: string[] };

const observer: Plugin = {
  name: 'drift-practice',
  enforce: 'pre',
  transform(src, id) {
    if (!id.endsWith('/src/mountain-drive.tsx')) return;
    const code = src
      .replace(
        '  const session = runCenter(',
        '  const capture = observe(run,sim,renderer,settings);\n  const session = runCenter(',
      )
      .replace('        run.tick(v);', '        run.tick(v);\n        capture();');
    assert(code.includes('const capture = observe(') && code.includes('capture();'));
    return "import {observe} from '../dev/mountain/phase80b/observe';\n" + code;
  },
};
async function play() {
  const server = await createServer({
    plugins: [observer],
    server: { host: '127.0.0.1', port: 5197, strictPort: true, watch: null, hmr: false },
    logLevel: 'error',
  });
  let browser: Browser | undefined;
  try {
    await server.listen();
    browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--mute-audio'] });
    const page = await browser.newPage({
      viewport: { width: 1440, height: 900 },
      deviceScaleFactor: 1,
      locale: 'ko-KR',
    });
    const errors: string[] = [];
    page.on('pageerror', (e) => errors.push(e.message));
    await page.addInitScript(
      (s) => localStorage.setItem('drive-lets-drive:settings:v1', JSON.stringify(s)),
      { ...DEFAULT_SETTINGS, graphics: 'quality', muted: true, driftEnabled: true },
    );
    const origin = server.resolvedUrls!.local[0]!;
    if (!existsSync(file)) {
      await page.goto(server.resolvedUrls!.local[0]!);
      await page.locator('#loading').waitFor({ state: 'hidden' });
      await page.locator('.title-pass').click();
      await page.locator('.mp-car').selectOption('ae86');
      await page.locator('.mp-mode').selectOption('switchbacks');
      await page.locator('.mp-go').click();
      await page.waitForFunction(
        () => !!window.drift80 && document.getElementById('loading')?.hidden,
        null,
        { timeout: 120000 },
      );
      const info = await page.evaluate(() => window.drift80.info);
      assert.deepEqual(info, {
        backend: 'WebGPU',
        graphics: 'quality',
        muted: true,
        viewport: [1440, 900, 1],
        canvas: [1440, 900],
        start: 2118,
        drill: 'switchbacks',
        unranked: true,
        time: 'midday',
      });
      const label = await page.locator('.mp-route small').innerText();
      assert.match(label, /보조 연습/);
      await page.keyboard.down('w');
      await page.waitForFunction(() => !!window.drift80.tape, null, { timeout: 120000 });
      const capture: Capture = {
        source,
        label,
        errors,
        ...(await page.evaluate(() => window.drift80)),
      };
      writeFileSync(file, JSON.stringify(capture), { flag: 'wx' });
    }
    const saved = JSON.parse(readFileSync(file, 'utf8')) as Capture;
    // Replay the saved drive without opening another game or sampling devices.
    await page.route('**/replay.html', (route) =>
      route.fulfill({ contentType: 'text/html', body: '<title>Replay</title>' }),
    );
    await page.goto(origin + 'replay.html');
    const chrome = await page.evaluate(async (capture) => {
      const modulePath = '/dev/mountain/phase80b/check.ts';
      const replay = (await import(modulePath)) as { compare: typeof compare };
      return replay.compare(await (await fetch('/circuits/haruna.json')).json(), capture);
    }, saved);
    const node = await compare(
      JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')),
      saved,
    );
    const { trace, tape, ...details } = saved;
    assert(tape);
    const recovery = trace
      .filter((row) => row[1] === 'recover')
      .map((row) => (Math.abs(Number(row[3]) - Number(row[4])) * 180) / Math.PI);
    const report = {
      ...details,
      replaySource: source,
      practice: tape.driftPractice,
      seed: tape.seed,
      totalTicks: tape.totalTicks,
      transitions: tape.samples.length,
      press: trace.findIndex((row) => row[0] === 'entry'),
      release: trace.findIndex((row) => row[0] === 'release'),
      transfer: trace.filter((row) => row[1] === 'transfer').length,
      peakSlipDeg: Math.max(...trace.map((row) => Math.abs(Number(row[8])))),
      peakRecoveryDeg: Math.max(...recovery),
      chrome,
      node,
    };
    console.log(JSON.stringify(report, null, 2));
    assert(
      !errors.length && !saved.errors.length && !saved.collisions && saved.s >= 6240 && saved.badge,
    );
    assert(report.transfer && report.peakRecoveryDeg > 0 && chrome.differentTicks === 0);
    assert(node.maxSlipErrorDeg < 1e-12 && node.maxSteerErrorRad < 1e-12);
  } finally {
    await browser?.close();
    await server.close();
  }
}
await play();
