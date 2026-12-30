import assert from 'node:assert/strict';
import { mkdtempSync, rmSync, readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { chromium, type Page } from 'playwright';
import { build } from 'vite';
import { archived, installPersonal } from './previous';
import { sample } from './restart-page';
import { parseTrack } from '../../src/shared/circuit/track';
import { storedLap, replayBinding } from '../../src/circuit-store';
import { encodeGhost } from '../../src/shared/circuit/ghost';
import { previousId, productId } from '../../src/shared/storage-keys';
import original from '../../src/data/generated/guide-limits.json';
import { SETTINGS_KEY } from '../../src/settings-store';
import { SAVE_KEY } from '../../src/progression-store';

async function snapshot(page: Page) {
  return page.evaluate(() => window.snapshot());
}
const built = await build({
  configFile: false,
  logLevel: 'error',
  publicDir: false,
  build: {
    write: false,
    lib: { entry: 'dev/drive/restart-page.ts', name: 'fixture', formats: ['iife'] },
  },
});
const bundle = Array.isArray(built) ? built[0]! : built;
if (Array.isArray(bundle) || !('output' in bundle) || bundle.output[0].type !== 'chunk')
  throw Error('bundle');
const code = bundle.output[0].code;
const oldGC8 = JSON.parse(
  execFileSync('git', ['show', '6991b5c6^:src/data/generated/mountain-limits.json'], {
    encoding: 'utf8',
  }),
).gc8;
assert(oldGC8.physics === 5 && oldGC8.version === 1 && oldGC8.launch > 0);
assert.deepEqual([original.road, original.legends, original.setup], [3, 4, 1]);
const oldGuides = [
  ...(['ff_exec', 'awd_hatch', 'one'] as const).map((car) => {
    const table = original.profiles[`${car}:Sport`];
    return {
      car,
      physics: car === 'one' ? original.legends : original.road,
      version: original.setup,
      lateral: table.lateral[0],
      braking: table.braking[0],
      launch: table.launch[0],
    };
  }),
  {
    car: 'gc8',
    physics: oldGC8.physics,
    version: oldGC8.version,
    lateral: oldGC8.lateral,
    braking: oldGC8.braking,
    launch: oldGC8.launch,
  },
];
for (const guide of oldGuides)
  assert(guide.lateral?.length && guide.braking?.length && guide.launch! > 0);
const storage = JSON.parse(
  gunzipSync(readFileSync('docs/data/drive/61a/saves.json.gz')).toString(),
)[2].storage;
const seed: Record<string, string> = {
  [SETTINGS_KEY]: storage[previousId + ':settings:v1'],
  [SAVE_KEY]: storage[previousId + ':progression:v1'],
  'other:unrelated': 'keep',
};
for (const suffix of [':mountain-rivals:v1', ':trophies:v1:gp:ff_exec'])
  seed[previousId + suffix] = storage[previousId + suffix];
const rows = archived().filter(
  (x) =>
    x.key.startsWith(
      previousId + (x.car === 'gc8' || x.car === 'awd_hatch' ? ':mountain:' : ':lap:gp:'),
    ) && ['gc8', 'awd_hatch', 'one', 'ff_exec'].includes(x.car),
);
assert.equal(rows.length, 4);
for (const course of ['gp', 'haruna'] as const) {
  const track = parseTrack(
    JSON.parse(readFileSync('public/circuits/' + course + '.json', 'utf8')),
    course,
  );
  const key =
    previousId +
    (course === 'gp'
      ? ':lap:gp:1:5:sports:gc8:1:Sport'
      : ':mountain:haruna:1:forward:full:one:legends:1:Sport:4:100:100:100') +
    ':keyboard:100:75';
  const { lap, ghost } = sample(track.length, course === 'gp' ? 210 : 450, 99);
  rows.push({
    ...rows[0]!,
    car: course === 'gp' ? 'gc8' : 'one',
    bound: true,
    key,
    record: storedLap(key, lap),
    bytes: Buffer.from(encodeGhost(ghost, replayBinding(key, lap))).toString('base64'),
  });
}
const dir = mkdtempSync(join(tmpdir(), 'drive-79e-'));
const origin = 'http://127.0.0.1:47891/';
async function open() {
  const ctx = await chromium.launchPersistentContext(dir, {
    channel: 'chrome',
    args: ['--mute-audio'],
    viewport: { width: 1440, height: 900 },
    deviceScaleFactor: 1,
    serviceWorkers: 'block',
  });
  try {
    await ctx.route('**/*', (route) => {
      const url = route.request().url();
      if (url === origin)
        return route.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><title>isolated</title>',
        });
      for (const name of ['gp', 'haruna'])
        if (url === origin + 'circuits/' + name + '.json')
          return route.fulfill({ path: 'public/circuits/' + name + '.json' });
      return route.abort();
    });
    const page = ctx.pages()[0] ?? (await ctx.newPage());
    await page.goto(origin);
    await page.addScriptTag({ content: code });
    return { page, ctx };
  } catch (e) {
    await ctx.close();
    throw e;
  }
}
try {
  const first = await open();
  const { before, after, archive, written } = await (async () => {
    try {
      const page = first.page;
      assert.deepEqual(await snapshot(page), {});
      await page.evaluate((s) => {
        for (const [k, v] of Object.entries(s)) localStorage.setItem(k, v);
      }, seed);
      await installPersonal(page, rows);
      const before = await snapshot(page);
      assert.equal(Object.keys(before).length, 17);
      const archive = await page.evaluate(() => window.probe('archive'));
      assert.deepEqual(await snapshot(page), before);
      const written = await page.evaluate(() => window.probe('write'));
      assert.deepEqual(
        written.rows.map((r) => [r.car, r.physics, r.version]),
        [
          ['ff_exec', 17, 2],
          ['gc8', 8, 2],
          ['one', 16, 4],
          ['awd_hatch', 18, 2],
          ['gc8', 8, 2],
          ['one', 16, 4],
        ],
      );
      const after = await snapshot(page);
      for (const [k, v] of Object.entries(before)) assert.equal(after[k], v, k);
      const added = Object.keys(after).filter((k) => !(k in before));
      assert.equal(added.length, 14);
      assert(
        added.includes(productId + ':mountain-rivals:v2:haruna:1:keyboard:100:75:gc8:8:2:evo6:8:3'),
      );
      assert(added.includes(productId + ':trophies:v2:gp:ff_exec:17:2'));
      for (const row of written.rows)
        assert(before[row.old] && before[previousId + '-replays/laps/' + row.old]);

      for (const row of written.rows)
        assert(added.includes(row.key) && added.includes(productId + '-replays/laps/' + row.key));
      return { before, after, archive, written };
    } finally {
      await first.ctx.close();
    }
  })();
  const second = await open();
  try {
    assert.deepEqual(await snapshot(second.page), after);
    const restarted = await second.page.evaluate(() => window.probe('restart'));
    assert.deepEqual(restarted, written);
    assert.deepEqual(await snapshot(second.page), after);
    console.log(
      JSON.stringify(
        {
          oldGuides,
          before,
          added: Object.fromEntries(Object.entries(after).filter(([k]) => !(k in before))),
          archive,
          restarted,
        },
        null,
        2,
      ),
    );
  } finally {
    await second.ctx.close();
  }
} finally {
  rmSync(dir, { recursive: true, force: true });
}
