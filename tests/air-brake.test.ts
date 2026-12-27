import { Group } from 'three';
import { expect, it } from 'vitest';
import { airBrake } from '../src/renderer/air-brake';

function make() {
  const root = new Group(),
    shaft = new Group(),
    foil = new Group();
  root.add(shaft);
  shaft.name = 'FlapPivot';
  shaft.userData.openRadians = -0.52;
  foil.name = 'UpperPlane';
  shaft.add(foil);
  return { root, shaft, foil };
}
const speed = { speedKmh: 137, brakingLightsOn: false },
  slow = { ...speed, speedKmh: 38, brakingLightsOn: true },
  stop = { ...speed, brakingLightsOn: true };

it('settles a late load, ignores low speeds, and isolates the two cars', () => {
  const a = make(),
    b = make(),
    local = airBrake(a.root, true)!,
    other = airBrake(b.root, true)!;
  local(slow, 1);
  other(stop, 0);
  expect(Math.abs(a.shaft.rotation.x)).toBe(0);
  expect(b.shaft.rotation.x).toBe(-0.52);
  local(stop, 0.125);
  expect(a.shaft.rotation.x).toBeCloseTo(-0.26, 8);
  local(speed, 0);
  expect(a.shaft.rotation.x).toBeCloseTo(-0.26, 8);
  local(slow, 0.1);
  expect(a.shaft.rotation.x).toBeGreaterThan(-0.26);
  expect(b.shaft.rotation.x).toBe(-0.52);
});

it.each([20, 30, 60, 120])('reverses continuously without exceeding the travel at %i Hz', (fps) => {
  const { root, shaft } = make();
  const run = airBrake(root, true)!;
  run(speed, 0);
  for (const state of [stop, speed]) {
    let last = shaft.rotation.x;
    for (let i = 0; i < fps * 0.4; i++) {
      run(state, 1 / fps);
      const angle = shaft.rotation.x;
      expect(angle).toBeGreaterThanOrEqual(-0.52);
      expect(angle).toBeLessThanOrEqual(0);
      expect((angle - last) * (state.brakingLightsOn ? -1 : 1)).toBeGreaterThanOrEqual(0);
      last = angle;
    }
    expect(last).toBeCloseTo(state.brakingLightsOn ? -0.52 : 0);
  }
});

it('fails closed on a missing, orphaned or reversed flap', () => {
  expect(airBrake(new Group(), false)).toBeUndefined();
  expect(() => airBrake(new Group(), true)).toThrow('Invalid rear flap');
  const { root, shaft, foil } = make();
  for (const angle of [0, 0.52, -2, NaN, '-0.52']) {
    shaft.userData.openRadians = angle;
    expect(() => airBrake(root, true)).toThrow('Invalid rear flap');
  }
  shaft.userData.openRadians = -0.52;
  foil.removeFromParent();
  expect(() => airBrake(root, true)).toThrow('Invalid rear flap');
});
