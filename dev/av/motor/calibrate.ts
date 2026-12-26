import { session } from '../cars/browser';
import type { dynamometer } from './dyno';
import { writeFileSync } from 'node:fs';

await session('motor', async (open) => {
  const page = await open();
  for (const primary of [true, false]) {
    const bytes = await page.evaluate(
      async ({ src, primary }): ReturnType<typeof dynamometer> =>
        (await import(src)).dynamometer(primary),
      { src: '/dev/av/motor/dyno.ts', primary },
    );
    writeFileSync(
      process.argv[2] + '/' + (primary ? 'main' : 'backup') + '.pcm',
      Buffer.from(bytes, 'base64'),
    );
  }
});
