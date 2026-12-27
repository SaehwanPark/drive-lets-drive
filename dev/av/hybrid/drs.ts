import { game, session } from '../cars/browser';
import { mkdirSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { join } from 'node:path';
import { boards } from '../boards';
const [folder, model] = process.argv.slice(2);
assert(folder && (model === 'one' || model === 'evo'));
mkdirSync(folder, { recursive: true });
await session('flap', async (open) => {
  const page = await open();
  const car = await game(page, model);
  const rows = [];
  for (const [label, ticks, brake] of [
    ['open', model === 'one' ? 910 : 752, false],
    ['closed', 2, true],
  ] as const) {
    const data = await car.evaluate(
      (g, { ticks, brake }) => {
        g.drive(ticks, brake);
        return g.detail();
      },
      { ticks, brake },
    );
    console.log(label, data.tick, data.drag, data.targetDrag, data.speed);
    await page.screenshot({ path: join(folder, label + '.jpg'), quality: 97 });
    assert(
      data.drag !== undefined &&
        data.targetDrag &&
        Math.abs(data.drag + (brake ? 0.37 : 0.035)) < 0.0001 &&
        data.drag === -data.targetDrag,
    );
    assert(data.vents?.length === (model === 'one' ? 10 : 1));
    assert.equal(data.targetVent, brake ? (model === 'one' ? 0.49 : 0.105) : 0);
    assert(data.vents.every((v) => v === -data.targetVent!));
    rows.push(data);
  }
  await car.evaluate((g) => g.finish());
  writeFileSync(join(folder, 'angles.json'), JSON.stringify(rows));
});
await boards(join(folder, 'comparison'), [
  { refs: [0, 3], samples: [join(folder, 'open.jpg'), join(folder, 'closed.jpg')] },
]);
