// Fixed protocol in docs/data/drive/80b-entry. No layout or car state edits.
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { keyThrottle } from '../../../src/input/key-throttle';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { computeMaxSteerAngleRad } from '../../../src/physics/input-assist';
import { PracticeTimer } from '../../../src/shared/circuit/practice';
import { parseTrack, TrackPosition } from '../../../src/shared/circuit/track';
import { Drift } from '../../../src/shared/drift-input';
import { radToDeg } from '../../../src/shared/math';
import { mountainSection } from '../../../src/shared/mountain';
import { FIXED_DT } from '../../../src/shared/types';
import { makeInput } from '../../headless/scenarios';
import { observeForces } from './forces';
import { balance, tryLoadTransfer } from './load';
import { summarize } from './summary';

const track = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const drill = 'switchbacks';
const { start } = new PracticeTimer(track, mountainSection(track, drill));
assert.equal(start, 2118);
const trials = ['off', '80b', 'load', 'reapply', 'cancel'] as const;
type Trial = (typeof trials)[number];

async function measure(trial: Trial) {
  const on = trial !== 'off';
  const sim = await mountainSimulation(track, start, 'ae86', 71, on ? drill : undefined);
  try {
    sim.reset();
    const v = sim.getSnapshot(),
      loc = new TrackPosition(track, start),
      raw = makeInput();
    const config = sim.getPreset().assist;
    if (trial !== 'off' && trial !== '80b') tryLoadTransfer(sim);
    const step = observeForces(sim),
      trace = [];
    let enter = -1;
    for (let t = 0; t < 1200; t++) {
      if (enter < 0 && loc.s >= 6199) {
        enter = t;
        assert.equal(enter, 489);
        assert(Math.abs(v.speedKmh - 66.94862) < 0.00001);
      }
      const i = t - 489;
      const hold = enter >= 0 && i < (trial === 'cancel' ? 4 : 112);
      raw.steer = hold ? -1 : 0;
      raw.driftInput = on
        ? Drift.Enabled | (i === 0 ? Drift.Pressed : 0) | (hold ? Drift.Held | Drift.Right : 0)
        : 0;
      raw.throttle =
        t < 450 || (trial === 'reapply' && i >= 40) ? keyThrottle(raw.throttle, v, raw.steer) : 0;
      assert(!raw.brake && !raw.handbrake);
      if (t < 449) {
        sim.step(raw);
        loc.update(v.position);
        continue;
      }
      const lock = computeMaxSteerAngleRad(v.forwardSpeedMs, config);
      const previous = v.steeringAngleRad,
        before = v.wheels[0].steerAngleRad;
      const forces = step(raw);
      loc.update(v.position);
      const [fl, fr, rl, rr] = v.wheels;
      const { action, beforeRad, afterRad } = sim.drift;
      const rate = Math.abs(v.steeringAngleRad - previous) / FIXED_DT;
      if (action === 'transfer') {
        assert(Math.abs(afterRad) <= lock);
        assert(rate <= config.steerReturnRate * lock + 1e-8);
      }
      trace.push({
        i,
        action,
        s: loc.s,
        offset: loc.lateral,
        kmh: v.speedKmh,
        gas: raw.throttle,
        pedal: v.engineLoad,
        yaw: v.yawRateRadS,
        slip: v.slipAngleDeg,
        lock: radToDeg(lock),
        cmd: radToDeg(v.steeringAngleRad),
        rate: radToDeg(rate),
        wheel: radToDeg(fl.steerAngleRad),
        other: radToDeg(fr.steerAngleRad),
        wheelRate: radToDeg(Math.abs(fl.steerAngleRad - before) / FIXED_DT),
        recovery: action === 'recover' ? radToDeg(Math.abs(afterRad - beforeRad)) : 0,
        balance: balance(v),
        front: fl.normalLoadN + fr.normalLoadN,
        rear: rl.normalLoadN + rr.normalLoadN,
        frontSlip: radToDeg(Math.max(Math.abs(fl.slipAngleRad), Math.abs(fr.slipAngleRad))),
        rearSlip: radToDeg(Math.max(Math.abs(rl.slipAngleRad), Math.abs(rr.slipAngleRad))),
        frontUse: Math.max(fl.gripUtilization, fr.gripUtilization),
        rearUse: Math.max(rl.gripUtilization, rr.gripUtilization),
        rearForce: rl.longitudinalForceN + rr.longitudinalForceN,
        grounded: v.groundedWheels,
        contact: v.totalCollisions,
        penalty: v.penalty,
        ...forces,
      });
      if (v.totalCollisions || v.penalty || loc.s >= 6240 || (trial === 'cancel' && i === 24))
        break;
    }
    assert.equal(enter, 489);
    assert(
      trace.length &&
        trace.every((row) =>
          Object.values(row).every((x) => typeof x !== 'number' || Number.isFinite(x)),
        ),
    );
    return trace;
  } finally {
    sim.dispose();
  }
}
export type Row = Awaited<ReturnType<typeof measure>>[number];
const out = 'artifacts/phase80b/entry.json';
const traces: { trial: Trial; trace: Row[] }[] = [];
if (process.argv.includes('--saved')) {
  traces.push(...JSON.parse(readFileSync(out, 'utf8')));
  assert.deepEqual(
    traces.map((t) => t.trial),
    trials,
  );
} else {
  mkdirSync('artifacts/phase80b', { recursive: true });
  assert(!existsSync(out), 'Preserve the earlier run');
  for (const trial of trials) traces.push({ trial, trace: await measure(trial) });
  writeFileSync(out, JSON.stringify(traces), { flag: 'wx' });
}
const report = JSON.stringify(
  traces.map(({ trial, trace }) => summarize(trial, trace)),
  (_, v) => (typeof v === 'number' ? +v.toFixed(5) : v),
  2,
);
// One sample per line keeps the checked-in observation tables readable.
console.log(
  report.replace(/\[\s*[-.\d]+(?:,\s*[-.\d]+)+\s*\]/g, (s) => JSON.stringify(JSON.parse(s))),
);
