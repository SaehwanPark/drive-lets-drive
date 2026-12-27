// Only annotated diagnostics. The two observers receive the original pixels.
import { chromium } from 'playwright';
import { gunzipSync } from 'node:zlib';
import { readFileSync } from 'node:fs';
import { boards } from '../boards';

const root = process.argv[2]!,
  aero = process.argv.includes('--aero'),
  exposure = process.argv.includes('--exposure'),
  contacts = process.argv.includes('--contacts'),
  projection = process.argv.includes('--projection'),
  dir =
    root +
    (aero
      ? '/aero/'
      : exposure
        ? '/exposure/'
        : contacts
          ? '/contacts/'
          : projection
            ? '/projection/'
            : '/metrology/');
const chrome = await chromium.launch({ channel: 'chrome' });
const rows = aero
  ? ['front0', 'back1', 'side0', 'day1', 'night0']
  : exposure
    ? ['day0', 'night0', 'day1', 'night1']
    : contacts
      ? ['front0', 'back1', 'day0', 'night1']
      : projection
        ? ['side0', 'side1']
        : ['side1', 'day1'];
const options = aero
  ? ['apex', 'daylight']
  : exposure
    ? ['absence', 'contrast']
    : contacts
      ? ['ellipse', 'angles']
      : projection
        ? ['span', 'tilt']
        : ['stand', 'bead'];
try {
  const p = await chrome.newPage({ viewport: { width: 1440, height: 900 } });
  for (const name of options) {
    const marks = JSON.parse(gunzipSync(readFileSync(dir + name + '.json.gz')).toString()).sets[0];
    for (const key of rows) {
      const { readings: m, first } = marks.find(
        (r: { channel: string; case: string }) => r.channel === 'visual' && r.case === key,
      );
      const image = readFileSync(
        root +
          (contacts || exposure || aero
            ? '/dev/capture/'
            : projection
              ? '/hold1/capture/'
              : '/updated/capture/') +
          key +
          '-image.png',
      ).toString('base64');
      const measure = aero
        ? 'WING ' +
          (m.foil === null ? '—' : m.foil.toFixed(3)) +
          ' &nbsp; PAIRS ' +
          (m.lamps?.length ?? '—') +
          ' &nbsp; Δ ' +
          (first[1][0] - first[0][0]).toFixed(3)
        : exposure
          ? 'PAIRS ' +
            m.lamps.length +
            ' &nbsp; CENTRE ' +
            (m.center ? '✓' : '—') +
            ' &nbsp; CONF ' +
            (m.evidence ?? 0).toFixed(3) +
            ' &nbsp; Δ ' +
            (first[1][0] - first[0][0]).toFixed(3)
          : contacts
            ? (m.track
                ? 'AXLE / TRACK ' + m.axle + ' / ' + m.track + ' mm'
                : 'STOP ' + (m.center[0] * 100).toFixed(1) + ' %') +
              ' &nbsp; Δ ' +
              (first[1][0] - first[0][0]).toFixed(3)
            : projection
              ? 'AXLE ' +
                m.axle +
                ' ± ' +
                m.axleError.toFixed(1) +
                ' mm &nbsp; HEIGHT ' +
                m.height +
                ' mm'
              : key === 'side1'
                ? 'GLASS ' + (m.glass * 100).toFixed(1) + ' % &nbsp; AXLE ' + m.axle + ' mm'
                : 'STOP ' +
                  (m.center ? (m.center[0] * 100).toFixed(1) + ' %' : '—') +
                  ' &nbsp; PAIRS ' +
                  m.lamps.length;
      await p.setContent(
        '<style>body{margin:0;background:#eee}img{width:100%;height:900px;object-fit:contain}p{position:absolute;bottom:0;left:40px;padding:20px;font:31px Menlo;background:#111720f2;color:#b6f5ef;border-radius:10px}</style><img src="data:image/png;base64,' +
          image +
          '"><p>' +
          measure +
          '</p>',
      );
      await p.screenshot({ path: dir + name + '-' + key + '.jpg', quality: 95 });
    }
  }
} finally {
  await chrome.close();
}
await boards(
  dir + 'comparison',
  rows.map((key, i) => ({
    refs: i ? [0, 2] : [1, 6],
    samples: options.map((n) => dir + n + '-' + key + '.jpg') as [string, string],
  })),
);
