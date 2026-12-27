import { session } from '../cars/browser';
import { visit, panels } from './pages';
await session('paddock', async (open) => {
  const page = await open();
  page.setDefaultTimeout(14000);
  await visit(page);
  await panels(page, process.argv[2]!);
  await page.close();
});
