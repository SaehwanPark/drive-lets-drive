import { session } from '../cars/browser';
import { installClock, saveKey } from '../../browser/keyboard';
import { createInitialProgression } from '../../../src/shared/progression';
import { DEFAULT_SETTINGS } from '../../../src/shared/driver-settings';
import { SETTINGS_KEY } from '../../../src/settings-store';
import assert from 'node:assert/strict';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
const root = process.argv[2]!;
const dir = join(root, 'center');
mkdirSync(dir, { recursive: true });
const progress = JSON.stringify(createInitialProgression('ff_compact', 875));
await session('paddock', async (open) => {
  const page = await open();
  const url = new URL('/', page.url()).href;
  await page.addInitScript(installClock, 50);
  await page.addInitScript(
    ({ saveKey, progress, key, settings }) => {
      if (!localStorage.getItem(saveKey)) localStorage.setItem(saveKey, progress);
      localStorage.setItem(key, settings);
    },
    {
      saveKey,
      progress,
      key: SETTINGS_KEY,
      settings: JSON.stringify({
        ...DEFAULT_SETTINGS,
        language: 'ko',
        graphics: 'quality',
        muted: false,
      }),
    },
  );
  const states: {
    mode: string;
    label: string;
    section: string | null | undefined;
    guide: string | undefined;
    dialog: string | undefined;
    storage: string | null;
    size: number[];
  }[] = [];
  for (const mode of ['practice', 'skills']) {
    if (process.argv[3] && process.argv[3] !== mode) continue;
    await page.goto(url + '?center=' + mode + '&skip=1');
    await page.locator('.dc').waitFor({ state: 'attached' });
    const keys = (series: string[]) => page.evaluate((keys) => window.replayKeys(keys), series);
    const read = async (label: string) => {
      const row = await page.evaluate(
        (key) => ({
          section: document.querySelector('.dc')?.getAttribute('data-section'),
          guide: document.querySelector<HTMLElement>('.dc-guide')?.innerText,
          dialog: document.querySelector<HTMLElement>('.dc-panel h1')?.innerText,
          storage: localStorage.getItem(key),
          size: [innerWidth, innerHeight, devicePixelRatio],
        }),
        saveKey,
      );
      assert.equal(row.storage, progress);
      assert.deepEqual(row.size, [1440, 900, 1]);
      console.log(mode, label, row.section, row.guide, row.dialog);
      await page.screenshot({ path: join(dir, label + '.jpg'), quality: 95 });
      states.push({ mode, label, ...row });
    };
    await keys(['']);
    await page.keyboard.press('w');
    if (mode === 'practice') {
      await keys(Array(12).fill('W'));
      await read('free');
      assert.equal(await page.locator('.dc-guide strong').count(), 0);
    } else {
      for (let j = 0; j < 7 && !(await page.locator('.dc-panel').count()); j++)
        await keys(Array(20).fill('W'));
      await read('fault');
      assert.match(states.at(-1)!.dialog ?? '', /제한 속도/);
    }
    await page.keyboard.press('r');
    await keys(['']);
    await read(mode + '-reset');
    assert.equal(states.at(-1)!.section, 'launch');
    assert(!states.at(-1)!.dialog);
    assert.equal(await page.locator('.dc-guide strong').count(), Number(mode === 'skills'));
    writeFileSync(
      join(root, mode + '.json'),
      JSON.stringify(
        states.filter((x) => x.mode === mode),
        null,
        2,
      ) + '\n',
    );
  }
  await page.close();
});
