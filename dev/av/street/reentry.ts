import assert from 'node:assert/strict';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { SAVE_KEY } from '../../../src/progression-store';
import { SETTINGS_KEY } from '../../../src/settings-store';
import { DEFAULT_SETTINGS } from '../../../src/shared/driver-settings';
import { createInitialProgression } from '../../../src/shared/progression';
import { VEHICLE_PRESETS } from '../../../src/shared/presets';
import { session } from '../cars/browser';
import { boards } from '../boards';

const folder = process.argv[2];
assert(folder);
mkdirSync(folder, { recursive: true });
const cars = ['fr_coupe', 'fr_grand'] as const;
const seed = {
  ...createInitialProgression(),
  license: 'issued',
  ownedVehicleIds: ['ff_compact', ...cars],
};
const settings = {
  ...DEFAULT_SETTINGS,
  graphics: 'quality',
  mix: { ...DEFAULT_SETTINGS.mix, radio: 0 },
};

await session(
  'reentry',
  async (open) => {
    const page = await open();
    const url = new URL('/', page.url());
    url.searchParams.set('seed', '71');
    const photos: string[] = [];
    page.on('response', (r) => {
      if (r.url().includes('.glb')) console.log(r.status(), new URL(r.url()).pathname);
    });
    const rows: unknown[] = [];
    // Only observe worklet construction. Don't replace audio, the vehicle
    // loader, the renderer or the city clock. Start with a new local profile.
    await page.addInitScript(
      ({ key, config, vehicles, prefs }) => {
        if (!localStorage.getItem(key)) {
          localStorage.setItem(key, JSON.stringify(vehicles));
          localStorage.setItem(config, JSON.stringify(prefs));
        }
        window.AudioWorkletNode = new Proxy(window.AudioWorkletNode, {
          construct(target, args: ConstructorParameters<typeof AudioWorkletNode>) {
            const node = Reflect.construct(target, args) as AudioWorkletNode;
            const id = args[2]?.processorOptions?.id;
            if (args[1] === 'drive-pulses' && (id === 'fr_coupe' || id === 'fr_grand')) {
              document.documentElement.dataset.motor = id;
              document.documentElement.dataset.rate = String(args[0].sampleRate);
            }
            return node;
          },
        });
      },
      { key: SAVE_KEY, config: SETTINGS_KEY, vehicles: seed, prefs: settings },
    );
    const choose = async (id: (typeof cars)[number]) => {
      const card = page
        .locator('.hud-vehicle-card.is-owned')
        .filter({ hasText: VEHICLE_PRESETS[id].name });
      await card.click();
      await page
        .locator('.hud-vehicle-card.is-active')
        .filter({ hasText: VEHICLE_PRESETS[id].name })
        .waitFor();
      await page.keyboard.press('Escape');
      console.log('switched', id);
    };
    const enter = async () => {
      await page.locator('.title-drive').click();
      await page.locator('.hud-call-card').waitFor();
    };
    const store = async (id: (typeof cars)[number], phase: string) => {
      await page.waitForFunction(
        (id) =>
          document.documentElement.dataset.motor === id &&
          document.documentElement.dataset.body === id,
        id,
        { timeout: 12000 },
      );
      await page.waitForFunction(() => document.fonts.status === 'loaded');
      const meta = await page.evaluate(
        async ({ key, cfg }) => {
          for (let i = 0; i < 12; i++) await new Promise(requestAnimationFrame);
          const canvas = document.querySelector<HTMLCanvasElement>('#canvas-root canvas');
          return {
            owned: JSON.parse(localStorage.getItem(key)!).activeVehicleId,
            graphics: JSON.parse(localStorage.getItem(cfg)!).graphics,
            gpu: !!canvas?.getContext('webgpu'),
            motor: document.documentElement.dataset.motor,
            rate: Number(document.documentElement.dataset.rate),
          };
        },
        { key: SAVE_KEY, cfg: SETTINGS_KEY },
      );
      assert.deepEqual(meta, { owned: id, graphics: 'quality', gpu: true, motor: id, rate: 48000 });
      rows.push({ phase, ...meta });
      const file = join(folder, phase + '.jpg');
      await page.screenshot({ path: file, quality: 95 });
      photos.push(file);
      console.log(phase, meta);
    };
    try {
      await page.goto(url.href);
      await page.locator('.title-city').click();
      await page.locator('.title-garage').click();
      await choose(cars[0]);
      await enter();
      await store(cars[0], 'start');
      await page.keyboard.press('g');
      await choose(cars[1]);
      await store(cars[1], 'switch');
      await page.reload();
      await page.locator('.title-city').click();
      await enter();
      await store(cars[1], 'resume');
    } catch (e) {
      console.log(
        await page.evaluate(() => [
          document.documentElement.dataset.motor,
          document.documentElement.dataset.body,
          document.body.innerText.slice(0, 400),
          performance
            .getEntriesByType('resource')
            .filter((e) => e.name.includes('.glb'))
            .map((e) => new URL(e.name).pathname),
        ]),
      );
      throw e;
    }
    writeFileSync(join(folder, 'trip.json'), JSON.stringify(rows, null, 2) + '\n');
    await boards(join(folder, 'comparison'), [
      { refs: [1, 2], samples: [photos[0]!, photos[1]!] },
      { refs: [0, 6], samples: [photos[0]!, photos[2]!] },
    ]);
  },
  [
    {
      name: 'observe-installed-body',
      enforce: 'pre',
      transform(code, file) {
        if (!file.endsWith('/src/renderer/vehicle-parts.ts')) return;
        const mark = 'film.apply();';
        assert(code.includes(mark));
        return code.replace(mark, mark + ' document.documentElement.dataset.body=expected;');
      },
    },
  ],
);
