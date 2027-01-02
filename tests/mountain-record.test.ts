import { afterEach, expect, it, vi } from 'vitest';
import { slope } from '../dev/mountain/slope';
import { reverseRoute } from '../src/shared/circuit/track';
import { DEFAULT_SETTINGS } from '../src/shared/driver-settings';
import { mountainKey, type MountainSetup } from '../src/shared/mountain';
import { parseLap, storedLap, writeLap } from '../src/circuit-store';
import { replayMountainPractice } from '../src/mountain-simulation';
import { ReplayRecorder } from '../src/core/replay';
import { FIXED_DT } from '../src/shared/types';
import { mountainRun } from '../src/mountain-run';
import { decodeGhost, encodeGhost, frameCount } from '../src/shared/circuit/ghost';
const track = slope(),
  key = mountainKey(track, 'ff_compact', DEFAULT_SETTINGS);
const setup: MountainSetup = { car: 'ff_compact', uphill: false, drill: null, time: 'midday' };
const lap = { time: 3, splits: [1, 1, 1], trace: [0, 1, 2, 3] };
afterEach(() => vi.unstubAllGlobals());
it('rejects moved and damaged mountain records and ghosts', () => {
  const saved = storedLap(key, lap);
  const samples = new Int32Array(frameCount(3) * 7);
  for (let i = 6; i < samples.length; i += 7) samples[i] = 32767;
  const bytes = encodeGhost({ time: 3, samples }, key);
  expect(decodeGhost(bytes, 3, key)).toBeTruthy();
  expect(parseLap(key, 30, saved)).toEqual(lap);
  for (const other of [
    mountainKey(reverseRoute(track), setup.car, DEFAULT_SETTINGS),
    mountainKey({ ...track, version: 2 }, setup.car, DEFAULT_SETTINGS),
    mountainKey(track, 'ff_exec', DEFAULT_SETTINGS),
    key.replace('stock:2', 'stock:1'),
    key.replace('full', 'entry'),
  ]) {
    expect(other).not.toBe(key);
    expect(parseLap(other, 30, saved)).toBeNull();
    expect(decodeGhost(bytes, 3, other)).toBeNull();
  }
  bytes[20] = 1;
  expect(decodeGhost(bytes, 3, key)).toBeNull();
  expect(parseLap(key, 30, { ...saved, trace: [0, 1.1, 2, 3] })).toBeNull();
});
it('never writes invalid or practice runs and handles full storage', async () => {
  const setItem = vi.fn(() => {
    throw new DOMException('quota', 'QuotaExceededError');
  });
  vi.stubGlobal('localStorage', { getItem: () => null, setItem });
  const enabled = { ...DEFAULT_SETTINGS, driftEnabled: true };
  expect(mountainKey(track, setup.car, enabled)).toBe(key);
  const run = await mountainRun(track, setup, enabled);
  expect(run.driftDrill).toBeUndefined();
  const free = await mountainRun(track, { ...setup, driftFree: true }, enabled);
  expect(free.driftDrill).toBe('full');
  expect(free.replay).toBeNull();
  expect(free.clock.clean).toBeUndefined();
  expect(free.clock.best).toBeNull();
  expect(free.start).toBe(10);
  expect(
    (await mountainRun(track, { ...setup, driftFree: true }, DEFAULT_SETTINGS)).driftDrill,
  ).toBeUndefined();
  let tick = 0;
  for (let s = track.points[run.start]!.s; s < track.length + 2; s++)
    run.clock.advance(++tick, s, s < 50 || s > 60, 1);
  expect(run.done).toBe(true);
  expect(run.clock.best).toBeNull();
  const drill = await mountainRun(track, { ...setup, drill: 'entry' }, enabled);
  expect(drill.driftDrill).toBe('entry');
  expect(drill.clock.clean).toBeUndefined();
  expect(
    (await mountainRun(track, { ...setup, drill: 'entry' }, DEFAULT_SETTINGS)).driftDrill,
  ).toBeUndefined();
  expect(drill.replay).toBeNull();
  expect(drill.clock.save).toBeUndefined();
  expect(setItem).not.toHaveBeenCalled();
  expect(writeLap(key, 30, lap)).toBe(false);
});

it('requires the same direction and donor when replaying a practice run', async () => {
  const recorder = new ReplayRecorder(1, {
    version: 1,
    car: 'ae86',
    drill: 'entry',
    uphill: false,
  });
  recorder.reset(71, 'fr_grand', 'Sport', FIXED_DT);
  const doc = recorder.export();
  await expect(replayMountainPractice(reverseRoute(track), doc)).rejects.toThrow(/matching/);
  await expect(replayMountainPractice(track, { ...doc, presetId: 'ff_compact' })).rejects.toThrow(
    /matching/,
  );
});
