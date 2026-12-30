// Compare the two original archives with the paired probes. No game imports.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';

const dir = 'docs/data/drive/79d-impulse/';
const unpack = (path: string) => gunzipSync(readFileSync(dir + path)).toString();
const wheels = ['fl', 'fr', 'rl', 'rr'];
const controls = ['gas', 'brake', 'steer', 'digital', 'keyboard'];
type Row = (name: string) => number;

function csv(path: string, sample?: string) {
  const [header, ...lines] = unpack(path + '.csv.gz')
    .trim()
    .split('\n');
  const keys = header!.split(',');
  if (sample) assert.equal(keys.shift(), 'sample');
  const fields = new Map(keys.map((k, i) => [k, i]));
  assert.equal(fields.size, keys.length);
  const rows = lines
    .filter((s) => !sample || s.startsWith(sample + ','))
    .map((s) => {
      const values = s
        .split(',')
        .slice(sample ? 1 : 0)
        .map(Number);
      assert.equal(values.length, keys.length);
      assert(values.every(Number.isFinite));
      return (k: string) => values[fields.get(k)!]!;
    });
  return { keys, rows };
}

function digest(rows: Row[], keys: string[]) {
  const numbers = rows.flatMap((row) => keys.map(row));
  assert(numbers.every(Number.isFinite));
  return createHash('sha256').update(new Float64Array(numbers)).digest('hex');
}

function changes(xs: number[]) {
  let flips = 0,
    current = 0,
    longest = 0,
    jump = 0;
  for (let i = 1; i < xs.length; i++) {
    const a = xs[i - 1]!,
      b = xs[i]!;
    current = a * b < 0 ? current + 1 : 0;
    if (current) flips++;
    longest = Math.max(longest, current);
    jump = Math.max(jump, Math.abs(b - a));
  }
  return { flips, longest, jump };
}

const rear = (r: Row) => r('rlFy') + r('rrFy');
const yaw = (r: Row) => r('yaw');
interface Trial {
  brake: number;
  initial: { plane: number };
  rows: {
    K: { plane: number };
    deltaPlane: number;
    deltaK: number;
    isolated: number;
    lateralWork: number;
    driveKW: number;
    absMask: number;
    regenKW: number;
    frictionN: number;
    active: number;
  }[];
}
const trials: Record<string, Trial[]> = JSON.parse(unpack('probes/perturb.json.gz'));
const paired = JSON.parse(readFileSync(dir + 'probes/paired.json', 'utf8'));

for (const car of ['evo', 'one']) {
  const prior = car === 'evo' ? '../79d-evo-lock/' : '../79d-one-launch/';
  const original = csv(prior + 'launch'),
    measured = csv(car + '/launch');
  for (const sample of ['launch', '90-0.22', '200-0.45', '200-0']) {
    const meta = paired[car][sample];
    const base = csv('probes/base-' + car, sample),
      run = csv('probes/candidate-' + car, sample);
    assert.deepEqual(base.keys.slice(0, meta.originalColumns), original.keys);
    assert.deepEqual(run.keys, measured.keys);
    for (const { rows } of [base, run]) {
      assert.equal(rows.length, meta.ticks);
      assert.equal(digest(rows, controls), meta.inputSha);
    }
    assert.equal(digest(base.rows, original.keys), meta.originalSha);
    assert.equal(digest(run.rows, run.keys), meta.candidateSha);
    assert.equal(digest(run.rows, original.keys), meta.candidateOriginalColumnsSha);
    const active = run.rows.filter((r) =>
      wheels.some((w) => r(w + 'Angle') !== r(w + 'Demand')),
    ).length;
    assert.equal(active, meta.active);
    if (sample !== 'launch') {
      assert.equal(active, 0);
      assert.equal(meta.originalSha, meta.candidateOriginalColumnsSha);
      continue;
    }
    assert.equal(meta.ticks, 90);
    assert.equal(digest(original.rows.slice(0, 90), original.keys), meta.originalSha);
    assert.equal(digest(measured.rows.slice(0, 90), measured.keys), meta.candidateSha);
    for (const [i, rows] of [base.rows, run.rows].entries()) {
      const window = rows.slice(15, car === 'evo' ? 70 : 44);
      const side = (r: Row) => r(i ? 'rlVlat' : 'rlU');
      for (const fn of [yaw, rear, side]) {
        const result = changes(window.map(fn));
        assert.equal(result.longest, i ? 1 : window.length - 1);
        if (i) assert(changes(rows.map(fn)).longest <= 1);
      }
      console.log(car, i ? 'P16' : 'baseline', {
        yaw: changes(window.map(yaw)),
        rear: changes(window.map(rear)),
        side: changes(window.map(side)),
        speed90: rows[89]!('speed'),
      });
    }
  }
  for (const folder of [prior, car + '/']) {
    const menu = csv(folder + 'game').rows.slice(15, 70);
    assert(menu.every((r) => yaw(r) > 0 && r('steerRad') > 0));
    if (folder === car + '/') assert(changes(menu.map(rear)).longest <= 2);
    console.log(folder, 'menu 16–70', {
      yaw: changes(menu.map(yaw)),
      rear: changes(menu.map(rear)),
    });
  }
  const runs = trials[car]!;
  assert.equal(runs.length, 8);
  for (const trial of runs) {
    let plane = trial.initial.plane;
    assert.equal(trial.rows.length, 12);
    for (const r of trial.rows) {
      assert.equal(r.driveKW, 0);
      assert.equal(r.K.plane - plane, r.deltaPlane);
      assert(r.deltaPlane < 0 && r.lateralWork <= 0);
      plane = r.K.plane;
    }
    if (trial.brake)
      assert(trial.rows.some((r) => r.active && r.absMask && r.regenKW > 0 && r.frictionN > 0));
    else assert(trial.rows.reduce((sum, r) => sum + r.isolated, 0) < 0);
  }
  const coast = runs.filter((t) => !t.brake).flatMap((t) => t.rows);
  assert.equal(coast.length, 72);
  console.log(car, 'coast maxima (J)', {
    plane: Math.max(...coast.map((r) => r.deltaPlane)),
    full: Math.max(...coast.map((r) => r.deltaK)),
    isolated: Math.max(...coast.map((r) => r.isolated)),
  });
}
