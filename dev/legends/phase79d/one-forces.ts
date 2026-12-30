// Arithmetic on archived ticks only. Never integrates a new trajectory.
// Each alternative below resets to the P11 velocity, gear, normal load,
// lateral reserve, boost and battery state of that same row.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';

type Sample = (field: string) => number;
const wheels = ['fl', 'fr', 'rl', 'rr'];
const reductions = [12.803, 9.267, 7.058, 5.581];
const oldFactors = [0.64, 0.754, 0.785, 0.79];
const radius = 0.348,
  eta = 0.953,
  hz = 120;
const close = (x: number, y: number) => assert(Math.abs(x - y) < 1e-8, String(x) + ' vs ' + y);
function rows(dir: string, name: string) {
  const read = (file: string) => readFileSync('docs/data/drive/' + dir + '/' + file);
  const file = name + '.csv.gz',
    bytes = read(file);
  const hash = createHash('sha256').update(bytes).digest('hex');
  assert(
    read('SHA256SUMS')
      .toString()
      .split('\n')
      .includes(hash + '  ' + file),
  );
  const [head, ...data] = gunzipSync(bytes).toString().trim().split('\n');
  const fields = new Map(head!.split(',').map((key, i) => [key, i]));
  return data.map((line, i): Sample => {
    const row = line.split(',').map(Number);
    assert.equal(row[0], i + 1);
    return (key) => {
      const value = row[fields.get(key)!]!;
      assert(Number.isFinite(value), key);
      return value;
    };
  });
}
const held = rows('79d-one', 'game');
const flat = rows('79d-one-launch', 'launch');
const course = rows('79d-one-launch', 'game');
const mean = (a: Sample[], f: (r: Sample) => number) => a.reduce((s, r) => s + f(r), 0) / a.length;
const sum = (r: Sample, key: string) => wheels.reduce((s, w) => s + r(w + key), 0);
const peak = (r: Sample, w: string) => {
  const n = r(w + 'Load');
  return (
    n *
    1.855 *
    (w[0] === 'f' ? 0.97 : 1.03) *
    Math.max(0.72, Math.min(1.18, 1 - (n - 4300) * 0.000011))
  );
};
const crossing = (a: Sample[], kmh: number) => {
  const i = a.findIndex((r) => r('speed') >= kmh);
  assert(i > 0);
  return i + 1;
};
const changes = held
  .filter((r, i) => i > 0 && r('gear') > held[i - 1]!('gear'))
  .map((r) => r('tick'));
function holdState(r: Sample) {
  assert(r('gas') === 1 && r('pedal') === 1 && r('tcsFactor') === 1 && r('packKWh') > 2.25);
  const rpm = r('crankRpm'),
    omega = (rpm * Math.PI) / 30,
    gear = r('gear') - 1;
  assert(rpm >= 1250 && rpm < 11000);
  const rated = (422000 * 30) / (9000 * Math.PI);
  const curve =
    rpm < 7295
      ? 329.13 + ((478 - 329.13) * (rpm - 1250)) / (7295 - 1250)
      : 478 + (rated - 478) * Math.min(1, (rpm - 7295) / (9000 - 7295));
  const engine = Math.min(curve * (0.68 + 0.32 * r('boost')), 422000 / omega);
  const crank = Math.min(166, 120000 / omega);
  const rear = ((engine + crank) * reductions[gear]! * eta) / radius;
  const front = (w: string) => Math.min((72.5 * 18 * eta) / radius, (120000 * eta) / r(w + 'V'));
  const grip = (w: string) => r(w + 'Grip');
  const limit = (w: string) => Math.min(grip(w), (peak(r, w) * 0.95 * 0.075) / 0.12);
  const pressure = r('clutch');
  const pair = (cap: typeof grip) => 2 * Math.min(cap('rl'), cap('rr'));
  const combined = (cap: typeof grip, clutch = pressure, k = 1) =>
    Math.min(front('fl') * k, cap('fl')) +
    Math.min(front('fr') * k, cap('fr')) +
    Math.min(rear * clutch * k, pair(cap));
  const delivered = sum(r, 'Drive');
  close(combined(grip), delivered);
  close((r('frontNm') + r('rearNm')) / radius, delivered);
  const tick = r('tick'),
    last = changes.filter((t) => t <= tick).at(-1);
  const ramp = Math.min(1, tick / (hz * 0.12));
  const select = last
    ? Math.min(1, Math.max(0, (tick - last + 1 - hz * 0.12) / (hz * 0.12)))
    : pressure;
  return {
    preContactN: front('fl') + front('fr') + rear * pressure,
    deliveredN: delivered,
    deltaTractionN: combined(limit) - delivered,
    deltaLaunchN: combined(grip, pressure * ramp) - delivered,
    deltaShiftN: combined(grip, select) - delivered,
    deltaP4FactorsN: combined(grip, pressure, oldFactors[gear]!) - delivered,
    rearLimited: +(rear * pressure >= pair(grip)),
    frontLimited: +(front('fl') >= grip('fl') || front('fr') >= grip('fr')),
  };
}
const hundred = crossing(held, 100),
  twoHundred = crossing(held, 200);
