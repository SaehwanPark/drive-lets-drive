// Capture the actual consumer path. No game state hook, scripted physics or audio replacement.
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium, type Page } from 'playwright';
import { productionSite } from '../../browser/production';
import { uncachedNavigations } from '../../art/served';
import { folder, build, hash, viewport } from '../../mountain/site';
import { chooseGrid, mixedField } from '../../drive/mixed-fields';
import { SETTINGS_KEY } from '../../../src/settings-store';
import { DEFAULT_SETTINGS } from '../../../src/shared/driver-settings';
import { photo } from '../paddock/pages';

const route = 'mix-south-8';
const dir = join(folder, '..', 'session');
const frames = join(dir, 'frames');
if (existsSync(dir)) throw Error('Keep existing capture at ' + dir);
assert(process.env.DRIVE_CANDIDATE && !process.env.DRIVE_URL);
process.env.DRIVE_BUILD_DIR = build;
mkdirSync(frames, { recursive: true });

function recordMix() {
  const ctx = new AudioContext({ sampleRate: 48000 });
  const mix = ctx.createMediaStreamDestination();
  const keep = ctx.createConstantSource();
  keep.offset.value = 0;
  keep.connect(mix);
  keep.start();
  const log: [number, string, string | number][] = [];
  const now = () => performance.timeOrigin + performance.now();
  const note = (e: string, detail: string | number = '') => log.push([now(), e, detail]);
  const recorder = new MediaRecorder(mix.stream, {
    mimeType: 'audio/webm;codecs=opus',
    audioBitsPerSecond: 256000,
  });
  const chunks: Blob[] = [];
  recorder.ondataavailable = (e) => chunks.push(e.data);
  recorder.onstart = () => note('audio', ctx.sampleRate);
  recorder.start();
  void ctx.resume();
  // Tee the game's limiter output without redirecting it or sharing the driver's clock.
  AudioNode.prototype.connect = new Proxy(AudioNode.prototype.connect, {
    apply(target, node, args) {
      const result = Reflect.apply(target, node, args);
      if (node instanceof DynamicsCompressorNode && args[0] instanceof AudioDestinationNode) {
        const game = node.context as AudioContext;
        const output = game.createMediaStreamDestination();
        Reflect.apply(target, node, [output]);
        ctx.createMediaStreamSource(output.stream).connect(mix);
        note('mixer', game.sampleRate);
        game.addEventListener('statechange', () => note('context', game.state));
      }
      return result;
    },
  });
  const seen = new WeakSet<HTMLMediaElement>();
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () {
    if (!seen.has(this) && this.src.includes('/ignition/')) {
      const id = this.src.split('/').at(-1)!;
      const feed = ctx.createMediaElementSource(this);
      feed.connect(ctx.destination);
      feed.connect(mix);
      seen.add(this);
      for (const name of ['playing', 'ended', 'pause', 'error'])
        this.addEventListener(name, () => note(name, id));
    }
    return play.call(this);
  };
  const finish = async () => {
    const done = new Promise<void>((resolve) => {
      recorder.onstop = () => resolve();
    });
    recorder.stop();
    await done;
    const bytes = new Uint8Array(await new Blob(chunks).arrayBuffer());
    let raw = '';
    for (let i = 0; i < bytes.length; i += 16384)
      raw += String.fromCharCode(...bytes.subarray(i, i + 16384));
    await ctx.close();
    return { log, data: btoa(raw) };
  };
  Object.assign(window, { take: { log, note, finish } });
  return true;
}
declare global {
  interface Window {
    take: {
      log: [number, string, string | number][];
      note: (event: string) => void;
      finish: () => Promise<{ log: [number, string, string | number][]; data: string }>;
    };
  }
}

async function mark(p: Page, name: string) {
  await p.evaluate((id) => window.take.note(id), name);
  await photo(p, dir, name);
}

