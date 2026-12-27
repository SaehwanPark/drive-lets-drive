import { session } from '../cars/browser';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
await session('contacts', async (open) => {
  const page = await open();
  await page.route('**/audio/circuit-impact.ogg', (r) => r.fulfill({ status: 404 }));
  const result = await page.evaluate(
    async (src) => (await import(src)).guide(),
    '/dev/av/contact/guide.ts',
  );
  console.log(result);
  writeFileSync(join(process.argv[2]!, 'absent.json'), JSON.stringify(result, null, 2) + '\n');
});