for (const group of [held.slice(0, hundred), held.slice(hundred, twoHundred)]) {
  const states = group.map(holdState);
  const average = (k: keyof ReturnType<typeof holdState>) =>
    states.reduce((s, t) => s + t[k], 0) / states.length;
  console.log('P11 frozen ticks', group[0]!('tick'), group.at(-1)!('tick'), {
    preContactN: average('preContactN'),
    deliveredN: average('deliveredN'),
    tractionOnlyN: average('deltaTractionN'),
    launchOnlyN: average('deltaLaunchN'),
    selectionOnlyN: average('deltaShiftN'),
    oldFactorsOnlyN: average('deltaP4FactorsN'),
    frontBound: states.filter((s) => s.frontLimited).length,
    rearBound: states.filter((s) => s.rearLimited).length,
  });
}

// Use the preceding chassis velocity. The force ledger is evaluated
// before the physics step, whereas body samples are recorded after it.
for (const [name, run, middle, end] of [
  ['P11 Hohenrain', held, hundred, twoHundred],
  ['P12 level', flat, crossing(flat, 100), crossing(flat, 200)],
  ['P12 Hohenrain', course, crossing(course, 100), course.findIndex((r) => !r('gas'))],
] as const) {
  const v = (r: Sample) => Math.hypot(r('vx'), r('vy'), r('vz'));
  const before = (r: Sample) => (r('tick') === 1 ? 0 : v(run[r('tick') - 2]!));
  const air = (r: Sample) => 0.6125 * 0.968 * before(r) ** 2;
  const drag = (r: Sample) => air(r) * (1 - 0.18 * r('drs'));
  for (const group of [run.slice(0, middle), run.slice(middle, end)]) {
    const first = group[0]!,
      last = group.at(-1)!,
      seconds = group.length / hz;
    const meanPower = (key: string) => mean(group, (r) => r(key));
    if (run !== held) for (const r of group) close(drag(r), r('dragN'));
    const velocityWork = 0.5 * 1.77 * (v(last) ** 2 - before(first) ** 2);
    const resistance =
      mean(group, (r) =>
        wheels.reduce((s, w) => s + (r(w + 'Drive') - r(w + 'Fx')) * r(w + 'V'), 0),
      ) / 1000;
    console.log(name, first('tick'), last('tick'), {
      frontN: mean(group, (r) => r('flDrive') + r('frDrive')),
      driveN: mean(group, (r) => sum(r, 'Drive')),
      loadN: mean(group, (r) => sum(r, 'Load')),
      gripN: mean(group, (r) => sum(r, 'Grip')),
      dragN: mean(group, drag),
      rollingN: mean(group, (r) => sum(r, 'Drive') - sum(r, 'Fx')),
      boost: meanPower('boost'),
      engineKW: meanPower('engineKW'),
      crankKW: meanPower('crankKW'),
      frontKW: meanPower('frontKW'),
      wheelKW: meanPower('wheelKW'),
      ratedTicks: group.filter((r) => r('outputKW') > 781.999999).length,
      openTicks: group.filter((r) => !r('clutch')).length,
      heatKJ: meanPower('clutchLossKW') * seconds,
      slipKJ: run === held ? 0 : (meanPower('frontSlipKW') + meanPower('rearSlipKW')) * seconds,
      wheelKJ: meanPower('wheelKW') * seconds,
      kineticKJ: velocityWork,
      rollingKJ: resistance * seconds,
      dragKJ: (mean(group, (r) => drag(r) * before(r)) * seconds) / 1000,
      closedAeroKJ: (mean(group, (r) => air(r) * before(r)) * seconds) / 1000,
    });
  }
  const zero = new Set<number>();
  for (const r of run)
    for (const w of wheels) {
      if (r(w + 'Load')) continue;
      const tick = r('tick');
      zero.add(tick);
      if (run === held) continue;
      const length = r(w + 'Length'),
        comp = r(w + 'Compression');
      const prev = tick > 1 ? run[tick - 2]!(w + 'Length') : 0.169 - (1770 * 9.81 * 0.25) / 218000;
      assert(comp < 0.78 && length > prev);
      const spring = comp * 0.142 * 218000,
        damper = (prev - length) * hz * 9600;
      const other = w[0]! + (w[1] === 'l' ? 'r' : 'l');
      const arb = (comp - r(other + 'Compression')) * 0.142 * (w[0] === 'f' ? 26000 : 21000);
      close(Math.max(0, spring + damper), r(w + 'Spring'));
      close(Math.max(0, r(w + 'Spring') + arb), r(w + 'Support'));
      close(r(w + 'Support'), 0);
      console.log(
        tick,
        w,
        'extension mm, spring, rebound, anti-roll N',
        (length - prev) * 1000,
        spring,
        damper,
        arb,
      );
    }
  console.log(name, 'zero-load ticks', [...zero]);
}
