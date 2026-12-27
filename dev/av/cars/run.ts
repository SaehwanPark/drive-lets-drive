import { createServer } from 'vite';
import { chromium, type JSHandle } from 'playwright';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import assert from 'node:assert/strict';
import { hash } from '../../mountain/site';
import { sweep } from './lift';
import { boards } from '../boards';
import type { studio, View } from './studio';
import type { road } from './road';
import { isCar, type CarId } from '../../../src/shared/fleet';

const [id, stage, ...options] = process.argv.slice(2);
const base = process.env.DRIVE_VIEWS_DIR;
assert(base && isCar(id) && stage);
const gl = options.includes('--gl');
const seat = options.includes('--seat');
// Static proposals need only their changed angles. Do not stage a drive for
// a sheet-metal comparison or repeat the external views for a cockpit edit.
const form = options.includes('--form');
const coach = options.includes('--coach');
const shape: View[] =
  stage === 'bead' || stage === 'surface'
    ? ['nose', 'turn']
    : stage === 'mould'
      ? ['front', 'side', 'back']
      : stage === 'press'
        ? ['nose', 'back', 'brake']
        : stage === 'arch'
          ? ['turn', 'front', 'side']
          : stage === 'tail' || stage === 'sill'
            ? ['back', 'side', 'stripe', 'brake']
            : stage === 'design'
              ? ['front', 'side', 'back', 'outline', 'stripe']
              : ['nose', 'back', 'stripe', 'turn', 'side', 'brake'];
const choices = options.filter((item) => !item.startsWith('--'));
const dir = join(base, stage);
const files = new Map<string, Buffer>();
for (const name of choices)
  if (!['legacy', 'live', 'coupe', 'skycrest', 'trueno'].includes(name))
    files.set('/study/' + name + '.glb', readFileSync(join(dir, name, id + '.glb')));
// 1.103.0 already had a pilot mesh in the player's coupe slot.
if (id === 'fr_coupe' && choices.includes('legacy'))
  files.set('/study/legacy.glb', readFileSync('public/av/pilot/coupe.glb'));
if (choices.includes('skycrest'))
  files.set('/study/skycrest.glb', readFileSync('public/av/cars/r32.glb'));
if (choices.includes('live'))
  files.set('/study/live.glb', readFileSync('public/av/cars/' + id + '.glb'));
if (choices.includes('coupe'))
  files.set('/study/coupe.glb', readFileSync('public/av/pilot/coupe.glb'));
