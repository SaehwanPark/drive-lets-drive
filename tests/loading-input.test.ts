import { expect, it, onTestFinished, vi } from 'vitest';
import { makeInput } from '../dev/headless/scenarios';
import { InputAdapter } from '../src/input/input-adapter';
import type { VehicleSnapshot } from '../src/shared/types';

it('discards loading actions, held keys and pedals until fresh input', () => {
  const target = new EventTarget();
  const trigger = { value: 0 };
  vi.stubGlobal('window', target);
  vi.stubGlobal('document', new EventTarget());
  vi.stubGlobal('navigator', {
    getGamepads: () => [{ connected: true, axes: [], buttons: { 7: trigger } }],
  });
  const reset = vi.fn();
  const input = new InputAdapter(target as HTMLElement, { deferUntilReady: true, onReset: reset });
  onTestFinished(() => {
    input.dispose();
    vi.unstubAllGlobals();
  });
  const key = (code: string, repeat = false) =>
    target.dispatchEvent(Object.assign(new Event('keydown'), { code, repeat }));
  const frame = makeInput();
  function sample() {
    input.readInto(frame, 1 / 60);
    input.advanceTick(frame, { gear: 1, forwardSpeedMs: 0 } as VehicleSnapshot);
    return [frame.throttle, frame.brake, frame.gearShiftRequest, reset.mock.calls.length];
  }

  input.resetForCircuit();
  key('KeyR');
  key('KeyE');
  key('KeyS');
  trigger.value = 1;
  input.attachAfterLoading();
  key('KeyS', true);
  expect(sample()).toEqual([0, 0, 0, 0]);
  trigger.value = 0;
  sample();
  trigger.value = 1;
  key('KeyR');
  expect(sample()).toEqual([1, 0, 0, 1]);
});
