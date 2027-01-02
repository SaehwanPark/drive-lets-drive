import { expect, it, onTestFinished, vi } from 'vitest';
import { makeInput } from '../dev/headless/scenarios';
import { ReplayRecorder, applyReplaySample, parseReplayDocument } from '../src/core/replay';
import { InputAdapter } from '../src/input/input-adapter';
import { DriftIntent } from '../src/shared/drift-intent';
import { Drift } from '../src/shared/drift-input';
import { DEFAULT_SETTINGS, parseDriverSettings } from '../src/shared/driver-settings';
import { FIXED_DT, type VehicleSnapshot } from '../src/shared/types';
import { drivingBindings } from '../src/hud/driving-guide';

function controls() {
  const target = new EventTarget();
  const trigger = { value: 0 };
  vi.stubGlobal('window', target);
  vi.stubGlobal('document', new EventTarget());
  vi.stubGlobal('navigator', {
    getGamepads: () => [{ connected: true, axes: [], buttons: { 7: trigger } }],
  });
  const input = new InputAdapter(target as HTMLElement);
  onTestFinished(() => {
    input.dispose();
    vi.unstubAllGlobals();
  });
  const car = {
    gear: 2,
    forwardSpeedMs: 14,
    groundedWheels: 4,
    totalCollisions: 0,
    impact: { wall: 0, vehicle: 0, fixture: 0, cone: 0 },
  } as VehicleSnapshot;
  const frame = makeInput();
  function key(code: string, type = 'keydown', repeat = false) {
    target.dispatchEvent(Object.assign(new Event(type), { code, repeat }));
  }
  const drift = new DriftIntent();
  function tick(read = true) {
    if (read) input.readInto(frame, FIXED_DT);
    input.advanceTick(frame, car);
    drift.step(frame.driftInput!, car);
    return drift.phase;
  }
  return { target, input, car, frame, trigger, key, tick, drift };
}

const enabled = { driftEnabled: true, driftKey: 'KeyJ' } as const;
it('round trips only the logical key changes while A stays down, including an omitted legacy field', () => {
  const { input, car, frame, key, tick } = controls();
  key('KeyA');
  tick();
  const off = { ...frame };
  expect(off.driftInput).toBe(0);
  input.setDrift(enabled);
  const tape = new ReplayRecorder();
  tape.reset(1, 'ff_compact', 'Comfort', FIXED_DT);
  const phases = [];
  for (let t = 0; t < 9; t++) {
    if (t === 2) key('KeyJ');
    if (t === 3) key('KeyJ', 'keydown', true);
    if (t === 5) key('KeyJ', 'keyup');
    if (t === 6) key('KeyJ');
    if (t === 7) input.setDrift(DEFAULT_SETTINGS);
    phases.push(tick());
    expect({ ...frame, driftInput: 0 }).toEqual(off);
    tape.record(t, frame);
  }
  const json = JSON.stringify(tape.export());
  expect(json).not.toContain('KeyJ');
  const replay = parseReplayDocument(JSON.parse(json))!;
  expect(replay.samples.map((s) => s.tick)).toEqual([0, 2, 3, 5, 6, 7]);
  expect(replay.samples.at(-1)).not.toHaveProperty('driftInput');
  expect(phases).toEqual([
    'idle',
    'idle',
    'entry',
    'held',
    'held',
    'release',
    'entry',
    'idle',
    'idle',
  ]);
  const playback = makeInput(),
    intent = new DriftIntent();
  for (let t = 0; t < replay.totalTicks; t++) {
    const sample = replay.samples.find((s) => s.tick === t);
    if (sample) applyReplaySample(playback, sample);
    expect(playback.steer).toBe(1);
    expect(!!(playback.driftInput! & Drift.Held)).toBe([2, 3, 4, 6].includes(t));
    intent.step(playback.driftInput!, car);
    expect(intent.phase).toBe(phases[t]);
  }
  expect(
    parseReplayDocument({ ...replay, samples: [{ ...replay.samples[0], driftInput: 257 }] }),
  ).toBeNull();
});