async function trip(p: Page) {
  await mark(p, 'first');
  await p.locator('.title-track').click();
  await chooseGrid(p, route);
  await p.locator('.ct-grid-laps button').first().click();
  await p.locator('select:has(option[value=late_night])').selectOption('late_night');
  await p.locator('.car-start-note').click();
  await p.waitForFunction(() =>
    window.take.log.some(([, e, n]) => e === 'playing' && n === 'r32.ogg'),
  );
  await mark(p, 'choice');
  await p.waitForFunction(() => window.take.log.some(([, e]) => e === 'ended'));
  await p.locator('.ct-go').click();
  await p.locator('.ct-race-clock').waitFor();
  await p.keyboard.down('w');
  await mark(p, 'grid');
  await p.waitForFunction(
    () => Number(document.querySelector('.ct-speed .meter-digits')?.textContent) > 25,
  );
  await mark(p, 'driving');
  await p.keyboard.up('w');
  await p.keyboard.press('Escape');
  await p.locator('.ct-retire').waitFor();
  await mark(p, 'pause');
  await p.locator('.ct-retire').click();
  await p.locator('.ct-result[data-verdict=fault] .ct-go').waitFor();
  await p.waitForFunction(() => document.activeElement?.classList.contains('ct-go'));
  assert.equal(await p.locator('.ct-report tbody tr').count(), 8);
  assert.equal(await p.locator('.drive-meter:visible').count(), 0);
  await mark(p, 'result');
  // Leave time for the native result sound and animation to resolve.
  await p.waitForTimeout(1200);
  await p.locator('.ct-result .ct-leave').click();
  await p.locator('.ct-back').waitFor();
  await mark(p, 'return');
  await p.locator('.ct-back').click();
  await p.locator('.title-track').waitFor();
  await mark(p, 'home');
  await p.waitForTimeout(650);
}

async function shoot(p: Page, url: string) {
  const proof = await uncachedNavigations(p, url);
  assert(proof);
  const errors: string[] = [];
  p.on('pageerror', (e) => {
    errors.push(e.message);
    console.log('page', e.message);
  });
  await p.addInitScript(({ key, value }) => localStorage.setItem(key, value), {
    key: SETTINGS_KEY,
    value: JSON.stringify({
      ...DEFAULT_SETTINGS,
      graphics: 'quality',
      muted: false,
      mix: { ...DEFAULT_SETTINGS.mix, radio: 0 },
    }),
  });
  await p.goto(url + '?seed=71');
  await p.locator('.title-track').waitFor();
  const client = await p.context().newCDPSession(p);
  const captures: [number, string][] = [];
  client.on('Page.screencastFrame', ({ metadata, data, sessionId }) => {
    const id = String(captures.length).padStart(6, '0') + '.jpg';
    writeFileSync(join(frames, id), Buffer.from(data, 'base64'));
    captures.push([metadata.timestamp! * 1000, id]);
    void client.send('Page.screencastFrameAck', { sessionId }).catch(() => {});
  });
  await client.send('Page.startScreencast', {
    format: 'jpeg',
    quality: 94,
    maxWidth: viewport.width,
    maxHeight: viewport.height,
  });
  await p.evaluate('{const __name=f=>f;(' + recordMix + ')()}');
  await p.waitForFunction(() => window.take.log.some(([, k]) => k === 'audio'));
  let complete = false;
  try {
    await trip(p);
    complete = true;
  } catch (err) {
    console.log((await p.locator('body').innerText()).slice(0, 650));
    await mark(p, 'error');
    throw err;
  } finally {
    await client.send('Page.stopScreencast');
    const { log, data } = await p.evaluate(() => window.take.finish());
    const audio = Buffer.from(data, 'base64');
    writeFileSync(join(dir, 'mix.webm'), audio);
    writeFileSync(join(dir, 'cuts.json'), JSON.stringify(captures) + '\n');
    console.log(log.map(([, event, detail]) => [event, detail]));
    const roster = mixedField(route).roster;
    const meta = {
      complete,
      log,
      roster,
      viewport,
      chrome: p.context().browser()?.version(),
      audio: hash(audio),
      errors,
      receipt: await proof(),
    };
    writeFileSync(join(dir, 'session.json'), JSON.stringify(meta) + '\n');
    if (complete) {
      assert.deepEqual(errors, []);
      assert(log.some(([, event]) => event === 'mixer'));
      assert(!log.some(([, event]) => event === 'error'));
    }
  }
}
const browser = await chromium.launch({ channel: 'chrome' });
const site = await productionSite();
try {
  const page = await browser.newPage({ viewport, deviceScaleFactor: 1 });
  page.setDefaultTimeout(19000);
  await shoot(page, site.url);
} finally {
  await browser.close();
  await site.close();
}
