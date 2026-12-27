import { session } from '../cars/browser';
import { installPad } from '../../circuit/gamepad';
import { visit, photo } from './pages';
import type { Page } from 'playwright';
import { join } from 'node:path';
import { mkdirSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { carName, type CarId } from '../../../src/shared/fleet';

const dir = join(process.argv[2]!, 'whole');
mkdirSync(dir, { recursive: true });
async function observe(page: Page) {
  await page.addInitScript(() => {
    const events: unknown[][] = [];
    Object.assign(window, { events });
    const play = HTMLMediaElement.prototype.play;
    const pause = HTMLMediaElement.prototype.pause;
    HTMLMediaElement.prototype.play = function () {
      if (this.src.includes('/ignition/')) {
        const id = this.src.split('/').at(-1)!;
        events.push(['request', id, this.volume]);
        this.addEventListener('playing', () => events.push(['play', id]), { once: true });
        this.addEventListener('ended', () => events.push(['end', id]), { once: true });
        this.addEventListener('error', () => events.push(['error', id]), { once: true });
      }
      return play.call(this);
    };
    HTMLMediaElement.prototype.pause = function () {
      if (this.src.includes('/ignition/'))
        events.push(['stop', this.src.split('/').at(-1)!, this.currentTime]);
      pause.call(this);
    };
  });
}
const history = (p: Page) =>
  p.evaluate(() => Reflect.get(window, 'events') as (string | number)[][]);
async function wait(p: Page, kind: string, id: CarId, count = 1) {
  await p.waitForFunction(
    ({ kind, id, count }) =>
      (Reflect.get(window, 'events') as string[][]).filter(
        (a) => a[0] === kind && a[1] === id + '.ogg',
      ).length >= count,
    { kind, id, count },
  );
}
async function selected(p: Page, sel: string, id: CarId) {
  const car = p.locator(sel);
  assert.equal(await car.getAttribute('data-car'), id);
  assert.equal(await car.getAttribute('aria-label'), carName(id));
}
async function finish(p: Page, key: string) {
  const events = await history(p);
  writeFileSync(join(dir, key + '-events.json'), JSON.stringify(events) + '\n');
  console.log(key, events);
  await p.close();
}

async function city(p: Page) {
  await visit(p, false, false);
  const garage = async () => {
    await p.locator('.title-garage').click();
    await p.locator('.garage-bay').waitFor();
  };
  await p.locator('.title-city').click();
  await garage();
  const note = p.locator('.car-start-note');
  await p.route('**/ignition/ff_compact.ogg', (route) => route.abort(), { times: 1 });
  await note.click();
  await p.getByRole('button', { name: '재시도' }).waitFor();
  await note.click();
  await wait(p, 'play', 'ff_compact');
  await p.locator('.hud-vehicle-card').nth(6).click();
  await wait(p, 'stop', 'ff_compact', 2);
  await selected(p, '.garage-bay .ct-showroom', 'rr_targa');
  await p.locator('.hud-garage-header-right button').click();
  await garage();
  await photo(p, dir, 'garage', '.hud-garage-modal');
  await note.click();
  await wait(p, 'play', 'rr_targa');
  await note.click();
  await wait(p, 'stop', 'rr_targa');
  await p.locator('.hud-garage-header-right button').click();
  await p.locator('.title-drive').click();
  await wait(p, 'play', 'rr_targa', 2);
  await p.keyboard.down('w');
  await wait(p, 'stop', 'rr_targa', 2);
  await p.keyboard.up('w');
  await photo(p, dir, 'shift');
  await finish(p, 'mouse');
}

async function circuit(p: Page) {
  const pad = await installPad(p);
  await visit(p, true, false);
  await p.locator('.title-track').click();
  await p.locator('.ct-race').click();
  await p.locator('.ct-format').selectOption('open');
  await p.locator('.ct-count').selectOption('8');
  await p.locator('#entry-1').selectOption('evo');
  await selected(p, '.ct-entry-list div:has(> #entry-1) .ct-showroom', 'evo');
  await photo(p, dir, 'grid', '.ct-menu');
  await p.locator('.ct-battle').click();
  await p.locator('.ct-format').selectOption('open');
  await p.locator('.ct-opponent-car').selectOption('r32');
  await selected(p, '.ct-pair-cars>div+div .ct-showroom', 'r32');
  await photo(p, dir, 'battle', '.ct-menu');
  await p.locator('.ct-disciplines button').first().click();
  await p.locator('.ct-roster button').last().click();
  await p.locator('.ct-selects select[title]').selectOption('gt3');
  await p.locator('.car-next').focus();
  await pad.tap(0);
  await selected(p, '.ct-bay .ct-showroom', 'idr');
  await photo(p, dir, 'solo', '.ct-menu');
  await pad.tap(13); // down from quick step to the audio preview
  assert(await p.locator('.car-start-note').evaluate((el) => el === document.activeElement));
  await pad.tap(0);
  await wait(p, 'play', 'idr');
  await pad.tap(9);
  await wait(p, 'stop', 'idr');
  await p.locator('.ct-live').waitFor();
  assert.match((await p.locator('.ct-clock').getAttribute('aria-label'))!, /Volt ID-X/);
  await wait(p, 'play', 'idr', 2);
  await pad.hold(7, 1);
  await wait(p, 'stop', 'idr', 2);
  await pad.hold(7, 0);
  await photo(p, dir, 'launch', '.ct-live');
  await pad.tap(11);
  await p.locator('.ct-sound[aria-pressed="true"]').waitFor();
  await pad.tap(8);
  await selected(p, '.ct-bay .ct-showroom', 'idr');
  await finish(p, 'pad');
}

async function pass(p: Page) {
  await visit(p, false, true);
  await p.keyboard.press('h');
  await p.locator('.mp-rule').selectOption('classic');
  await p.locator('.mp-car').selectOption('ae86');
  await p.locator('.mp-opponent').selectOption('one');
  await selected(p, '.mp-challenger .ct-showroom', 'one');
  await p.locator('.car-next').focus();
  await p.keyboard.press('Enter');
  await selected(p, '.mp-deck .ct-showroom', 'nsx');
  assert(await p.locator('.mp-paddock .car-start-note').isDisabled());
  await photo(p, dir, 'pass', '.mp-screen');
  await p.locator('.mp-rule').selectOption('solo');
  await p.locator('.mp-menu .mp-go').focus();
  await p.keyboard.press('Enter');
  await p.locator('.mp-route').waitFor();
  assert.equal(await p.locator('.mp-route').getAttribute('aria-label'), carName('nsx'));
  await p.keyboard.down('w');
  await p.keyboard.up('w');
  await photo(p, dir, 'climb', '.mp-hud');
  assert.deepEqual(await history(p), []);
  await p.keyboard.press('Escape');
  await p.locator('.mp-stop .mp-tabs button').last().focus();
  await p.keyboard.press('Enter');
  await selected(p, '.mp-deck .ct-showroom', 'nsx');
  await finish(p, 'key');
}

const actions = { city, circuit, pass };
await session('paddock', async (open) => {
  for (const [name, action] of Object.entries(actions)) {
    if (!process.argv.slice(3).includes(name)) continue;
    const p = await open();
    await observe(p);
    p.setDefaultTimeout(13000);
    try {
      await action(p);
    } catch (err) {
      console.log(name, await history(p), (await p.locator('body').innerText()).slice(-200));
      throw err;
    }
  }
});
