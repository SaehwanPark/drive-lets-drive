import { writeFileSync } from 'node:fs';
import { session } from '../cars/browser';
import type { swap } from './drive';

await session('street', async (open) => {
  const page = await open();
  const result = await page.evaluate(
    async (path): ReturnType<typeof swap> => (await import(path)).swap(),
    '/dev/av/street/drive.ts',
  );
  writeFileSync(process.argv[2]!, JSON.stringify(result) + '\n');
  console.log(result);
});
