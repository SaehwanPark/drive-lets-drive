import { chromium, type Page } from 'playwright';
import { mkdirSync, writeFileSync, readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import assert from 'node:assert/strict';
import { clips, enter, frames, type Clip } from '../scenes';
import { prepare } from '../probe';
import { productionSite } from '../../browser/production';
import { folder, build, hash, viewport } from '../../mountain/site';
import { uncachedNavigations, type Manifest } from '../../art/served';
import { film } from '../../duel/film';

const cues: Record<Clip['id'], number> = {
  city: 7972,
  gp: 2430,
  north: 6915,
  south: 525,
  down: 781,
  up: 2294,
  practice: 387,
};
const output = join(folder, '..', 'takes');
const master: Manifest = JSON.parse(readFileSync(join(folder, 'candidate.json'), 'utf8'));
assert(!process.env.DRIVE_URL && process.env.DRIVE_CANDIDATE);
assert.equal(hash(readFileSync(join(folder, 'sample.zip'))), master.zip);
process.env.DRIVE_BUILD_DIR = build;

async function ready(page: Page, c: Clip) {
  return page.evaluate(async (city) => {
    const view = city ? window.zipRenderer! : window.zipSession!.renderer;
    const mixer = city ? undefined : window.duelEngine?.['mixer'];
    const local = mixer?.['engine'].installation?.source;
    const remote = mixer?.['street']['rivals'] ?? [];
    const voices = local ? [local, ...remote.flatMap((r) => (r ? [r.source] : []))] : [];
    await Promise.all(voices.map((v) => v?.['request']));
    const load = [view['media'], ...view['rivals'].map((c) => c['media'])];
    for (let i = 0; i < 160 && load.some((m) => m['pending']); i++)
      await new Promise((resolve) => setTimeout(resolve, 30));
    const models = load.map((v) => !!v.current);
    return {
      models,
      pulses: voices.map((v) => !!v?.['motor']),
      backend: view['renderer'].backendName,
    };
  }, c.id === 'city');
}
async function capture(p: Page, c: Clip, url: string, dir: string, errors: string[]) {
  const proof = await uncachedNavigations(p, url);
  assert(proof);
  const input = await enter(p, url, c);
  const assembly = await ready(p, c);
  console.log('installed', c.id, assembly);
  assert.equal(assembly.backend, 'WebGPU');
  assert(assembly.models[0], 'missing driver body');
  assert(assembly.pulses.every(Boolean), 'combustion voice');
  await p.evaluate('{const __name=f=>f;(' + prepare + ')(' + JSON.stringify(input) + ');void 0}');
  for (let i = 0; i < c.start / 6; i += 25)
    await p.evaluate((n) => window.avTake.advance(n, false), Math.min(25, c.start / 6 - i));
  const media = await film(p, join(dir, 'picture.mp4'));
  const photos = [];
  const centre = Math.ceil((cues[c.id] - c.start) / 2) - 1;
  try {
    for (let i = 0; i < frames; i++) {
      await p.evaluate(() => window.avTake.advance(1, true));
      const jpg = await media.take();
      photos.push(hash(jpg));
      if (i === 0 || i === centre || i === frames - 1) {
        const tag = i === 0 ? 'entry' : i === centre ? 'cue' : 'after';
        writeFileSync(join(dir, tag + '.jpg'), jpg);
        if (i === centre)
          await p.screenshot({
            path: join(dir, 'road.jpg'),
            quality: 96,
            style: '#hud-root{visibility:hidden!important}',
          });
      }
    }
  } finally {
    await media.finish();
  }
  const trace = await p.evaluate(() => window.avTake.end());
  assert.equal(trace.rows.length, c.start + 2 * frames);
  assert.equal(trace.view, 'chase');
  assert.equal(trace.light, c.light);
  assert.equal(trace.camera.length, frames);
  writeFileSync(join(dir, 'raw.json.gz'), gzipSync(JSON.stringify({ ...trace, photos })));
  console.log(
    c.id,
    trace.roster,
    trace.events
      .filter(
        ([tick, type]) =>
          tick > c.start &&
          ['pass', 'rank', 'dispatch', 'gear', 'curb', 'brake', 'gate0'].includes(type),
      )
      .slice(0, 10),
  );
  const { info, stats } = await p.evaluate(() => window.duelAudio.finish());
  const data = Buffer.from(
    await p.evaluate(
      ([first, last]) => window.duelAudio.pcm(first!, last!),
      [c.start / 2, c.start / 2 + frames],
    ),
    'base64',
  );
  writeFileSync(join(dir, 'sound.pcm'), data);
  const receipt = await proof();
  const result = {
    ...c,
    centre,
    assembly,
    seed: input.seed,
    input: input.digest,
    viewport,
    frames,
    chrome: p.context().browser()?.version(),
    archive: receipt.zip,
    audio: hash(data),
    info,
    channels: stats.map((s) => ({ ...s, levels: s.levels.slice(c.start / 2) })),
    receipt,
    errors,
  };
  writeFileSync(join(dir, 'delivery.json'), JSON.stringify(result) + '\n');
  assert.equal(data.length, frames * 800 * 4);
  assert(
    result.channels.every((s) => s.levels.some((n) => n > 0) && s.peak <= 1),
    'expected stereo game audio',
  );
  assert.equal(receipt.zip, master.zip);
  assert.deepEqual(errors, []);
  writeFileSync(join(dir, 'complete'), master.zip);
  console.log('recorded', c.id, receipt.version);
}
const subset = process.argv.slice(2);
const browser = await chromium.launch({ channel: 'chrome' });
const site = await productionSite();
try {
  for (const c of clips) {
    if (subset.length && !subset.includes(c.id)) continue;
    const dir = join(output, c.id);
    if (existsSync(join(dir, 'complete'))) {
      assert.equal(readFileSync(join(dir, 'complete'), 'utf8'), master.zip);
      continue;
    }
    mkdirSync(dir, { recursive: true });
    const p = await browser.newPage({ viewport, deviceScaleFactor: 1 });
    const errors: string[] = [];
    p.on('pageerror', (e) => {
      console.error('page', e.message);
      errors.push(e.message);
    });
    p.setDefaultTimeout(14000);
    try {
      console.log('enter', c.id);
      await capture(p, c, site.url, dir, errors);
    } catch (err) {
      console.log((await p.locator('body').innerText()).slice(0, 320));
      await p.screenshot({ path: join(dir, 'error.jpg') }).catch(() => {});
      throw err;
    } finally {
      await p.close();
    }
  }
} finally {
  await browser.close();
  await site.close();
}
