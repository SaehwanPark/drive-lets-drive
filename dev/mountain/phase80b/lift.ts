// One matched key sequence, no speed writes or feedback to the pedals.
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { keyThrottle } from '../../../src/input/key-throttle';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { parseTrack, TrackPosition } from '../../../src/shared/circuit/track';
import { Drift } from '../../../src/shared/drift-input';
import { radToDeg } from '../../../src/shared/math';
import { makeInput } from '../../headless/scenarios';

const track = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const out = 'artifacts/phase80b/lift.json';
mkdirSync('artifacts/phase80b', { recursive: true });
assert(!existsSync(out));
async function drive(on: boolean) {
  const sim = await mountainSimulation(track, 2118, 'ae86', 71, on ? 'switchbacks' : undefined);
  try {
    sim.reset();
    const v = sim.getSnapshot(),
      loc = new TrackPosition(track, 2118),
      raw = makeInput(),
      rows = [];
    let enter = -1;
    for (let t = 0; t < 900; t++) {
      if (enter < 0 && loc.s >= 6199) enter = t;
      const hold = enter >= 0 && t - enter < 112;
      raw.steer = hold ? -1 : 0;
      raw.throttle = enter < 0 && (t < 432 || t >= 453) ? keyThrottle(raw.throttle, v, 0) : 0;
      raw.driftInput = on
        ? Drift.Enabled | (hold ? Drift.Held | Drift.Right : 0) | (t === enter ? Drift.Pressed : 0)
        : 0;
      sim.step(raw);
      loc.update(v.position);
      const [a, b, c, d] = v.wheels;
      rows.push({
        t,
        gas: raw.throttle,
        steer: raw.steer,
        action: sim.drift.action,
        s: loc.s,
        y: loc.lateral,
        speed: v.speedKmh,
        front: a.normalLoadN + b.normalLoadN,
        rear: c.normalLoadN + d.normalLoadN,
        rearSlip: radToDeg(Math.max(Math.abs(c.slipAngleRad), Math.abs(d.slipAngleRad))),
        rearUse: Math.max(c.gripUtilization, d.gripUtilization),
        slip: v.slipAngleDeg,
        yaw: v.yawRateRadS,
        wheel: radToDeg(a.steerAngleRad),
        ground: v.groundedWheels,
        hits: v.totalCollisions,
        fault: v.penalty,
      });
      if (v.totalCollisions || v.penalty || loc.s >= 6240) break;
    }
    assert(enter > 453);
    return { on, enter, rows };
  } finally {
    sim.dispose();
  }
}
const off = await drive(false),
  assist = await drive(true);
writeFileSync(out, JSON.stringify([off, assist]), { flag: 'wx' });
assert.equal(off.enter, assist.enter);
assert.deepEqual(off.rows.slice(0, off.enter), assist.rows.slice(0, assist.enter));
for (const row of assist.rows.slice(0, off.rows.length)) {
  assert.equal(row.gas, off.rows[row.t]!.gas);
  assert.equal(row.steer, off.rows[row.t]!.steer);
}
