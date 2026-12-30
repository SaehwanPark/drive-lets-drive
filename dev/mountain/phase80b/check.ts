import { parseTrack } from '../../../src/shared/circuit/track';
import { replayMountainPractice } from '../../../src/mountain-simulation';
import { applyReplaySample, parseReplayDocument } from '../../../src/core/replay';
import type { RawInputFrame } from '../../../src/shared/types';
import { sample } from './observe';

export async function compare(course: unknown, { trace, tape }: Window['drift80']) {
  const doc = parseReplayDocument(tape);
  if (!doc?.driftPractice || doc.totalTicks !== trace.length)
    throw Error('Missing practice inputs');
  const sim = await replayMountainPractice(parseTrack(course, 'haruna'), doc);
  const input: RawInputFrame = {
    throttle: 0,
    steer: 0,
    brake: 0,
    handbrake: 0,
    isDigitalSteer: true,
    gearShiftRequest: 0,
    mouseSteerNorm: 0,
    freelookYaw: 0,
    freelookPitch: 0,
  };
  let cursor = 0,
    differentTicks = 0,
    maxSlipErrorDeg = 0,
    maxSteerErrorRad = 0;
  try {
    for (let t = 0; t < doc.totalTicks; t++) {
      const row = doc.samples[cursor];
      if (row?.tick === t) {
        applyReplaySample(input, row);
        cursor++;
      }
      sim.step(input);
      const point = sample(sim);
      let changed = false;
      point.forEach((value, i) => {
        const expected = trace[t]![i];
        if (value === expected) return;
        changed = true;
        const error = Math.abs(Number(value) - Number(expected));
        if (i === 8) maxSlipErrorDeg = Math.max(maxSlipErrorDeg, error);
        else if ([3, 4, 5, 6, 13, 14].includes(i))
          maxSteerErrorRad = Math.max(maxSteerErrorRad, error);
        else throw Error('State mismatch at tick ' + t + ' field ' + i);
      });
      if (changed) differentTicks++;
    }
    return { differentTicks, maxSlipErrorDeg, maxSteerErrorRad };
  } finally {
    sim.dispose();
  }
}
