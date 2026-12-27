import { session, game } from '../cars/browser';
import { boards } from '../boards';
import { strict as assert } from 'node:assert';
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { VEHICLE_PRESET_ORDER } from '../../../src/shared/presets';

// Reuse this one camera strip for every listening decision. Audio is
// read-only, so advancing it must not alter the displayed state.
const [base, ...cars] = process.argv.slice(2);
assert(base);
await session('street', async (open) => {
  for (const name of cars) {
    const id = VEHICLE_PRESET_ORDER.find((v) => v === name);
    assert(id);
    const dir = join(base, id, 'audio', 'cue');
    mkdirSync(dir, { recursive: true });
    const { trace, shifts } = JSON.parse(
      gunzipSync(readFileSync(join(dir, '../before/stock.json.gz'))).toString(),
    );
    const cut = 2 * Math.floor(shifts[0] / 2);
    const page = await open();
    const live = await game(page, id);
    const frames = [];
    let prev = 0;
    for (const [tick, label] of [
      [cut - 2, 'attack'],
      [cut + 4, 'shift'],
      [638, 'pedal'],
      [738, 'coast'],
      [770, 'return'],
    ] as const) {
      const status = await live.evaluate(
        (g, { elapsed, pedal }) => {
          g.drive(elapsed, false, 0, pedal);
          return g.shot('sync');
        },
        { elapsed: tick - prev, pedal: tick === 738 ? 0 : 1 },
      );
      assert(
        status.tick === tick &&
          status.gear === trace[tick - 1][5] &&
          status.rpm === trace[tick - 1][6],
      );
      if (tick !== 638) {
        await page.screenshot({ path: join(dir, label + '.jpg'), quality: 95 });
        frames.push({ label, tick, gear: status.gear, rpm: status.rpm, speed: status.speed });
      }
      prev = tick;
    }
    const answer = await live.evaluate((g) => g.finish());
    assert.deepEqual(
      answer.trace,
      trace.slice(0, prev).map((row: number[]) => row.slice(0, 8)),
    );
    writeFileSync(join(dir, 'frames.json'), JSON.stringify(frames));
    await page.close();
    await boards(join(dir, 'comparison'), [
      { refs: [1, 3], samples: [join(dir, 'attack.jpg'), join(dir, 'shift.jpg')] },
      { refs: [0, 6], samples: [join(dir, 'coast.jpg'), join(dir, 'return.jpg')] },
    ]);
    console.log(id, cut, answer.backend);
  }
});
