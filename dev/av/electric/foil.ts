// The 1.98.0 919 is a negative control, never inserted in the reference table.
import { game, session } from '../cars/browser';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
const out = process.argv[2]!;
mkdirSync(out, { recursive: true });
await session('foil', async (open) => {
  const page = await open();
  const g = await game(page, 'evo', 0, false, false, false);
  const { picture, mask } = await g.evaluate((z) => z.chase(342, 18));
  for (const [name, data] of [
    ['image', picture],
    ['mask', mask],
  ] as const)
    writeFileSync(join(out, 'foil-' + name + '.png'), Buffer.from(data, 'base64'));
  await g.evaluate((z) => z.finish());
});
