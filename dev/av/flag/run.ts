import { session } from '../cars/browser';
import { gunzipSync } from 'node:zlib';
import { readFileSync, mkdirSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import type { stage } from './scenes';
import type { Point } from '../gp/grid';
const [root, labels, shots, lang] = process.argv.slice(2);
const points: Record<string, Point> = JSON.parse(
  gunzipSync(readFileSync('docs/data/av/73b/stills.json.gz')).toString(),
);
const specimen = { brake: points.brake!, exit: points.exit!, pit: points.pit! };
await session('chequer', async (open) => {
  const p = await open();
  p.setDefaultTimeout(13500);
  const game = await p.evaluateHandle(
    async ({ path, specimen, en }): ReturnType<typeof stage> =>
      (await import(path)).stage(specimen, en),
    { path: '/dev/av/flag/scenes.ts', specimen, en: lang === 'en' },
  );
  for (const plan of labels!.split(',')) {
    const dir = join(root!, plan);
    mkdirSync(dir, { recursive: true });
    const file = new URL('./' + plan + '.css', import.meta.url);
    const css = existsSync(file)
      ? await p.addStyleTag({ content: readFileSync(file, 'utf8') })
      : null;
    for (const key of shots!.split(',')) {
      const meta = await game.evaluate((app, { key, plan }) => app.show(key, plan), { key, plan });
      const ui = await p.evaluate(() => {
        const boxes: Record<string, unknown> = {};
        for (const el of Array.from(
          document.querySelectorAll<HTMLElement>(
            '.meter-status,.meter-digits,.ct-result section,.ct-report,.clean-status,.ct-go,.ct-clock,.route-map,.ct-result button',
          ),
        )) {
          boxes[el.className || el.innerText] = {
            bbox: el.getBoundingClientRect().toJSON(),
            display: getComputedStyle(el).display,
            visibility: getComputedStyle(el).visibility,
            text: el.innerText,
          };
        }
        return boxes;
      });
      await p.screenshot({ path: join(dir, key + '.jpg'), quality: 95 });
      writeFileSync(join(dir, key + '.json'), JSON.stringify({ ...meta, ui }) + '\n');
    }
    if (css)
      await css.evaluate((el) => {
        el.parentNode?.removeChild(el);
      });
    console.log(plan, shots);
  }
  await game.evaluate((app) => app.close());
  await p.close();
});
