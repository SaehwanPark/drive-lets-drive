import { expect, it, onTestFinished, vi } from 'vitest';
import { makeInput } from '../dev/headless/scenarios';
import { HeadlessSimulation } from '../src/core/simulation';
import { WHITEBOX_TEST_TRACK } from '../src/data/whitebox-track';
import { InputAdapter } from '../src/input/input-adapter';
import { AUTO_REVERSE_SPEED_MS } from '../src/shared/types';

async function practice() {
  const sim = await HeadlessSimulation.create({ layout: WHITEBOX_TEST_TRACK });
  const car = { ...sim.getSnapshot(), gear: 2, forwardSpeedMs: 14 };
  const target = new EventTarget();
  const trigger = { value: 0 };
  vi.stubGlobal('window', target);
  vi.stubGlobal('document', new EventTarget());
  vi.stubGlobal('navigator', {
    getGamepads: () => [{ connected: true, axes: [], buttons: { 6: trigger } }],
  });
  let paused = false;
  const input = new InputAdapter(target as HTMLElement, { onMenuKey: () => paused });
  onTestFinished(() => {
    input.dispose();
    vi.unstubAllGlobals();
    sim.dispose();
  });
  const frame = makeInput();
  function key(code: string, type = 'keydown', repeat = false) {
    target.dispatchEvent(Object.assign(new Event(type), { code, repeat }));
  }
  function tick() {
    input.readInto(frame, 1 / 60);
    input.advanceTick(frame, car);
    return frame.brake;
  }
  function toggle() {
    paused = !paused;
    input.suspend(true);
  }
  return { car, input, frame, trigger, key, tick, toggle };
}

it('continues only the brake key held across the menu, without repeat', async () => {
  const { key, tick, toggle, frame } = await practice();
  key('ArrowDown');
  key('KeyS');
  key('KeyW');
  key('KeyA');
  key('Space');
  expect(tick()).toBe(1);
  key('KeyE');
  toggle();
  key('KeyS', 'keyup');
  key('KeyS');
  toggle();
  expect(tick()).toBe(1);
  expect(frame).toMatchObject({ throttle: 0, steer: 0, handbrake: 0, gearShiftRequest: 0 });
  key('ArrowDown', 'keyup');
  key('KeyS', 'keydown', true);
  expect(tick()).toBe(0);
  expect(frame.throttle).toBe(0);
});

it('forgets a brake on blur or restart and ignores menu-only presses', async () => {
  const { key, tick, toggle, input } = await practice();
  for (const cancel of [() => window.dispatchEvent(new Event('blur')), () => input.suspend()]) {
    key('KeyS');
    expect(tick()).toBe(1);
    toggle();
    key('ArrowDown');
    cancel();
    toggle();
    key('KeyS', 'keydown', true);
    expect(tick()).toBe(0);
    key('KeyS', 'keyup');
    key('ArrowDown', 'keyup');
  }
});

it('drops carried braking before reverse even between two ticks of one frame', async () => {
  const { key, tick, toggle, input, car, frame } = await practice();
  key('KeyS');
  tick();
  toggle();
  toggle();
  car.forwardSpeedMs = AUTO_REVERSE_SPEED_MS;
  expect(tick()).toBe(1);
  car.forwardSpeedMs -= 0.01;
  input.advanceTick(frame, car);
  expect(frame.brake).toBe(0);
  key('KeyS', 'keydown', true);
  expect(tick()).toBe(0);
  key('KeyS', 'keyup');
  key('KeyS');
  expect(tick()).toBe(1);
  toggle();
  toggle();
  expect(tick()).toBe(0);
});

it('still requires a held circuit trigger to return to neutral after a menu', async () => {
  const { trigger, tick, input } = await practice();
  input.resetForCircuit();
  trigger.value = 0.7;
  expect(tick()).toBe(0.7);
  input.suspend();
  expect(tick()).toBe(0);
  trigger.value = 0;
  tick();
  trigger.value = 0.4;
  expect(tick()).toBe(0.4);
});
