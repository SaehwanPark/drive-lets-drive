import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync, readFileSync, existsSync } from 'node:fs';
import { chromium, type Browser } from 'playwright';
import { createServer, type Plugin } from 'vite';
import { DEFAULT_SETTINGS } from '../../../src/shared/driver-settings';
import { parseTrack } from '../../../src/shared/circuit/track';
import { replayMountainPractice } from '../../../src/mountain-simulation';
import { parseReplayDocument, applyReplaySample } from '../../../src/core/replay';
import { makeInput } from '../../headless/scenarios';
import { sample } from './observe';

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
    return { label, errors, ...(await page.evaluate(() => window.drift80)) };
  } finally {
    await browser?.close();
    await server.close();
  }
}
const file = 'artifacts/phase80b/drive.json';
mkdirSync('artifacts/phase80b', { recursive: true });
const source = execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
if (!existsSync(file)) {
  const capture = await play();
  writeFileSync(file, JSON.stringify({ source, ...capture }), { flag: 'wx' });
}
const {
  info,
  label,
  badge,
  errors,
  s,
  offset,
  collisions,
  trace,
  tape,
  source: recorded,
} = JSON.parse(readFileSync(file, 'utf8')) as Awaited<ReturnType<typeof play>> & { source: string };
const doc = parseReplayDocument(tape);
assert(doc?.driftPractice && doc.totalTicks === trace.length);
const track = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const sim = await replayMountainPractice(track, doc);
try {
  const frame = makeInput();
  let cursor = 0,
    mismatch = 0,
    transfer = 0,
    recovery = 0,
    peakSlip = 0,
    press = -1,
    release = -1;
  for (let t = 0; t < doc.totalTicks; t++) {
    const row = doc.samples[cursor];
    if (row?.tick === t) applyReplaySample(frame, doc.samples[cursor++]!);
    sim.step(frame);
    const point = sample(sim);
    if (point.some((value, i) => value !== trace[t]![i])) mismatch++;
    const d = sim.drift;
    if (d.intent.phase === 'entry') press = t;
    if (d.intent.phase === 'release' && release === -1) release = t;
    if (d.action === 'transfer') transfer++;
    if (d.action === 'recover')
      recovery = Math.max(recovery, (Math.abs(d.afterRad - d.beforeRad) * 180) / Math.PI);
    peakSlip = Math.max(peakSlip, Math.abs(sim.getSnapshot().slipAngleDeg));
  }
  const report = {
    recorded,
    info,
    label,
    badge,
    errors,
    practice: doc.driftPractice,
    seed: doc.seed,
    totalTicks: doc.totalTicks,
    transitions: cursor,
    mismatchedTicks: mismatch,
    press,
    release,
    transfer,
    peakSlipDeg: peakSlip,
    peakRecoveryDeg: recovery,
    s,
    offset,
    collisions,
  };
  console.log(JSON.stringify(report, null, 2));
  assert(
    !errors.length && !mismatch && !collisions && s >= 6240 && transfer && recovery > 0 && badge,
  );
} finally {
  sim.dispose();
}
