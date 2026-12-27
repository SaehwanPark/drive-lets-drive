import { it, expect } from 'vitest';
import { RaceBoard } from '../src/shared/circuit/race';
import { duelVerdict, FinishSequence, legVerdict, raceVerdict } from '../src/shared/circuit/finish';

it('follows the official finish, including ties at the exact interpolated stamp', () => {
  const entrant = (finish: number) => ({
    finish,
    distance: 100,
    completed: 1,
    gate: 8,
    fault: null,
  });
  const player = entrant(12000);
  function outcome(theirTime: number) {
    return raceVerdict(new RaceBoard([player, entrant(theirTime)], 1));
  }
  expect(outcome(12000.001)).toBe('win');
  expect(outcome(12000)).toBe('tie');
  expect(outcome(11999.999)).toBe('finish');
  expect(raceVerdict(new RaceBoard([{ ...entrant(-1), fault: 'recovery' }, entrant(-1)], 1))).toBe(
    'fault',
  );
  const judge = { over: false, winner: 1, decision: 'pass' as const };
  expect(duelVerdict(judge)).toBeUndefined();
  judge.over = true;
  expect(duelVerdict(judge)).toBe('loss');
  expect(legVerdict('draw', judge)).toBe('tie');
});

it('gives a single pass pulse, finish and first-receipt accent independent of redraws', () => {
  const cues = new FinishSequence();
  expect(cues.read(undefined, 8, 0, false, 0)).toBeUndefined();
  expect(cues.read(undefined, 7, 1, false, 0)).toBe('pass');
  expect(cues.gain).toBe(1);
  expect(cues.read(undefined, 7, 2, false, 0)).toBeUndefined();
  expect(cues.gain).toBe(0);
  expect(cues.read('win', 0, 3, true, 1)).toBe('win');
  expect(cues.read('win', 0, 3.1, true, 1)).toBe('award');
  expect(cues.read('win', 0, 3.2, true, 1)).toBeUndefined();
  cues.restart();
  expect(cues.read(undefined, 1, 4, false, 1)).toBeUndefined();
  expect(cues.read('fault', 0, 5, false, 1)).toBe('fault');
});
