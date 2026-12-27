import { session } from '../cars/browser';
import { mkdirSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { fleet, type CarId } from '../../../src/shared/fleet';
import type { fire } from './start';
const root = join(process.argv[2]!, 'starter'),
  study: CarId[] = ['ff_compact', 'idr', 'r32'];
const experiment = process.argv[3] === 'study';
mkdirSync(root, { recursive: true });
const modes: ('installed' | 'resonant')[] = experiment ? ['installed', 'resonant'] : ['installed'];
await session('paddock', async (open) => {
  const page = await open();
  for (const id of experiment ? study : fleet) {
    if (existsSync(join(root, id + '.json'))) continue;
    const { data, ...meta } = await page.evaluate(
      async ({ src, id, modes }): ReturnType<typeof fire> => (await import(src)).fire(id, modes),
      { src: '/dev/av/paddock/start.ts', id, modes },
    );
    for (const [name, b64] of Object.entries(data))
      writeFileSync(join(root, id + '-' + name + '.f32'), Buffer.from(b64, 'base64'));
    writeFileSync(join(root, id + '.json'), JSON.stringify(meta) + '\n');
    console.log(id, meta.actual, meta.speed.toFixed(2));
  }
  await page.close();
});
