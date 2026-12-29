import { expect, it } from 'vitest';
import { skillsLayout } from '../src/data/skills-course';
import { brakeBox, yardMarkers } from '../src/renderer/braking-range';

it('reserves a single worn stop box without losing the terminal bay or the next slalom gate', () => {
  const layout = skillsLayout();
  const original = layout.laneMarkers.slice();
  const target = brakeBox(layout)!;
  const marks = yardMarkers(layout);
  expect(target).toMatchObject({ x: 210, z: 145, halfWidthX: 3, halfLengthZ: 9 });
  expect(marks.filter((m) => m.trainingMark === 'stop')).toMatchObject([
    { x: -280, z: -331, halfLengthZ: 4.5 },
  ]);
  expect(marks.filter((m) => m.trainingMark === 'gate')).toEqual(
    original.filter((m) => m.trainingMark === 'gate'),
  );
  expect(marks.some((m) => m.trainingMark === 'guide' && m.z > 134.65 && m.z < 155.35)).toBe(false);
  expect(marks.some((m) => m.trainingMark === 'guide' && m.z < 134 && m.z > 109)).toBe(true);
  const finalGuides = marks.filter((m) => m.trainingMark === 'guide' && m.x < -250);
  expect(finalGuides.length).toBeGreaterThan(0);
  expect(finalGuides.every((m) => m.x - m.halfLengthZ >= -275.5)).toBe(true);
  expect(layout.laneMarkers).toEqual(original);
});
