import { session } from '../cars/browser';
import type { route } from './route';
import assert from 'node:assert/strict';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';

const [root, stage, ...plans] = process.argv.slice(2) as [string, string, ...string[]];
const gl = process.argv.includes('--gl');
const hold = process.argv.includes('--hold');
const id = hold ? 'nsx' : 'r32';
assert.equal(stage, 'shade');
const keys = (up: boolean) =>
  hold
    ? up
      ? [2040, 2017, 1992, 1984, 1978, 1944, 1922]
      : [1908, 1942, 1965, 1978, 1986, 2028]
    : up
      ? [2044, 2020, 2000, 1990, 1986, 1981, 1976, 1940, 1918]
      : [1909, 1940, 1956, 1971, 1976, 1981, 1987, 2005, 2020];

const file = readFileSync('public/av/haruna/bend.glb');
const damaged = Buffer.from(file);
damaged.writeUInt8(damaged[8192]! ^ 1, 8192);
const hash = (b: Buffer) => createHash('sha256').update(b).digest('hex');

await session(
  'haruna',
  async (open) => {
    for (const up of [false, true])
      for (const night of [false, true]) {
        const page = await open(gl);
        let active = '',
          requests = 0;
        await page.route('**/av/haruna/*.glb', (r) => {
          requests++;
          if (active === 'fallback') return r.fulfill({ status: 404 });
          if (active === 'damage') return r.fulfill({ body: damaged });
          return r.continue();
        });
        for (const plan of plans.filter((n) => !n.startsWith('--'))) {
          assert(['short', 'inset'].includes(plan));
          active = plan;
          await page.evaluate((plan) => (document.body.dataset.shade = plan), plan);
          requests = 0;
          const game = await page.evaluateHandle(
            async ({ path, up, id }): ReturnType<typeof route> =>
              (await import(path)).route(up, id),
            { path: '/dev/av/cut/route.ts', up, id },
          );
          assert.equal(requests, 1);
          const name =
            (gl ? 'gl-' : '') + id + '-' + (up ? 'up' : 'down') + '-' + (night ? 'night' : 'day');
          const dir = join(root, stage, plan, name);
          mkdirSync(dir, { recursive: true });
          for (const k of plan === 'damage' ? [up ? 1986 : 1976] : keys(up)) {
            const { jpg, meta } = await game.evaluate((r, [k, night]) => r.still(k, night), [
              k,
              night,
            ] as const);
            assert.equal(meta.fitted, plan !== 'damage');
            assert.equal(meta.backend, gl ? 'WebGPU→WebGL2' : 'WebGPU');
            const ref = JSON.parse(
              readFileSync(
                join(root, 'before', 'road', name.replace('gl-', ''), k + '.json'),
                'utf8',
              ),
            );
            assert.deepEqual(meta.trace, ref.trace);
            assert.deepEqual(meta.eye, ref.eye);
            assert.equal(meta.patches, 4);
            assert(meta.mask.all.road.length > 0);
            writeFileSync(
              join(dir, k + '.json'),
              JSON.stringify({
                ...meta,
                requests,
                media: plan === 'fallback' ? 404 : hash(plan !== 'damage' ? file : damaged),
              }),
            );
            writeFileSync(join(dir, k + '.jpg'), Buffer.from(jpg, 'base64'));
          }
          console.log(name, plan);
          await game.evaluate((r) => r.close());
          assert.equal(await page.locator('#canvas-root canvas').count(), 0);
        }
        await page.close();
      }
  },
  [
    {
      name: 'mirror-study',
      enforce: 'pre',
      transform(src, path) {
        if (path.endsWith('/haruna-cut.ts'))
          return src
            .replace(
              "rail.add('Rail', fit);",
              `rail.add('Rail', inset?(x,y,z)=>fit(x,y-Math.min(x*0.38,y*0.07),z):fit);`,
            )
            .replace(
              'offset(p, edge(p, 4) + x, h, z)',
              `offset(p, edge(p, 4) + (inset?x+Math.max(0,0.495-x)*0.67:Math.max(x,0.385)),h,z)`,
            )
            .replace(
              'const { geo: slope',
              "const inset=document.body.dataset.shade==='inset';const { geo: slope",
            );
        if (path.endsWith('/haruna-hills.ts'))
          return src.replace(
            'stands[kind].push({ center: c, size: [w, h, w]',
            `if(side===-1&&valleyBend(i)){
    if(document.body.dataset.shade==='inset'){rng.range(0,6.28);return;}
    h=Math.min(h,0.64);w=Math.min(w,1.23);
  }
  stands[kind].push({ center: c, size: [w, h, w]`,
          );
      },
    },
  ],
);
