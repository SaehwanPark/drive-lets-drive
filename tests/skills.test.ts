import { expect, it, vi } from 'vitest';
import { grade, SkillsTest } from '../src/core/skills-test';
import { CENTER_SEED, skillsLayout } from '../src/data/skills-course';
import { HeadlessSimulation } from '../src/core/simulation';
import { makeInput } from '../dev/headless/scenarios';

it('marks only the actual speeding deduction, even when other penalties coincide', async () => {
  const sim = await HeadlessSimulation.create({ layout: skillsLayout(), seed: CENTER_SEED });
  try {
    const test = new SkillsTest(sim);
    const input = makeInput(1);
    const vehicle = sim.getSnapshot();
    const sample = { speedKmh: 68, totalCollisions: 0, destructiblesHit: 0 };
    vi.spyOn(sim, 'getSnapshot').mockImplementation(() => ({ ...vehicle, ...sample }));
    for (let i = 0; i < 59; i++) test.step(input);
    sample.speedKmh = 67;
    sample.totalCollisions = sample.destructiblesHit = 1;
    test.step(input);
    expect(test.score).toBe(94); // Contact and cone alone also cost six.
    expect(test.lastSpeedPenaltyTick).toBe(-Infinity);

    sample.speedKmh = 68;
    for (let i = 0; i < 59; i++) test.step(input);
    expect(test.score).toBe(94);
    sample.totalCollisions++;
    test.step(input);
    expect(test.score).toBe(84);
    expect(test.lastSpeedPenaltyTick).toBe(120);
    test.step(input);
    sample.speedKmh = 41;
    test.step(input);
    expect(test.lastSpeedPenaltyTick).toBe(120);
    expect(test.acceleration).toBeGreaterThan(0);
    test.restart();
    expect(test.lastSpeedPenaltyTick).toBe(-Infinity);
    expect(test.acceleration).toBe(0);
  } finally {
    sim.dispose();
  }
});

it('requires every gate, rolls back the current section and keeps exact grade boundaries', async () => {
  expect([100, 95, 94, 85, 84, 70, 69, 60, 59].map(grade)).toEqual([
    'S',
    'S',
    'A',
    'A',
    'B',
    'B',
    'C',
    'C',
    'F',
  ]);
  const sim = await HeadlessSimulation.create({ layout: skillsLayout(), seed: CENTER_SEED });
  try {
    const test = new SkillsTest(sim);
    for (let i = 0; i < 2; i++) {
      for (let k = 0; k < 1200 && !test.fault; k++) test.step(makeInput(1));
      expect(test.fault).toBe('fast');
      expect(test.score).toBe(94);
      test.restart();
      expect(test.score).toBe(100);
    }
    expect(test.retries).toBe(2);
    sim.teleportToPose(-280, -331, Math.PI / 2);
    test.step(makeInput());
    expect(test.fault).toBe('miss');
    expect(test.passed).toBe(false);
    const slalom = new SkillsTest(sim, 'slalom');
    for (let i = 0; i < 1800 && !slalom.fault; i++) slalom.step(makeInput(0.25));
    expect(slalom.fault).toBe('miss');
    expect(slalom.passed).toBe(false);
  } finally {
    sim.dispose();
  }
});
