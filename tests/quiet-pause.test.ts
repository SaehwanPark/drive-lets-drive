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
