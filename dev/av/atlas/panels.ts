import { chromium, type Page } from 'playwright';
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';
import { join } from 'node:path';
import { mkdirSync } from 'node:fs';
import { boards } from '../boards';
import { photo } from '../paddock/pages';

const [dir, stage] = process.argv.slice(2);
assert(dir && stage);
const browser = await chromium.launch({ channel: 'chrome' });
const pairs: Parameters<typeof boards>[1] = [];
const errors: string[] = [];
const p: Page = await browser.newPage({
  viewport: { width: 1440, height: 900 },
  deviceScaleFactor: 1,
});
p.on('pageerror', (e) => errors.push(e.message));
p.setDefaultTimeout(6000);
async function shot(plan: string, name: string) {
  const folder = join(dir!, plan);
  mkdirSync(folder, { recursive: true });
  await p.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all(
      Array.from(document.images)
        .filter((x) => x.offsetWidth > 0)
        .map((x) => x.decode()),
    );
  });
  await photo(p, folder, name);
  return join(folder, name + '.jpg');
}
try {
  if (stage === 'design') {
    for (const name of ['nose', 'edge']) {
      const [x, y] = ['bench', 'field'];
      const files: string[] = [];
      for (const plan of [x!, y!]) {
        await p.goto(pathToFileURL(join(dir, plan, name + '.html')).href);
        files.push(await shot(plan, name));
      }
      pairs.push({ refs: name === 'nose' ? [0, 2] : [1, 6], samples: [files[0]!, files[1]!] });
    }
  }
  if (stage === 'works') {
    for (const [name, settings, refs] of [
      ['back', 'car=fr_grand&at=2', [0, 4]],
      ['night', 'car=ae86&at=6', [1, 5]],
    ] as const) {
      const files: string[] = [];
      for (const plan of ['stage', 'focus']) {
        await p.goto(pathToFileURL('docs/data/av/76a/index.html').href + '?hide=1&' + settings);
        if (plan === 'focus') {
          await p.addStyleTag({ path: 'dev/av/atlas/focus.css' });
          await p
            .locator('.photo')
            .evaluateAll((els) => els.forEach((el, i) => el.setAttribute('data-show', 'AB'[i]!)));
        }
        await p.locator('[data-panel=B] .audio button').first().click();
        await p.waitForFunction(() =>
          document.querySelector<HTMLElement>('[data-panel=B]')?.style.getPropertyValue('--played'),
        );
        files.push(await shot(plan, name));
      }
      pairs.push({ refs: [...refs], samples: [files[0]!, files[1]!] });
    }
  }
  if (stage === 'fix') {
    for (const [name, settings, peer, refs] of [
      ['light', 'car=idr&at=4', 'evo', [0, 3]],
      ['dark', 'car=nsx&at=7', 'r32', [7, 5]],
    ] as const) {
      const files: string[] = [];
      for (const plan of ['window', 'fill']) {
        await p.goto(pathToFileURL('docs/data/av/76a/index.html').href + '?hide=1&' + settings);
        const id = await p
          .locator('#album')
          .evaluate(
            (el, peer) =>
              JSON.parse(el.textContent!).cars.findIndex((car: { id: string }) => car.id === peer),
            peer,
          );
        await p.selectOption('#peer', String(id));
        await p.addStyleTag({ path: 'dev/av/atlas/' + plan + '.css' });
        await p.locator('[data-panel=A] .audio button').first().click();
        await p.waitForFunction(() =>
          document.querySelector<HTMLElement>('[data-panel=A]')?.style.getPropertyValue('--played'),
        );
        files.push(await shot(plan, name));
      }
      pairs.push({ refs: [...refs], samples: [files[0]!, files[1]!] });
    }
  }
  if (stage === 'live') {
    // One denied play, then the same control must open the linked archived WAV.
    await p.addInitScript(() => {
      const play = HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play = function () {
        HTMLMediaElement.prototype.play = play;
        return Promise.reject(new DOMException('blocked', 'NotAllowedError'));
      };
    });
    await p.goto(pathToFileURL('docs/data/av/76a/index.html').href);
    await p.click('#summary');
    const matrix = await shot('final', 'answers');
    const cells = p.locator('button[data-row="16"][data-col="12"]');
    assert.equal(await cells.innerText(), '2');
    await cells.click();
    assert.equal(await p.locator('img').count(), 0);
    const first = p.locator('[data-panel=A] .audio button').first();
    await first.click();
    await p.waitForSelector('#status:not(:empty)');
    await first.click();
    await p.waitForFunction(() =>
      document.querySelector<HTMLElement>('[data-panel=A]')?.style.getPropertyValue('--played'),
    );
    assert.equal(await p.locator('#status').innerText(), '');
    await p.click('[data-mode=paired]');
    assert.equal(await p.locator('.audio [aria-pressed=true]').count(), 0);
    await p.click('#reverse');
    assert.match(await p.locator('[data-panel=A] h2').innerText(), /Nexis/);
    assert.match(await p.locator('[data-panel=B] .answers').innerText(), /불일치/);
    const pair = await shot('final', 'one');
    await p.click('[data-mode=visual]');
    await p.click('[data-test="16"]');
    assert.equal(await p.locator('[data-clip]').count(), 0);
    await p.click('#mask');
    const hidden = await shot('final', 'cover');
    pairs.push(
      { refs: [0, 2], samples: [pair, hidden] },
      { refs: [10, 6], samples: [matrix, pair] },
    );
  }
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}
if (pairs.length) await boards(join(dir, stage), pairs);
