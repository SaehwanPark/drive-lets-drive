import { chromium, type Page, type JSHandle } from 'playwright';
import { createServer, type PluginOption } from 'vite';
import { type CarId } from '../../../src/shared/fleet';
import type { road } from './road';

export async function session(
  cache: string,
  work: (open: (gl?: boolean) => Promise<Page>) => Promise<void>,
  plugins: PluginOption[] = [],
) {
  const server = await createServer({
    plugins,
    cacheDir: 'node_modules/.vite-' + cache,
    logLevel: 'error',
    optimizeDeps: { entries: ['dev/av/cars/road.ts', 'dev/av/cars/studio.ts'] },
    server: { hmr: false, watch: null, host: '127.0.0.1' },
  });
  await server.listen();
  const browser = await chromium.launch({ channel: 'chrome' });
  const errors: string[] = [];
  async function open(gl = false) {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    page.on('pageerror', (e) => errors.push(e.message));
    if (gl)
      await page.addInitScript(() => Object.defineProperty(navigator, 'gpu', { value: undefined }));
    await page.goto(server.resolvedUrls!.local[0]! + 'dev/av/chase/index.html');
    await page.evaluate(() => {
      const base = document.createElement('base');
      base.href = '/';
      document.head.append(base);
    });
    return page;
  }
  try {
    await work(open);
    if (errors.length) throw Error(errors.join('\n'));
  } finally {
    await browser.close();
    await server.close();
  }
}
export async function game(
  page: Page,
  id: CarId,
  at = 0,
  night = false,
  broken = false,
  live = true,
): Promise<JSHandle<Awaited<ReturnType<typeof road>>>> {
  return page.evaluateHandle(
    async ({ src, id, at, night, broken, live }): ReturnType<typeof road> =>
      (await import(src)).road(id, '', live, at, night, broken),
    { src: '/dev/av/cars/road.ts', id, at, night, broken, live },
  );
}
