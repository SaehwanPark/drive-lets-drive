import { mkdirSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import { isCar } from '../../../src/shared/fleet';
import { boards } from '../boards';
import { game, session } from './browser';
import type { road } from './road';

type Change = Awaited<ReturnType<Awaited<ReturnType<typeof road>>['switchCar']>>;

const folder = process.env.DRIVE_VIEWS_DIR,
  car = process.argv[2];
assert(folder && isCar(car));
const root = join(folder, 'wheels');
mkdirSync(root, { recursive: true });
const standard = !process.argv.includes('--archive-both');
const inputs = standard ? [3075] : [2595, 3075, 2607];
await session('wheel', async (open) => {
  const rows = [];
  const comparisons = [];
  for (const at of inputs) {
    const page = await open();
    const g = await game(page, car, at);
    const samples: string[] = [];
    for (const mode of ['local', 'plane']) {
      const data = await g.evaluate((l, x) => l.stage(x), mode === 'plane');
      const path = join(root, mode + at + '.jpg');
      await page.screenshot({ path, quality: 97 });
      samples.push(path);
      rows.push({ at, mode, ...data });
      console.log(
        at,
        mode,
        data.patches,
        data.miss.map((x) => +(x * 1000).toFixed(3)),
      );
    }
    await g.evaluate((l) => l.finish());
    await page.close();
    comparisons.push({
      refs: [at === 3075 ? 0 : 1, at === 2607 ? 6 : 3] as [number, number],
      samples: samples as [string, string],
    });
  }
  writeFileSync(join(root, 'slopes.json'), JSON.stringify(rows, null, 2) + '\n');
  await boards(join(root, 'comparison'), comparisons);
  for (const gl of standard ? [false] : [false, true]) {
    const page = await open(gl);
    let failures = 0;
    await page.route('**/av/cars/' + car + '.glb', async (route) => {
      const r = await route.fetch();
      const data = await r.body();
      if (!failures++) data[32] = data[32]! ^ 128;
      await route.fulfill({ response: r, body: data });
    });
    const g = await game(page, car, 0, false, true);
    const fallback = await g.evaluate((l) => l.stage(false));
    await page.screenshot({ path: join(root, 'lost' + gl + '.jpg'), quality: 96 });
    const drive = await g.evaluate(async (l) => {
      l.drive(342);
      return l.shot('driver');
    });
    assert(!fallback.body && !drive.modelSeat && drive.inside && drive.speed > 0);
    const recover = await g.evaluate((l) => l.retry());
    assert(
      recover.modelSeat && recover.wheelTurn === recover.expectTurn && recover.tick === drive.tick,
    );
    const stage = await g.evaluate((l) => l.shot('stop'));
    assert(stage.body && stage.brake && stage.grounded === 4);
    await page.screenshot({ path: join(root, 'restored' + gl + '.jpg'), quality: 96 });
    // The standard recovery case ends once the original cockpit and lamps
    // are back. Old two-backend archives also exercised a garage round trip.
    const swap: { next: Change; again: Change } | undefined = standard
      ? undefined
      : await g.evaluate(
          async (l, id) => ({
            next: await l.switchCar('fr_coupe'),
            again: await l.switchCar(id),
          }),
          car,
        );
    if (swap)
      assert(
        swap.next.id === 'fr_coupe' &&
          !swap.next.modelSeat &&
          swap.again.id === car &&
          swap.again.modelSeat,
      );
    const { trace, shifts, backend } = await g.evaluate((l) => l.finish());
    assert.equal(backend, gl ? 'WebGPU→WebGL2' : 'WebGPU');
    const result = {
      fallback,
      drive,
      recover,
      stage,
      ...swap,
      trace,
      shifts,
      backend,
      requests: failures,
    };
    writeFileSync(join(root, (gl ? 'gl' : 'gpu') + '.json.gz'), gzipSync(JSON.stringify(result)));
    console.log('recovered', backend, trace.length, failures);
    await page.close();
  }
});
