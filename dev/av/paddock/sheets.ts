import { session } from '../cars/browser';
import { createHash } from 'node:crypto';
import { join } from 'node:path';
import { writeFileSync } from 'node:fs';
import { VEHICLE_PRESET_ORDER } from '../../../src/shared/presets';
import { sports, legends, fleet } from '../../../src/shared/fleet';
import type { plates } from '../../circuit/studio';

const sheets = { cars: VEHICLE_PRESET_ORDER, sports, legends };
const done = new Set<string>();
await session('paddock', async (open) => {
  const p = await open();
  for (const [group, ids] of Object.entries(sheets)) {
    const { webp, ...proof } = await p.evaluate(
      async ({ path, ids }): ReturnType<typeof plates> => (await import(path)).plates(ids, 'tail'),
      { path: '/dev/circuit/studio.ts', ids },
    );
    for (const { id, slot, sha256 } of proof.rows) {
      if (done.has(sha256) || ids.at(slot) !== id)
        throw Error('Wrong car at ' + group + ' / ' + slot);
      done.add(sha256);
    }
    if (!webp.startsWith('data:image/webp;base64,')) throw Error('Missing sheet');
    const data = Buffer.from(webp.split(',')[1]!, 'base64');
    writeFileSync('public/circuits/' + group + '.webp', data);
    const sha256 = createHash('sha256').update(data).digest('hex');
    writeFileSync(
      join(process.argv[2]!, group + '.json'),
      JSON.stringify({ sha256, ...proof }) + '\n',
    );
    console.log(group, ids.length, sha256.slice(0, 10));
  }
  if (done.size !== fleet.length) throw Error('Missing car');
  await p.close();
});