it('waits for one direction, fades once and yields immediately to manual input', () => {
  const { target, input, trigger, key, tick, frame, drift } = controls();
  input.setDrift(enabled);
  key('KeyJ');
  expect(tick()).toBe('waiting');
  key('ArrowRight');
  expect(tick()).toBe('entry');
  expect(tick(false)).toBe('held');
  key('KeyJ', 'keyup');
  for (let i = 1; i <= 16; i++) {
    tick();
    expect(drift.weight).toBe(1 - i / 16);
  }
  key('KeyJ');
  expect(tick()).toBe('entry');
  key('ArrowRight', 'keyup');
  key('KeyA');
  expect(tick()).toBe('blocked');
  expect(drift.weight).toBe(0);
  expect(frame.steer).toBe(1);
  key('KeyJ', 'keyup');
  key('KeyJ');
  expect(tick()).toBe('entry');
  trigger.value = 0.6;
  input.readInto(frame, FIXED_DT / 2);
  trigger.value = 0;
  expect(tick()).toBe('blocked');
  expect(frame.isDigitalSteer).toBe(true);
  expect(tick()).toBe('blocked');
  input.setScheme('mouse_steer');
  key('KeyJ');
  expect(tick()).toBe('entry');
  target.dispatchEvent(Object.assign(new Event('mousedown'), { button: 0 }));
  target.dispatchEvent(Object.assign(new Event('mousemove'), { buttons: 1, movementX: 10 }));
  expect(tick()).toBe('blocked');
  expect(drift.source).toBe('mouse');
});

it('clears pending and held requests across interruptions and requires a fresh press', () => {
  const { target, input, car, key, tick, frame, drift } = controls();
  input.setDrift(enabled);
  for (const interrupt of [
    () => target.dispatchEvent(new Event('blur')),
    () => input.suspend(),
    () => input.resetForCircuit(),
    () => car.totalCollisions++,
    () => (car.groundedWheels = 3),
    () => (car.gear = -1),
    () => (car.forwardSpeedMs = 0),
    () => key('KeyD'),
  ]) {
    key('KeyA');
    key('KeyJ');
    expect(tick()).toBe('entry');
    interrupt();
    tick();
    if (frame.driftInput! & Drift.Right) expect(frame.driftInput! & Drift.Left).toBeTruthy();
    expect(drift.weight).toBe(0);
    car.groundedWheels = 4;
    car.gear = 2;
    car.forwardSpeedMs = 14;
    key('KeyD', 'keyup');
    key('KeyA');
    key('KeyJ', 'keydown', true);
    expect(tick()).not.toBe('entry');
    key('KeyJ', 'keyup');
  }
  key('KeyA', 'keyup');
  key('KeyJ');
  expect(tick()).toBe('waiting');
  input.suspend();
  key('KeyA');
  expect(tick()).toBe('idle');
});

it('defaults old or reserved assignments to off and shows a valid binding in the guide', () => {
  for (const driftKey of [undefined, 'KeyA', 'KeyG', 'KeyT', 'Space', 'Escape', 'F1'])
    expect(parseDriverSettings({ driftEnabled: true, driftKey }).driftEnabled).toBe(false);
  const settings = parseDriverSettings(enabled);
  expect(settings).toMatchObject(enabled);
  expect(
    drivingBindings({ kind: 'practice' }, settings, true).drive.some((row) =>
      row.keyboard.startsWith('J +'),
    ),
  ).toBe(true);
});

it('keeps precise pedals and shift edges only on a versioned practice recording', () => {
  const practice = { version: 1, car: 'ae86', drill: 'switchbacks', uphill: false } as const;
  const recorder = new ReplayRecorder(4, practice);
  recorder.reset(71, 'fr_grand', 'Sport', FIXED_DT);
  const raw = makeInput(0.2030001);
  recorder.record(0, raw);
  raw.throttle = 0.2030002;
  recorder.record(1, raw);
  raw.gearShiftRequest = 1;
  recorder.record(2, raw);
  raw.gearShiftRequest = 0;
  recorder.record(3, raw);
  const saved = recorder.export();
  const parsed = parseReplayDocument(JSON.parse(JSON.stringify(saved)))!;
  expect(parsed.driftPractice).toEqual(practice);
  const active = makeInput();
  expect(
    parsed.samples.map((sample) => {
      applyReplaySample(active, sample);
      return [active.throttle, active.gearShiftRequest];
    }),
  ).toEqual([
    [0.2030001, 0],
    [0.2030002, 0],
    [0.2030002, 1],
    [0.2030002, 0],
  ]);
  expect(
    parseReplayDocument({ ...saved, driftPractice: { ...practice, version: 2 } })?.driftPractice
      ?.version,
  ).toBe(2);
  expect(parseReplayDocument({ ...saved, driftPractice: { ...practice, version: 3 } })).toBeNull();
  expect(
    parseReplayDocument({ ...saved, driftPractice: { ...practice, drill: 'full' } }),
  ).toBeNull();
  expect(
    parseReplayDocument({ ...saved, driftPractice: { ...practice, version: 2, drill: 'full' } })
      ?.driftPractice?.drill,
  ).toBe('full');
  raw.steer = 1;
  recorder.record(4, raw);
  expect(() => recorder.export()).toThrow(/Incomplete/);
});
