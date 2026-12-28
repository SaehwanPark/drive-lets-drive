import { afterEach, expect, it, vi } from 'vitest';
import { DriveClock } from '../src/drive-clock';
import { FixedTimestepLoop } from '../src/core/fixed-loop';

afterEach(() => vi.unstubAllGlobals());

function rig() {
  let timer = () => {};
  let running = false;
  let enabled = true;
  let ticks = 0;
  let now = 0;
  let last = 0;
  vi.stubGlobal('performance', { now: () => now });
  vi.stubGlobal('window', {
    setInterval(callback: () => void) {
      expect(running).toBe(false);
      timer = callback;
      running = true;
      return 42;
    },
    clearInterval(id: number) {
      expect(id).toBe(42);
      running = false;
    },
  });
  const loop = new FixedTimestepLoop();
  const steps: number[] = [];
  const clock = new DriveClock(
    loop.stepSec,
    () => enabled,
    (dt, at) => {
      last = at;
      steps.push(dt);
      loop.advance(dt, () => ticks++);
    },
  );
  return {
    clock,
    steps,
    paused(on: boolean) {
      enabled = !on;
    },
    draw(at: number) {
      return clock.service(last, at);
    },
    pulse(at: number) {
      now = at;
      timer();
    },
    state() {
      return [running, ticks];
    },
  };
}

it('keeps taking controls during a pending submission without reading a shift twice', async () => {
  const r = rig();
  expect(r.draw(3)).toBe(true);
  expect(r.steps).toEqual([]);
  r.pulse(12);
  r.draw(12);
  expect(r.steps).toEqual([0.012]);
  let finish!: () => void;
  r.clock.submitted(
    new Promise<void>((resolve) => {
      finish = resolve;
    }),
  );
  // The browser is occupied for a synchronous section of the submission.
  // The next timer calls drain it while the GPU still has work queued.
  for (const at of [107, 115, 125, 135, 145, 155, 165, 175, 185, 195, 205]) r.pulse(at);
  expect(r.clock.waiting).toBe(true);
  expect(Math.max(...r.steps)).toBe(0.05);
  expect(r.state()).toEqual([true, 24]);
  expect(r.steps.reduce((sum, t) => sum + t, 0)).toBeCloseTo(0.205);
  finish();
  await Promise.resolve();
  expect(r.clock.waiting).toBe(false);
  r.clock.stop();
});

it('does not inherit paused time or wake after disposal or a failed submission', async () => {
  const r = rig();
  r.draw(17);
  r.paused(true);
  r.pulse(200);
  expect(r.state()).toEqual([false, 2]);
  r.paused(false);
  // The session resets its own origin when resuming.
  r.clock.service(10000, 10009);
  expect(r.state()).toEqual([true, 3]);
  r.clock.submitted(Promise.reject(new Error('lost')));
  r.clock.stop();
  await Promise.resolve();
  r.pulse(10100);
  expect(r.clock.waiting).toBe(false);
  expect(r.state()).toEqual([false, 3]);
});
