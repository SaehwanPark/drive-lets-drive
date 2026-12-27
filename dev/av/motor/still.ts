import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { boards } from '../boards';

const [root, stage, ...names] = process.argv.slice(2) as [string, string, ...string[]];
const focus = process.env.DRIVE_AUDIO_CAR;
const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
try {
  for (const id of focus ? [focus] : ['r32', 'nsx']) {
    const { trace, at } = JSON.parse(readFileSync(join(root, 'base', id + '.json'), 'utf8'));
    for (const name of names) {
      const out = join(root, stage, name);
      const { marks } = JSON.parse(readFileSync(join(out, 'measure.json'), 'utf8'))[id];
      for (const i of [0, 1, 2, 4, 6]) {
        const t = at[i],
          row = trace[t - 1];
        const bytes = readFileSync(join(root, 'base', id + i + '.png'));
        const mark = marks[i];
        const data = marks.slice(Math.max(0, i - 1), i + 1).map((a: number[]) =>
          a
            .slice(1, 3)
            .map((x) => x.toFixed(1))
            .join(' / '),
        );
        const css = `<style>body{margin:0;background:#000;color:white;font:26px Menlo}
          img{position:absolute}article{position:absolute;right:41px;bottom:112px;background:#101922df;padding:20px 28px;border-radius:14px}
          small{font-size:19px;color:#a9bbc6}b{font-weight:500;color:#ffce72}header{color:#80edf0;border-bottom:1px solid #43515b;padding-bottom:8px;margin-bottom:8px}
          aside{position:absolute;bottom:0;width:100%;height:80px;display:flex;align-items:center;justify-content:space-around;background:#101922}
          </style>`;
        await page.setContent(
          css +
            '<img src="data:image/png;base64,' +
            bytes.toString('base64') +
            '">' +
            '<article><header>G' +
            row[5] +
            ' &nbsp; ' +
            row[4].toFixed(0) +
            ' km/h</header>' +
            row[6].toFixed(0) +
            ' <small>RPM</small> &nbsp;<b>' +
            Math.round(row[8] * 100) +
            '%</b></article>' +
            '<aside><span>T ' +
            t +
            '</span><small>RMS / PEAK &nbsp; 50 ms</small><b>' +
            data.join(' → ') +
            '</b><span>' +
            mark[3] +
            ' Hz</span><small>&gt;1.5k &nbsp; ' +
            mark[5].toFixed(1) +
            ' dB</small></aside>',
        );
        await page.screenshot({ path: join(out, id + i + '.jpg'), quality: 94 });
      }
    }
  }
} finally {
  await browser.close();
}
if (names.length === 2)
  await boards(join(root, stage, 'comparison'), [
    {
      refs: [0, 3],
      samples: names.map((n) => join(root, stage, n, (focus ?? 'r32') + '1.jpg')) as [
        string,
        string,
      ],
    },
    {
      refs: [1, 6],
      samples: names.map((n) =>
        join(
          root,
          stage,
          n,
          focus ? focus + '4.jpg' : process.env.DRIVE_SAME_CAR ? 'r324.jpg' : 'nsx4.jpg',
        ),
      ) as [string, string],
    },
  ]);
