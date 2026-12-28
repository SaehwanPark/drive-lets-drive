import { expect, it, onTestFinished, vi } from 'vitest';
import { InputAdapter } from '../src/input/input-adapter';
import { makeInput } from '../dev/headless/scenarios';

it('keeps the driving frame until a canvas click and consumes held controls', () => {
  const win = new EventTarget();
  const doc = Object.assign(new EventTarget(), { hidden: false, hasFocus: () => true });
  const pedal = { value: 0 };
  vi.stubGlobal('window', win);
  vi.stubGlobal('document', doc);
  vi.stubGlobal('navigator', {
    getGamepads: () => [{ connected: true, axes: [], buttons: { 7: pedal } }],
  });
  const change = vi.fn();
  let menu = false;
  const input = new InputAdapter(win as HTMLElement, {
    deferUntilReady: true,
    canQuietPause: () => !menu,
    onQuietChange: change,
    onPauseToggle: () => {
      menu = true;
    },
  });
  onTestFinished(() => {
    input.dispose();
    vi.unstubAllGlobals();
  });
  const key = (code: string, repeat = false) =>
    win.dispatchEvent(Object.assign(new Event('keydown'), { code, repeat }));
  const click = (button = 0) =>
    win.dispatchEvent(Object.assign(new Event('click'), { button, detail: 1 }));
  win.dispatchEvent(new Event('blur'));
  expect(change).not.toHaveBeenCalled();
  input.attachAfterLoading();
  key('KeyS');
  win.dispatchEvent(new Event('blur'));
  doc.dispatchEvent(new Event('mouseleave'));
  win.dispatchEvent(new Event('focus'));
  win.dispatchEvent(new Event('mouseenter'));
  click(2);
  expect(change.mock.calls).toEqual([[true]]);
  key('KeyE');
  pedal.value = 1;
  click();
  key('KeyS', true);
  const frame = makeInput();
  input.readInto(frame, 0.01);
  expect([frame.throttle, frame.brake, frame.gearShiftRequest]).toEqual([0, 0, 0]);
  expect(change.mock.calls).toEqual([[true], [false]]);
  doc.hidden = true;
  doc.dispatchEvent(new Event('visibilitychange'));
  doc.hidden = false;
  doc.dispatchEvent(new Event('visibilitychange'));
  expect(input.quiet).toBe(true);
  key('Escape');
  expect(menu).toBe(true);
  win.dispatchEvent(new Event('blur'));
  click();
  expect(input.quiet).toBe(false);
  expect(menu).toBe(true);
});

it('distinguishes a focused pointer unlock from an app switch', () => {
  const win = new EventTarget();
  let focused = true;
  const doc = Object.assign(new EventTarget(), {
    hasFocus: () => focused,
    pointerLockElement: null as EventTarget | null,
  });
  vi.stubGlobal('window', win);
  vi.stubGlobal('document', doc);
  const menu = vi.fn();
  const input = new InputAdapter(win as HTMLElement, {
    canQuietPause: () => true,
    onPointerLockLost: menu,
  });
  onTestFinished(() => {
    input.dispose();
    vi.unstubAllGlobals();
  });
  input.setScheme('mouse_steer');
  function lock(value: boolean) {
    doc.pointerLockElement = value ? win : null;
    doc.dispatchEvent(new Event('pointerlockchange'));
  }
  lock(true);
  doc.dispatchEvent(new Event('mouseleave'));
  expect(input.quiet).toBe(false);
  lock(false);
  expect(menu).toHaveBeenCalledOnce();
  lock(true);
  focused = false;
  lock(false);
  expect(input.quiet).toBe(true);
  expect(menu).toHaveBeenCalledOnce();
});
