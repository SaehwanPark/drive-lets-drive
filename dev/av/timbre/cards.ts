import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { boards } from '../boards';

const [root, id, first, second] = process.argv.slice(2) as [string, string, string, string];
const browser = await chromium.launch({ channel: 'chrome' });
const rows = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13];
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1056 } });
  for (const name of [first, second]) {
    const folder = join(root, name);
    const read = (file: string) => JSON.parse(readFileSync(join(folder, file + '.json'), 'utf8'));
    const input = read('private/register').register;
    const report = read('diagnostic');
    const counts = read('results').counts;
    for (const [channel, image] of [
      ['sound', 1],
      ['control', 4],
    ] as const) {
      const bytes = readFileSync(join(root, 'base', id + image + '.png'));
      const values = rows.map((k) => {
        const key = Object.keys(input).find(
          (s) =>
            input[s].case === k &&
            s.startsWith(channel === 'control' ? 'control/' : k >= 10 ? 'close/' : 'sound/'),
        )!;
        const metrics = report[key].metrics;
        return (metrics.notch ??
          metrics.runner ??
          (id === 'ae86'
            ? (metrics.confidence ?? metrics.margin ?? metrics.modulation ?? metrics.balance)
            : metrics[id === 'evo6' ? 'rotation' : 'pair'])) as number | undefined;
      });
      const a = counts[id + '-sound'],
        b = counts[id + '-close'];
      const cells = values
        .map((v, k) => '<td><small>' + k + '</small><br>' + (v?.toFixed(1) ?? '–') + '</td>')
        .join('');
      await page.setContent(
        '<style>body{margin:0;font:24px Menlo;background:#111a23;color:#fbfbfb;text-align:center}img{display:block}h3{margin:10px}table{width:100%}td{background:#213446;padding:6px}small{color:#78efcb}</style><img width="1440" src="data:image/png;base64,' +
          bytes.toString('base64') +
          '"><h3>' +
          channel +
          (name === 'manifold' || name === 'blend' ? ' · score &nbsp; ' : ' · dB &nbsp; ') +
          a.correct +
          '/10 &nbsp; ' +
          b.correct +
          '/4 &nbsp; pitch ' +
          (a.pitch + b.pitch) +
          '/14</h3><table><tr>' +
          cells +
          '</tr></table>',
      );
      await page.screenshot({ path: join(folder, channel + '.jpg'), quality: 95 });
    }
  }
} finally {
  await browser.close();
}
await boards(
  join(
    root,
    first === 'manifold'
      ? 'lab/timbre'
      : first === 'width' || first === 'pulse' || first === 'veins' || first === 'tubes'
        ? first + '/timbre'
        : 'timbre',
  ),
  ['sound', 'control'].map((f, n) => ({
    refs: n ? [1, 6] : [0, 3],
    samples: [join(root, first, f + '.jpg'), join(root, second, f + '.jpg')],
  })),
);
