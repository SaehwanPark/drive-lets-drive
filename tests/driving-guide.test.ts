import { expect, it } from 'vitest';
import { drivingBindings, type GuideMode } from '../src/hud/driving-guide';

const keyboard = { language: 'en', scheme: 'keyboard' } as const;
function bindings(mode: GuideMode, canShift = true) {
  const { drive, view } = drivingBindings(mode, keyboard, canShift);
  return [...drive, ...view];
}

it('only offers the mountain controls that can be used in this run', () => {
  const drill = bindings({ kind: 'mountain', recovery: 'restart' });
  expect(drill.filter((b) => b.pad).map((b) => b.pad)).toEqual([
    'RT',
    'LT',
    'Left stick',
    'A / B',
    'Start',
    'LB',
    'L3',
  ]);
  expect(drill.map((b) => b.keyboard)).toEqual(
    expect.arrayContaining(['Esc / P', 'K', 'N', 'I', 'M', 'Q / E']),
  );
  expect(drill.some((b) => ['G', 'C', 'F', 'L'].includes(b.keyboard))).toBe(false);
  const trip = bindings({ kind: 'mountain', recovery: 'trip' }, false);
  expect(trip.find((b) => b.keyboard === 'R')?.action).toBe('Restart round trip');
  expect(trip.some((b) => b.keyboard === 'Q / E')).toBe(false);
  expect(
    bindings({ kind: 'mountain', recovery: 'recover', ghost: true }).find((b) => b.keyboard === 'G')
      ?.pad,
  ).toBeUndefined();
});

it('shows lighting control in practice and keeps it out of the license tests', () => {
  expect(bindings({ kind: 'practice' }).find((b) => b.keyboard === 'L')?.action).toBe(
    'Time of day',
  );
  for (const kind of ['skills', 'road'] as const)
    expect(bindings({ kind }).some((b) => b.keyboard === 'L')).toBe(false);
});

it('distinguishes the same shortcuts in other sessions and warns before disqualification', () => {
  const circuit = bindings({ kind: 'circuit', recovery: 'recover', ghost: true });
  expect(circuit.find((b) => b.keyboard === 'G')?.pad).toBe('X');
  expect(
    bindings({ kind: 'mountain', recovery: 'withdraw' }).find((b) => b.keyboard === 'R')?.action,
  ).toMatch(/disqualifies/);
  const city = bindings({ kind: 'city', dispatch: true, garage: true });
  expect(city.find((b) => b.keyboard === 'G')?.action).toBe('Garage');
  expect(city.some((b) => b.keyboard === 'K')).toBe(false);
  expect(bindings({ kind: 'skills' }).some((b) => b.keyboard === 'N')).toBe(false);
});
