// The same real downhill start as Practice / Switchbacks. No staging, reset
// after launch, path follower, vehicle writes or speed changes.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { parseTrack, TrackPosition } from '../../../src/shared/circuit/track';
import { PracticeTimer } from '../../../src/shared/circuit/practice';
import { mountainSection } from '../../../src/shared/mountain';
import { mountainSimulation } from '../../../src/mountain-simulation';
import { radToDeg } from '../../../src/shared/math';
import { Drift } from '../../../src/shared/drift-input';
import { keyThrottle } from '../../../src/input/key-throttle';
import { makeInput } from '../../headless/scenarios';

const track = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const drill = 'switchbacks';
const { start } = new PracticeTimer(track, mountainSection(track, drill));

async function drive(car: 'ae86' | 'ff_compact', gas: number, enabled: boolean, handbrake = true) {
  const sim = await mountainSimulation(track, start, car, 71, enabled ? drill : undefined);
  try {
    sim.reset();
    const v = sim.getSnapshot(),
      pos = new TrackPosition(track, start),
      raw = makeInput();
    let enter = -1,
      entryKmh = 0,
      peakSlip = 0,
      peakOffset = 0,
      recovery = 0,
      transfer = 0,
      firstTurn = -1;
    let slipAtRecovery = 0,
      yawAtRecovery = 0,
      maxOutside = 0,
      maxInside = 0;
    for (let t = 0; t < 1200; t++) {
      if (enter < 0 && pos.s >= 6199) {
        enter = t;
        entryKmh = v.speedKmh;
      }
      const i = enter < 0 ? -1 : t - enter;
      raw.steer = i >= 0 && i < 112 ? -1 : 0;
      raw.throttle = t < gas ? keyThrottle(raw.throttle, v, raw.steer) : 0;
      raw.handbrake = handbrake && i >= 40 && i < 102 ? 1 : 0;
      raw.driftInput = enabled
        ? Drift.Enabled | (i === 0 ? Drift.Pressed : 0) | (raw.steer ? Drift.Held | Drift.Right : 0)
        : 0;
      sim.step(raw);
      pos.update(v.position);
      const { action, afterRad, beforeRad } = sim.drift;
      if (!enabled) assert.equal(afterRad, beforeRad);
      if (action === 'transfer') transfer++;
      if (i >= 0 && firstTurn < 0 && v.yawRateRadS < -0.05) firstTurn = i;
      if (i >= 0 && i < 12) maxOutside = Math.max(maxOutside, v.yawRateRadS);
      if (i >= 12) maxInside = Math.min(maxInside, v.yawRateRadS);
      const correction = radToDeg(Math.abs(afterRad - beforeRad));
      if (action === 'recover' && correction > recovery) {
        recovery = correction;
        slipAtRecovery = v.slipAngleDeg;
        yawAtRecovery = v.yawRateRadS;
      }
      peakSlip = Math.max(peakSlip, Math.abs(v.slipAngleDeg));
      peakOffset = Math.max(peakOffset, Math.abs(pos.lateral));
      if (!Number.isFinite(peakSlip + peakOffset + v.speedKmh)) throw Error('Non-finite drive');
      if (v.totalCollisions || v.penalty || pos.s >= 6240) break;
    }
    return {
      car,
      gas,
      enabled,
      handbrake,
      enter,
      entryKmh,
      transfer,
      firstTurn,
      maxOutside,
      maxInside,
      peakSlip,
      recovery,
      slipAtRecovery,
      yawAtRecovery,
      peakOffset,
      stopTick: v.tick,
      s: pos.s,
      offset: pos.lateral,
      kmh: v.speedKmh,
      exitSlip: v.slipAngleDeg,
      collisions: v.totalCollisions,
      penalty: v.penalty,
    };
  } finally {
    sim.dispose();
  }
}
const rows = [
  await drive('ae86', 450, false),
  await drive('ae86', 450, true),
  await drive('ae86', 450, true, false),
  await drive('ff_compact', 450, true),
  await drive('ff_compact', 478, false),
  await drive('ff_compact', 478, true),
];
console.log(
  JSON.stringify(
    { track: track.id, drill, start, seed: 71, rows },
    (_, v) => (typeof v === 'number' ? +v.toFixed(5) : v),
    2,
  ),
);
