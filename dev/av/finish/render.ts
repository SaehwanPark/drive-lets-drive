import { mkdirSync, writeFileSync } from 'node:fs';
import { session } from '../cars/browser';
import type { bench, Sample } from './lab';
import type { TimeOfDay } from '../../../src/shared/phase2-types';

const [dir, ...styles] = process.argv.slice(2);
if (!dir || !styles.length) throw Error('output and studies required');
const times: TimeOfDay[] = ['midday', 'evening_rush', 'late_night'];
const samples: Sample[] = ['r32', 'nsx'];
await session('finish', async (open) => {
  for (const style of styles)
    for (const id of samples)
      for (const stage of times) {
        if (style.startsWith('reverse') && stage !== 'evening_rush') continue;
        const lamp = style.startsWith('signal');
        if (lamp && (id !== 'nsx' || stage === 'evening_rush')) continue;
        if (style.startsWith('pulse') && stage !== 'late_night') continue;
        const page = await open(style.endsWith('gl'));
        page.on('console', (e) => {
          if (e.type() === 'error') console.error(e.text().slice(0, 400));
        });
        const game = await page.evaluateHandle(
          async ({ src, id, stage, style }): ReturnType<typeof bench> =>
            (await import(src)).bench(id, stage, style),
          { src: '/dev/av/finish/lab.ts', id, stage, style },
        );

        const folder = dir + '/' + style + '/' + id + '/' + stage;
        mkdirSync(folder, { recursive: true });
        if (style.startsWith('pulse')) {
          const data = await game.evaluate((g) => g.pulse());
          writeFileSync(folder + '/pulse.json', JSON.stringify(data, null, 2) + '\n');
          console.log(data.map((s) => s.colors.map((c) => Math.round(c[1]!))));
        } else if (lamp) {
          const media = await game.evaluate((g) => g.lamp());
          for (const [name, pic] of Object.entries(media))
            writeFileSync(
              folder + '/' + name + (name.endsWith('main') ? '.png' : '.jpg'),
              Buffer.from(pic, 'base64'),
            );
        } else {
          const { photos, meta } = await game.evaluate((g) => g.follow());
          for (const [name, frame] of Object.entries(photos)) {
            const ext = ['side', 'rear', 'inside', 'driver'].includes(name) ? '.jpg' : '.png';
            writeFileSync(folder + '/' + name + ext, Buffer.from(frame, 'base64'));
          }
          writeFileSync(folder + '/meta.json', JSON.stringify(meta, null, 2) + '\n');
        }
        await game.evaluate((g) => g.close());
        await page.close();
        console.log(folder);
      }
});
