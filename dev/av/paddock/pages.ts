import type { Page } from 'playwright';
import { SAVE_KEY } from '../../../src/progression-store';
import { SETTINGS_KEY } from '../../../src/settings-store';
import { DEFAULT_SETTINGS } from '../../../src/shared/driver-settings';
import { createInitialProgression } from '../../../src/shared/progression';
import { VEHICLE_PRESET_ORDER } from '../../../src/shared/presets';
import { join } from 'node:path';
import { mkdirSync, writeFileSync } from 'node:fs';
export async function visit(page: Page, en = false, muted = true) {
  const root = new URL('/?seed=71', page.url()).href;
  await page.addInitScript(
    ({ saved, settings, key, id }) => {
      if (!localStorage.getItem(key)) {
        localStorage.setItem(key, JSON.stringify(saved));
        localStorage.setItem(id, JSON.stringify(settings));
      }
    },
    {
      saved: {
        ...createInitialProgression('ff_compact', 9380),
        license: 'issued',
        ownedVehicleIds: VEHICLE_PRESET_ORDER,
      },
      settings: { ...DEFAULT_SETTINGS, graphics: 'quality', language: en ? 'en' : 'ko', muted },
      key: SAVE_KEY,
      id: SETTINGS_KEY,
    },
  );
  await page.goto(root);
  await page.locator('.title-track').waitFor();
}
export async function photo(page: Page, dir: string, tag: string, area = 'body') {
  mkdirSync(dir, { recursive: true });
  const meta = await page.evaluate(async (area) => {
    await document.fonts.ready;
    const a = document.querySelector<HTMLElement>(area)!;
    const roles = Array.from(a.querySelectorAll<HTMLElement>('[role=img], [data-car]')).map(
      (el) => [el.getAttribute('aria-label'), el.dataset.car, el.getBoundingClientRect().toJSON()],
    );
    return {
      roles,
      text: a.innerText,
      size: [innerWidth, innerHeight, devicePixelRatio],
      height: [a.clientHeight, a.scrollHeight],
    };
  }, area);
  await page.screenshot({ path: join(dir, tag + '.jpg'), quality: 95 });
  writeFileSync(join(dir, tag + '.json'), JSON.stringify(meta) + '\n');
  console.log(tag, meta.height);
}
export async function panels(p: Page, dir: string) {
  await p.locator('.title-track').click();
  await p.locator('.ct-menu').waitFor();
  await photo(p, dir, 'solo', '.ct-menu');
  await p.locator('.ct-battle').click();
  await p.locator('.ct-pair').waitFor();
  await photo(p, dir, 'battle', '.ct-menu');
  await p.locator('.ct-back').click();
  await p.locator('.title-pass').click();
  await p.locator('.mp-car').waitFor();
  await photo(p, dir, 'pass', '.mp-menu');
  await p.keyboard.press('Escape');
  await p.locator('.title-city').click();
  await p.locator('.title-garage').click();
  await p.locator('.hud-garage-modal').waitFor();
  await photo(p, dir, 'garage', '.hud-garage-modal');
}
