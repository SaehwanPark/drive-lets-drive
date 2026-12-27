import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { createServer } from 'vite';
import { join } from 'node:path';
import { writeFileSync } from 'node:fs';
import { combinations } from './session';

declare const track: HTMLAudioElement;
const server = await createServer({
  server: { hmr: false, watch: null, host: '127.0.0.1' },
  logLevel: 'error',
  cacheDir: 'node_modules/.vite-night-player',
  optimizeDeps: { entries: ['dev/av/night/reader.html'] },
});
await server.listen();
const browser = await chromium.launch({ channel: 'chrome' });
const result = [];
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  page.setDefaultTimeout(10000);
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(err.message));
  let block = true;
  await page.route('**/r32-1/off/drive.wav', async (route) => {
    if (block) {
      block = false;
      await route.abort();
    } else await route.continue();
  });
  await page.goto(server.resolvedUrls!.local[0]! + 'dev/av/night/reader.html');
  const toggle = page.locator('#toggle');
  await page.locator('#notice').filter({ hasText: '자료를 열지 못했습니다.' }).waitFor();
  assert(await toggle.isDisabled());
  const checks = async () => {
    await page.locator('#toggle:enabled').waitFor();
    await page.waitForFunction(
      () => document.querySelector('video')!.readyState >= 2 && track.readyState >= 2,
    );
  };
  for (const [id, leader] of [combinations[1], combinations[0], combinations[3], combinations[2]]) {
    const role = id + '-' + leader;
    await page.locator('[data-key="' + role + '"]').click();
    await checks();
    for (const [hud, music] of [
      [false, false],
      [true, false],
      [true, true],
      [false, true],
    ] as const) {
      await page.locator('#hud').setChecked(hud);
      await checks();
      await page.locator('#music').setChecked(music);
      await checks();
      const at = music ? (hud ? 1340 : 1050) : hud ? 780 : 530;
      await page.locator('#line').fill(String(at));
      await page.waitForFunction((t) => {
        const v = document.querySelector('video')!;
        return (
          !v.seeking &&
          !track.seeking &&
          Math.abs(v.currentTime - t / 60) < 0.02 &&
          Math.abs(track.currentTime - t / 60) < 0.02
        );
      }, at);
      await toggle.click();
      await page.waitForFunction(
        (t) => !track.paused && document.querySelector('video')!.currentTime > t / 60 + 0.18,
        at,
      );
      await toggle.click();
      const data = await page.evaluate(() => {
        const v = document.querySelector('video')!;
        return {
          width: v.videoWidth,
          height: v.videoHeight,
          movie: v.src.split('/').slice(-3).join('/'),
          audio: track.src.split('/').slice(-3).join('/'),
          at: v.currentTime,
          delta: Math.abs(v.currentTime - track.currentTime),
          paused: v.paused && track.paused,
          error: document.querySelector('#notice')?.textContent,
        };
      });
      assert.equal(data.movie, role + '/' + (hud ? 'on' : 'off') + '/review.mp4');
      assert.equal(data.audio, role + '/' + (music ? 'on' : 'off') + '/drive.wav');
      assert(
        data.width === 1440 &&
          data.height === 900 &&
          data.paused &&
          !data.error &&
          data.delta < 0.085,
        JSON.stringify(data),
      );
      result.push(data);
      console.log(role, hud, music, data.delta);
    }
  }
  assert.deepEqual(errors, []);
  assert.equal(result.length, 16);
  writeFileSync(
    join(process.argv[2]!, 'playback.json'),
    JSON.stringify({ result, blocked: !block, errors }),
  );
} finally {
  await browser.close();
  await server.close();
}
