import { createHash } from 'node:crypto';
import { session } from '../cars/browser';
import type { route } from './route';
import assert from 'node:assert/strict';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Plugin } from 'vite';

const [root, stage, ...plans] = process.argv.slice(2) as [string, string, ...string[]];
const gl = process.argv.includes('--gl');
const hold = process.argv.includes('--hold');
const id = hold ? 'nsx' : 'r32';
const shot = process.argv.includes('--short');
const block = process.argv.includes('--block');
const keys = (up: boolean) =>
  hold
    ? up
      ? [2040, 2017, 1992, 1984, 1978, 1944, 1922]
      : [1908, 1942, 1965, 1978, 1986, 2028]
    : up
      ? shot
        ? [2020, 1990, 1985]
        : [2044, 2020, 2000, 1990, 1986, 1981, 1976, 1940, 1918]
      : shot
        ? [1909, 1940, 1971]
        : [1909, 1940, 1956, 1971, 1976, 1981, 1987, 2005, 2020];
const study = stage === 'meadow';
const files = Object.fromEntries(
  study
    ? plans
        .filter((n) => !n.startsWith('--'))
        .map((n) => {
          const file = readFileSync(join(root, 'implementation', 'masonry', 'packed.glb'));
          return [
            n,
            {
              bend: {
                path: 'av/haruna/bend.glb',
                bytes: file.length,
                sha256: createHash('sha256').update(file).digest('hex'),
              },
            },
          ];
        })
    : [],
);
const plugin: Plugin = {
  name: 'compare-cut',
  enforce: 'pre',
  transform(code, id) {
    if (study && id.endsWith('/src/renderer/haruna-kit.ts')) {
      return code.replace(
        /import media from .*haruna-media.json';/,
        'const media=(' + JSON.stringify(files) + ')[document.body.dataset.cut];',
      );
    }
    if (study && id.endsWith('/src/renderer/haruna-cut.ts'))
      return code.replace(
        /const cliff\s*=\s*false;/,
        "const cliff=document.body.dataset.cut==='bluff';",
      );
    if (stage !== 'design' || !id.endsWith('/src/renderer/circuit-landscape.ts')) return;
    const ref = 'skyline?.canopy(stands);';
    assert(code.includes(ref));
    return (
      "import {mock} from '/dev/av/cut/design.ts';\n" +
      code.replace(ref, 'mock(track,field,stands,scene,resources);' + ref)
    );
  },
};
await session(
  'haruna',
  async (open) => {
    for (const plan of plans.filter((p) => !p.startsWith('--'))) {
      const dir = join(root, stage, plan);
      mkdirSync(dir, { recursive: true });
      for (const up of [false, true])
        for (const night of [false, true]) {
          const page = await open(gl);
          if (study)
            await page.route('**/av/haruna/*.glb', (r) =>
              r.fulfill({ path: join(root, 'implementation', 'masonry', 'packed.glb') }),
            );
          if (block) await page.route('**/av/haruna/*.glb', (r) => r.fulfill({ status: 404 }));
          const game = await page.evaluateHandle(
            async ({ path, plan, up, id }): ReturnType<typeof route> => {
              document.body.dataset.cut = plan;
              return (await import(path)).route(up, id);
            },
            { path: '/dev/av/cut/route.ts', plan, up, id },
          );
          const folder = join(
            dir,
            (gl ? 'gl-' : '') + id + '-' + (up ? 'up' : 'down') + '-' + (night ? 'night' : 'day'),
          );
          mkdirSync(folder, { recursive: true });
          for (const k of keys(up)) {
            const { jpg, meta } = await game.evaluate((r, [k, night]) => r.still(k, night), [
              k,
              night,
            ] as const);
            assert.equal(meta.fitted, study || (stage === 'final' && !block));
            assert.equal(meta.backend, gl ? 'WebGPU→WebGL2' : 'WebGPU');
            const file = join(folder, k + '.json');
            if (stage !== 'before') {
              const ref = JSON.parse(
                readFileSync(
                  join(
                    root,
                    'before',
                    'road',
                    folder.slice(dir.length + 1).replace('gl-', ''),
                    k + '.json',
                  ),
                  'utf8',
                ),
              );
              assert.deepEqual(meta.trace, ref.trace);
              assert.deepEqual(meta.eye, ref.eye);
            }
            writeFileSync(file, JSON.stringify(meta));
            writeFileSync(join(folder, k + '.jpg'), Buffer.from(jpg, 'base64'));
          }
          console.log(folder, keys(up).length);
          await game.evaluate((r) => r.close());
          await page.close();
        }
    }
  },
  [plugin],
);
