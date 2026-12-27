import { session } from '../cars/browser';
import { visit, photo } from './pages';
import type { plates } from '../../circuit/studio';
import { mkdirSync, writeFileSync } from 'node:fs';
const root = process.argv[2]!;
const ids = ['ff_compact', 'idr', 'r32'] as const;
const views = {
  first: `
.ct-guide>.ct-art .ct-map{width:55%;height:52%;top:4%}
.ct-guide>.ct-art>.ct-showroom{bottom:10%;width:72%;right:-1%}
.ct-guide>.ct-art .ct-track-name h1{font-size:2.6vw}
.ct-guide>.ct-art,.mp-deck{background:radial-gradient(ellipse at 56% 83%,#7dbcc445,transparent 60%),linear-gradient(170deg,transparent 62%,#96e7ef24 62.2%,#162f45 85%)}
.ct-pair .ct-showroom{width:90%}
.ct-pair-cars>div{background:linear-gradient(165deg,transparent 48%,#8aeafb22 48.5%,transparent)}
.mp-deck .ct-showroom{width:100%;position:static}
.mp-deck{border-bottom:1px solid #87e8e4;padding:20px}
`,
  second: `
.ct-guide>.ct-art .ct-map{width:46%;left:54%;height:46%;top:3%}
.ct-guide>.ct-art>.ct-showroom{bottom:13%;width:80%;right:13%}
.ct-guide>.ct-art .ct-track-name h1{font-size:3.2vw}
.ct-guide>.ct-art,.mp-deck{background:radial-gradient(ellipse at 35% 68%,#ac6925aa,transparent 58%),linear-gradient(130deg,transparent 20%,#ffbc5121 20.2%,#163951 70%);}
.ct-pair .ct-showroom{width:90%}
.ct-pair-cars>div{background:radial-gradient(ellipse at 50% 60%,#93652688,transparent 70%)}
.mp-deck .ct-showroom{width:100%;position:static}
.mp-deck{border-left:3px solid #ffc24b;padding:2vw}
`,
};
await session('paddock', async (open) => {
  const light = await open();
  const arts = new Map<string, string>();
  for (const angle of ['tail', 'turn', 'nose'] as const) {
    const { webp, ...meta } = await light.evaluate(
      async ({ path, ids, angle }): ReturnType<typeof plates> =>
        (await import(path)).plates(ids, angle),
      { path: '/dev/circuit/studio.ts', ids, angle },
    );
    arts.set(angle, webp);
    mkdirSync(root, { recursive: true });
    writeFileSync(root + '/' + angle + '.json', JSON.stringify(meta));
  }
  await light.close();
  for (const [name, css] of Object.entries(views)) {
    const p = await open();
    p.setDefaultTimeout(12000);
    await visit(p);
    const dir = root + '/' + name;
    await p.locator('.title-track').click();
    await p.locator('.ct-menu').waitFor();
    await p.addStyleTag({
      content:
        css +
        `
.ct-selects select[title],.ct-opponent-car,.ct-pair-cars strong,.mp-car{color:transparent!important}
.mp-screen{grid-template-columns:1fr 520px;gap:5vw;padding:6vw}
.mp-deck{width:100%;font-size:24px;letter-spacing:.14em;font-weight:900}
`,
    });
    async function take(tag: string, area: string, poses: number[]) {
      await p.evaluate(
        async ({ poses, urls }) => {
          const spots = Array.from(document.querySelectorAll<HTMLElement>('.ct-showroom'));
          if (spots.length !== poses.length) throw Error('Selection count ' + spots.length);
          for (const url of urls) {
            const img = new Image();
            img.src = url;
            await img.decode();
            spots.forEach((el, i) => {
              el.style.backgroundImage = 'url(' + url + ')';
              el.style.backgroundPositionY = poses[i]! * 50 + '%';
            });
            await new Promise((resolve) =>
              requestAnimationFrame(() => requestAnimationFrame(resolve)),
            );
          }
        },
        { poses, urls: (name === 'first' ? ['tail'] : ['turn', 'nose']).map((a) => arts.get(a)!) },
      );
      await photo(p, dir, tag, area);
    }
    await take('solo', '.ct-menu', [0]);
    await p.locator('.ct-battle').click();
    await p.locator('.ct-format').selectOption('open');
    await p.locator('.ct-opponent-car').waitFor();
    await take('battle', '.ct-menu', [0, 1]);
    await p.locator('.ct-back').click();
    await p.locator('.title-pass').click();
    await p.locator('.mp-car').selectOption('r32');
    await p.evaluate(() =>
      document
        .querySelector('.mp-screen')!
        .insertAdjacentHTML(
          'afterbegin',
          '<div class="mp-deck">33 / GUNMA<div class="ct-showroom"></div></div>',
        ),
    );
    await take('pass', '.mp-screen', [2]);
    await p.close();
  }
});