const server = await createServer({
  cacheDir: 'node_modules/.vite-studio',
  logLevel: 'error',
  optimizeDeps: { entries: ['dev/av/cars/studio.ts', 'dev/av/cars/road.ts'] },
  server: { hmr: false, watch: null, host: '127.0.0.1' },
  plugins: [
    {
      name: 'car-study',
      configureServer(server) {
        server.middlewares.use((req, res, next) => {
          const file = files.get(req.url!);
          if (!file) return next();
          res.setHeader('content-type', 'model/gltf-binary');
          res.end(file);
        });
      },
    },
  ],
});
await server.listen();
const browser = await chromium.launch({ channel: 'chrome' });
const folder = (n: string) => join(dir, n + (gl ? '-gl' : ''));
let recorded: number[][] | undefined;
try {
  for (const name of choices) {
    const dst = folder(name);
    mkdirSync(dst, { recursive: true });
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    const errors: string[] = [];
    page.on('pageerror', (e) => errors.push(e.message));
    page.on('console', (m) => {
      if (m.type() === 'error') console.log(m.text().slice(0, 275));
    });
    if (gl)
      await page.addInitScript(() => Object.defineProperty(navigator, 'gpu', { value: undefined }));
    await page.goto(server.resolvedUrls!.local[0]! + 'dev/av/chase/index.html');
    await page.evaluate(() => {
      const base = document.createElement('base');
      base.href = '/';
      document.head.append(base);
    });
    const file = files.has('/study/' + name + '.glb') ? '/study/' + name + '.glb' : '';
    const car: CarId =
      name === 'coupe' ? 'fr_coupe' : name === 'skycrest' ? 'r32' : name === 'trueno' ? 'ae86' : id;
    const photos: Record<string, string> = {};
    let actuation: ReturnType<typeof sweep> | undefined;
    if (!seat) {
      const lab: JSHandle<Awaited<ReturnType<typeof studio>>> = await page.evaluateHandle(
        async ({ car, file, gl, src }): ReturnType<typeof studio> =>
          (await import(src)).studio(car, file, gl),
        { car, file, gl, src: '/dev/av/cars/studio.ts' },
      );
      for (const view of (form || coach
        ? shape
        : stage === 'window'
          ? ['side', 'stripe', 'back']
          : ['front', 'side', 'back', 'brake', 'stripe', 'outline', 'nose', 'turn']) as View[]) {
        const data = Buffer.from(await lab.evaluate((l, v) => l.draw(v), view), 'base64');
        writeFileSync(join(dst, view + '.jpg'), data);
        photos[view] = hash(data);
      }
      actuation =
        ['actuator', 'pivot'].includes(stage) || (id === 'ae86' && stage === 'clearance')
          ? sweep(name)
          : undefined;
      if ((car === 'nsx' || car === 'ae86') && file && (actuation || stage === 'final')) {
        for (const [label, view, sample] of [
          ['rise', 'nose', 13],
          ['return', 'front', 26],
          ['open', 'nose', 211],
          ['dawn', 'front', 511],
        ] as const) {
          const lift = actuation?.[sample]?.lift ?? (sample === 211 ? 1 : 0.5);
          if (!actuation && label !== 'open' && label !== 'return') continue;
          const photo = await lab.evaluate(
            (l, { view, lift }) => l.draw(view, undefined, false, false, lift),
            { view, lift },
          );
          const bytes = Buffer.from(photo, 'base64');
          writeFileSync(join(dst, label + '.jpg'), bytes);
          photos[label] = hash(bytes);
        }
      }
      await lab.evaluate((l) => l.dispose());
    }
    if (form) {
      assert(!gl && !seat && !coach && file && stage !== 'final');
      assert.deepEqual(errors, []);
      writeFileSync(
        join(dst, 'shots.json.gz'),
        gzipSync(JSON.stringify({ form: true, photos, source: hash(files.get(file)!) })),
      );
      await page.close();
      continue;
    }
    const game: JSHandle<Awaited<ReturnType<typeof road>>> = await page.evaluateHandle(
      async ({ car, file, live, src }): ReturnType<typeof road> =>
        (await import(src)).road(car, file, live),
      { car, file, live: name === 'live' || name === 'coupe', src: '/dev/av/cars/road.ts' },
    );
    const rows = [];
    if (seat || coach || stage === 'window') await game.evaluate((g) => g.drive(342));
    const labels: string[] =
      seat || coach || stage === 'window'
        ? ['driver', 'steer']
        : ['launch', 'grid', 'road', 'driver', 'wide', 'stop', 'hood', 'cockpit', 'steer'];
    for (const label of labels) {
      const data = await game.evaluate((g, x) => g.shot(x), label);
      const bytes = await page.screenshot({ path: join(dst, label + '.jpg'), quality: 96 });
      photos[label] = hash(bytes);
      rows.push({ label, ...data });
      assert.equal(data.body, !!file);
    }
    const { trace, shifts, backend } = await game.evaluate((g) => g.finish());
    if (car === id) {
      if (recorded) assert.deepEqual(trace, recorded);
      recorded = trace;
    }
    assert.equal(backend, gl ? 'WebGPU→WebGL2' : 'WebGPU');
    assert.deepEqual(errors, []);
    writeFileSync(
      join(dst, 'shots.json.gz'),
      gzipSync(
        JSON.stringify({
          photos,
          cabinStudy: coach || seat || undefined,
          actuation,
          rows,
          trace,
          shifts,
          backend,
          source: file && hash(files.get(file)!),
        }),
      ),
    );
    console.log(name, backend, trace.length, (rows[2] ?? rows[0])!.speed, rows.at(-1)!.grounded);
    await page.close();
  }
} finally {
  await browser.close();
  await server.close();
}
if (choices.length === 2) {
  const labels = form
    ? shape
    : coach
      ? stage === 'fascia' && id === 'ff_exec'
        ? ['nose', 'back', 'stripe', 'turn', 'steer']
        : ['nose', 'back', 'stripe', 'turn', 'driver', 'steer']
      : seat
        ? ['driver', 'steer']
        : stage === 'window'
          ? id === 'rr_targa'
            ? ['driver', 'steer']
            : ['side', 'stripe', 'driver', 'steer']
          : stage === 'fascia'
            ? ['nose', 'stripe', 'back', 'brake', 'driver', 'steer']
            : id === 'ae86' && stage === 'clearance'
              ? ['front', 'side', 'back', 'turn', 'stripe', 'road', 'stop']
              : stage === 'seams'
                ? ['nose', 'back', 'stripe', 'turn', 'road', 'stop']
                : ['deck', 'tail'].includes(stage)
                  ? ['back', 'brake', 'road', 'stop', 'stripe', 'side']
                  : ['actuator', 'pivot'].includes(stage)
                    ? ['nose', 'rise', 'return', 'open', 'dawn']
                    : options.includes('--interior')
                      ? ['driver', 'wide', 'cockpit', 'steer']
                      : ['front', 'side', 'back', 'brake', 'road', 'stop'];
  await boards(
    join(dir, gl ? 'comparison-gl' : 'comparison'),
    labels.map((v, i) => ({
      refs:
        id === 'ae86' && stage === 'clearance'
          ? ([
              [7, 6],
              [1, 3],
              [0, 6],
              [1, 2],
              [7, 6],
              [0, 3],
              [1, 2],
            ][i] as [number, number])
          : ([
              [7, 6],
              [1, 3],
              [0, 6],
              [1, 2],
              [0, 3],
              [7, 2],
              [1, 2],
            ][i] as [number, number]),
      samples: choices.map((c) => join(folder(c), v + '.jpg')) as [string, string],
    })),
  );
}
