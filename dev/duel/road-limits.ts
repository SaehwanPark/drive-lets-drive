// Only remeasure the requested road car. The legacy table stays immutable.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { guideBinding } from '../../src/shared/circuit/guide-binding';
import { originalRevision, recordRevision } from '../../src/shared/circuit/revisions';
import { STOCK_ASSISTS } from '../../src/shared/driver-settings';
import { DRIVING_MODE_ORDER, isVehicleId } from '../../src/shared/presets';
import { configurations, instrument, protocol, type Measurement } from './dynamometer';

const target = 'src/data/generated/road-limits.json';
const id = process.argv[2];
assert(isVehicleId(id), 'Pass a road vehicle ID');
const revision = recordRevision(id);
assert(!originalRevision(id, revision), 'Keep original rows in guide-limits.json');
const plans = configurations(id);
const rig = await instrument();
const previous = JSON.parse(readFileSync(target, 'utf8'));

// The turbo upgrade changes shift points, including the gear in which the
// car enters a rolling test. Share curves only after comparing every pair.
function compress(runs: Measurement[]) {
  const curves: number[][] = [];
  function store(curve: number[]) {
    const found = curves.findIndex((c) => c.every((n, i) => n === curve[i]));
    return found === -1 ? curves.push(curve) - 1 : found;
  }
  const springs: number[] = [],
    mu: number[] = [],
    brakes: number[] = [],
    torque: number[] = [];
  const assisted: number[][] = [];
  const rows = [];
  const hash = createHash('sha256');
  let minAccepted = Infinity;
  for (const run of runs) {
    const { preset: p, mode, assists, parts, physics, bands, launchKmh, trace } = run;
    assert(parts && physics === revision.physics && launchKmh > 0);
    assert.deepEqual(
      bands.map((b) => b.entry),
      protocol.road,
    );
    const lateral: number[] = [],
      braking: number[] = [];
    for (const b of bands) {
      assert(b.accepted && b.slip <= protocol.slipDeg && b.asymmetry < 0.05 * b.lateral);
      assert(b.lateral > 0 && b.brake > 0);
      assert(b.lateralKmh > (lateral.at(-2) ?? 0) / 10);
      assert(b.brakeKmh > (braking.at(-2) ?? 0) / 10);
      minAccepted = Math.min(minAccepted, b.accepted);
      lateral.push(Math.round(10 * b.lateralKmh), Math.round(100 * b.lateral));
      braking.push(Math.round(10 * b.brakeKmh), Math.round(100 * b.brake));
    }
    hash.update(trace);
    const { suspension: s, tires: t, brakes: b, turbo: u } = parts;
    if (assists !== STOCK_ASSISTS) {
      const offset =
        assists.response === 50
          ? 0
          : assists.response === 150
            ? 1
            : assists.countersteer === 0
              ? 2
              : 3;
      assisted[(s === 2 ? 4 : 0) + offset] = lateral;
      continue;
    }
    springs[s] = p.suspension.springRateNm;
    mu[t] = p.tire.peakMu;
    brakes[b] = p.brakeForceMaxN;
    torque[u] = p.drivetrain.peakTorqueNm;
    const index = ((3 * s + t) * 3 + b) * 3 + u;
    rows[index] = { p, mode, lateral, braking, launch: Math.round(10 * launchKmh) };
  }
  assert.equal(rows.filter(Boolean).length, 81);
  assert.equal(assisted.filter(Boolean).length, 8);
  assisted.push(rows[0]!.lateral, rows[80]!.lateral);
  const trace = hash.digest('hex');
  const setups = rows.map(({ p, mode, lateral, braking, launch }) => ({
    turn: store(lateral),
    stop: store(braking),
    launch,
    binding: guideBinding(p, mode, STOCK_ASSISTS, {
      ...revision,
      trace,
      lateral,
      braking,
      launch,
      assisted,
    }),
  }));
  console.log(id, runs[0]!.mode, runs.length, 'setups and assist probes', {
    minAccepted,
    trace,
    curves: curves.length,
  });
  return { ...revision, trace, springs, mu, brakes, torque, curves, assisted, setups };
}

try {
  const outputs = DRIVING_MODE_ORDER.map((mode) => {
    const runs = plans.filter((p) => p.mode === mode).map((p) => rig.measure(p));
    return [id + ':' + mode, compress(runs)];
  });
  const result = { ...previous, ...Object.fromEntries(outputs) };
  if (process.argv.includes('--write')) writeFileSync(target, JSON.stringify(result) + '\n');
  else assert.deepEqual(result, previous);
} finally {
  rig.dispose();
}
