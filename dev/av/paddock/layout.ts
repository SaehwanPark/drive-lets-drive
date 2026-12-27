import { session } from '../cars/browser';
import { visit, photo } from './pages';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
const root = process.argv[2]!;
const mask = `
.ct-selects select[title],.ct-opponent-car,.ct-pair-cars strong,.mp-car,.mp-opponent,.mp-stage strong,.ct-bay-car,.hud-vehicle-top strong,.hud-garage-section:nth-child(2) h3{color:transparent!important}
`;
const fix = process.argv[3] === 'fix';
await session('paddock', async (open) => {
  for (const style of fix ? ['cut', 'floor'] : ['line', 'side']) {
    const page = await open();
    page.setDefaultTimeout(11000);
    await visit(page, fix, false);
    await page.addStyleTag({
      content:
        mask +
        (style === 'line'
          ? ''
          : readFileSync(new URL('./' + style + '.css', import.meta.url), 'utf8')),
    });
    const dir = join(root, style);
    const take = async (tag: string, scope: string) => {
      await page.evaluate(async () => {
        const files = new Set(
          Array.from(document.querySelectorAll('.ct-showroom')).map((el) =>
            getComputedStyle(el).backgroundImage.slice(5, -2),
          ),
        );
        for (const url of files) {
          const img = new Image();
          img.src = url;
          await img.decode();
        }
        await Promise.all(
          document
            .getAnimations()
            .filter((a) => a.effect?.getTiming().iterations === 1)
            .map((a) => a.finished.catch(() => undefined)),
        );
      });
      await photo(page, dir, tag, scope);
    };
    await page.locator('.title-track').click();
    await page.locator('.ct-menu').waitFor();
    await page
      .locator('.ct-routes button')
      .nth(fix ? 2 : 1)
      .click();
    await page.locator('.ct-selects select[title]').selectOption(fix ? 'rr_targa' : 'evo');
    await take('solo', '.ct-menu');
    await page.locator('.ct-battle').click();
    await page.locator('.ct-format').selectOption('open');
    await page.locator('.ct-opponent-car').selectOption(fix ? 'one' : 'r32');
    await take('battle', '.ct-menu');
    await page.locator('.ct-back').click();
    await page.locator('.title-pass').click();
    await page.locator('.mp-rule').selectOption('classic');
    await page.locator('.mp-car').selectOption(fix ? 'fr_grand' : 'nsx');
    await page.locator('.mp-opponent').selectOption(fix ? 'gt3' : 'gc8');
    await take('pass', '.mp-screen');
    await page.keyboard.press('Escape');
    await page.locator('.title-city').click();
    await page.locator('.title-garage').click();
    await page
      .locator('.hud-vehicle-card')
      .nth(fix ? 3 : 6)
      .click();
    await take('garage', '.hud-garage-modal');
    await page.close();
  }
});
