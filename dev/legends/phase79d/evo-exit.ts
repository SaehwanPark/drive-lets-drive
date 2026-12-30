// Compare archived, independently driven passes only. Count on original
// ticks. Interpolate solely for the paired chainage comparison below.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';

type Sample = (k: string) => number;
const wheels = ['fl', 'fr', 'rl', 'rr'];
const fieldSum = (r: Sample, key: string, names = wheels) =>
  names.reduce((a, w) => a + r(w + key), 0);
const span = (xs: number[]) => [
  Math.min(...xs),
  xs.reduce((a, b) => a + b, 0) / xs.length,
  Math.max(...xs),
];
function count(xs: Sample[], test: (r: Sample) => boolean) {
  const matches = xs.filter(test);
  const runs: number[][] = [];
  for (const r of matches) {
    const t = r('tick'),
      last = runs.at(-1);
    if (last && last[1] === t - 1) last[1] = t;
    else runs.push([t, t]);
  }
  return { ticks: matches.length, runs: runs.map(([a, b]) => a + '–' + b).join(', ') };
}
function read(suffix: string) {
  const dir = 'docs/data/drive/79d-evo-' + suffix + '/';
  const file = JSON.parse(readFileSync(dir + 'game.json', 'utf8'));
  const csv = readFileSync(dir + file.pack.file);
  assert.equal(createHash('sha256').update(csv).digest('hex'), file.pack.sha256);
  const [header, ...data] = gunzipSync(csv).toString().trim().split('\n');
  const keys = header!.split(',');
  assert.deepEqual(keys, file.columns);
  const rows = data.map((line) => {
    const values = line.split(',').map(Number);
    assert(values.every(Number.isFinite) && values.length === keys.length);
    return (k: string) => {
      if (k === 'sumFx' || k === 'sumFy')
        return wheels.reduce((a, w) => a + values[keys.indexOf(w + k.slice(3))]!, 0);
      if (k === 'rearFy') return values[keys.indexOf('rlFy')]! + values[keys.indexOf('rrFy')]!;
      const i = keys.indexOf(k);
      assert(i >= 0, k);
      return values[i]!;
    };
  });
  const t = file.stats.firstPowerAfter;
  const exit = rows.filter((r) => r('tick') >= t);
  assert(t > file.stats.firstService && rows[t - 2]!('outputKW') === 0 && exit[0]!('outputKW') > 0);
  const core = rows.filter((r) => r('s') >= 20615 && r('s') < 20632);
  const weak = exit.filter((r) => !r('frontNm') && !r('rrLoad'));
  console.log(suffix, 'first output after braking', t);
  for (const [name, xs] of [
    ['exit', exit],
    ['core', core],
  ] as const) {
    const step = (k: string) => Math.max(...xs.slice(1).map((r, i) => Math.abs(r(k) - xs[i]!(k))));
    console.log(name, xs.length, {
      rayMiss: count(xs, (r) => r('grounded') < 4),
      unloaded: count(xs, (r) => wheels.some((w) => !r(w + 'Load'))),
      sourcesOff: count(xs, (r) => !r('frontNm') && !r('rearNm')),
      noDrive: count(xs, (r) => !fieldSum(r, 'Drive')),
      noPositiveFx: count(xs, (r) => wheels.every((w) => r(w + 'Fx') <= 0)),
      sumNonpositive: count(xs, (r) => r('sumFx') <= 0),
      rearNonpositive: count(xs, (r) => fieldSum(r, 'Fx', ['rl', 'rr']) <= 0),
      peakTickChange: [step('sumFx'), step('rearFy'), step('yaw')],
    });
  }
  const ranges = (xs: Sample[], names: string) =>
    Object.fromEntries(names.split(' ').map((k) => [k, span(xs.map((r) => r(k)))]));
  console.log(
    'core min / mean / max',
    ranges(core, 'speed offset pedal steerRad tcsFactor sumFx sumFy rearFy yaw'),
  );
  console.log(
    'right rear off load without front drive',
    weak.length,
    ranges(weak, 'rlLoad rlGrip rlFx rlFy sumFx pedal'),
  );
  if (suffix === 'lock') {
    console.log('shaft samples', ranges(weak, 'rlOmega rrOmega lockNm lockKW'));
    const work = (r: Sample) =>
      wheels.reduce((a, w) => a + r(w + 'Fx') * r(w + 'V') + r(w + 'Fy') * r(w + 'Vlat'), 0) / 1000;
    console.log(
      'tire power <= 0 kW',
      count(exit, (r) => work(r) <= 0),
      'core kW',
      span(core.map(work)),
    );
  }
  return { file, rows };
}
const a = read('contact'),
  b = read('lock');
assert.equal(a.file.course, b.file.course);
for (const k of [
  's',
  'index',
  'speed',
  'gear',
  'installedKg',
  'installedInertia',
  'installedCenter',
  'driver',
  'suspension',
  'assists',
  'mode',
  'energyKWh',
  'graphics',
  'backend',
  'viewport',
  'muted',
])
  assert.deepEqual(a.file.start[k], b.file.start[k]);
function interpolate(rows: Sample[], s: number, key: string) {
  const i = rows.findIndex((r) => r('s') >= s);
  assert(i > 0);
  const l = rows[i - 1]!,
    r = rows[i]!;
  return l(key) + ((s - l('s')) * (r(key) - l(key))) / (r('s') - l('s'));
}
for (const k of [
  'offset',
  'speed',
  'pedal',
  'steerRad',
  'tcsFactor',
  'yaw',
  'rearFy',
  'sumFy',
  'sumFx',
]) {
  const samples = Array.from({ length: 171 }, (_, i) => 20615 + i / 10);
  const [x, y] = [a, b].map((d) => samples.map((s) => interpolate(d.rows, s, k))) as [
    number[],
    number[],
  ];
  const [, mae, max] = span(x.map((v, i) => Math.abs(v - y[i]!)));
  console.log(k, { mean14: span(x)[1], mean15: span(y)[1], mae, max });
}
