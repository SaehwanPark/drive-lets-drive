import { session } from '../cars/browser';
import { route } from './input';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
const dir = process.argv[2]!;
for (const label of process.argv.slice(3)) {
  await session(
    'contacts',
    async (open) => {
      const page = await open();
      const audio = await page.evaluate(
        async ({ src, data }): Promise<string> => (await import(src)).listen(data),
        { src: '/dev/av/contact/listen.ts', data: route(dir) },
      );
      writeFileSync(join(dir, label + '.f32'), Buffer.from(audio, 'base64'));
      console.log(label, audio.length);
    },
    [
      {
        name: 'contact-response',
        enforce: 'pre',
        load(id) {
          if (label === 'modal' && id.endsWith('/src/audio/panel-impact.ts'))
            return "export * from '/dev/av/contact/modal.ts'";
          if (label === 'follower' && id.endsWith('/src/audio/contact-sound.ts'))
            return "export * from '/dev/av/contact/follower.ts'";
        },
      },
    ],
  );
}
