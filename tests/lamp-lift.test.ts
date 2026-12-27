import { expect, it } from 'vitest';
import { Group } from 'three';
import { lampLift } from '../src/renderer/lamp-lift';

function lights() {
  const frame = new Group();
  const pair = ['L', 'R'].map((side) => {
    const hinge = new Group(),
      head = new Group();
    hinge.name = 'Lift_' + side;
    head.name = 'Head_' + side;
    hinge.userData.openRadians = 0.47;
    frame.add(hinge);
    hinge.add(head);
    return hinge;
  });
  return { frame, left: pair[0]!, right: pair[1]! };
}

it('reverses at the current angle, synchronizes the two lamps and stops at the limits', () => {
  const { frame, left, right } = lights();
  const drive = lampLift(frame, true)!;
  drive(false, 1);
  expect(left.rotation.x).toBe(0);
  drive(true, 0.19);
  expect(left.rotation.x).toBeCloseTo(0.235, 9);
  drive(false, 0);
  expect(right.rotation.x).toBe(left.rotation.x);
  drive(false, 0.1);
  expect(left.rotation.x).toBeLessThan(0.235);
  expect(right.rotation.x).toBeGreaterThan(0);
  drive(true, 1);
  expect(right.rotation.x).toBe(0.47);
  drive(false, 1);
  expect(left.rotation.x).toBe(0);
  expect(right.rotation.x).toBe(0);
});

it('restores after a late load, leaves fixed lamps alone and rejects broken rigs', () => {
  const { frame, left, right } = lights();
  lampLift(frame, true)!(true, 0);
  expect(right.rotation.x).toBe(0.47);
  left.userData.openRadians = Number.NaN;
  expect(() => lampLift(frame, true)).toThrow();
  left.userData.openRadians = 0.47;
  left.clear();
  expect(() => lampLift(frame, true)).toThrow();
  left.removeFromParent();
  expect(() => lampLift(frame, true)).toThrow();
  frame.clear();
  expect(lampLift(frame, false)).toBeUndefined();
  expect(() => lampLift(frame, true)).toThrow();
});

it('keeps both popup strokes independent across a reversal and refuses a single hinge', () => {
  const small = lights(),
    tall = lights();
  tall.left.userData.openRadians = tall.right.userData.openRadians = 0.586;
  const first = lampLift(small.frame, true)!,
    second = lampLift(tall.frame, true)!;
  first(true, 0);
  second(false, 0);
  second(true, 0.19);
  expect(tall.left.rotation.x).toBeCloseTo(0.293, 9);
  first(false, 0.38);
  second(true, 0.19);
  expect(tall.right.rotation.x).toBe(0.586);
  expect(small.right.rotation.x).toBe(0);
  tall.left.removeFromParent();
  expect(() => lampLift(tall.frame, true)).toThrow('Invalid headlamp assembly');
});
