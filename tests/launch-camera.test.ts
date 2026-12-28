import { it, expect } from 'vitest';
import { PerspectiveCamera, Vector3 } from 'three';
import { LaunchCamera } from '../src/renderer/launch-camera';
import { ChaseClearance } from '../src/renderer/chase-clearance';
import { NearChase } from '../src/renderer/near-chase';
import { mountainPreset } from '../src/shared/mountain-cars';
import { WHITEBOX_TEST_TRACK } from '../src/data/whitebox-track';
import type { RawInputFrame } from '../src/shared/types';

const idle: RawInputFrame = {
  throttle: 0,
  brake: 0,
  steer: 0,
  handbrake: 0,
  gearShiftRequest: 0,
  mouseSteerNorm: 0,
  freelookYaw: 0,
  freelookPitch: 0,
  isDigitalSteer: true,
};

it('skips immediately on every driving command without consuming it or leaking the launch lens', () => {
  const intro = new LaunchCamera(),
    car = new Vector3(),
    camera = new PerspectiveCamera(57, 1.8);
  for (const key of Object.keys(idle).filter((k) => k !== 'isDigitalSteer')) {
    const raw = { ...idle, [key]: 1 };
    camera.position.set(0, 1.7, 7);
    camera.lookAt(car);
    intro.begin(2.25);
    intro.onInput(idle);
    intro.show(camera, car, 1 / 60);
    expect(camera.fov).toBe(42);
    expect((Math.atan2(camera.position.x, camera.position.z) * 180) / Math.PI).toBeCloseTo(35);
    intro.onInput(Object.freeze(raw));
    expect(intro.active).toBe(false);
    intro.restore(camera);
    expect(camera.fov).toBe(57);
    expect(raw).toEqual({ ...idle, [key]: 1 });
  }
});
it('allows the short default chase to introduce the car and skips a compressed arm', () => {
  const camera = new PerspectiveCamera(57, 1.6);
  const car = new Vector3();
  const intro = new LaunchCamera();
  const half = mountainPreset('r32').halfLengthM;
  camera.position.set(0, 1.05, half + 2.57);
  camera.lookAt(car);
  intro.begin(half);
  intro.show(camera, car, 1 / 60);
  expect(intro.active).toBe(true);
  expect(camera.fov).toBe(42);
  intro.restore(camera);
  camera.position.set(0, 1.05, half + 1);
  intro.begin(half);
  intro.show(camera, car, 1 / 60);
  expect(intro.active).toBe(false);
  expect(camera.fov).toBe(57);
});
it('abandons an obstructed orbit without disturbing the ordinary chase arm', () => {
  const clearance = new ChaseClearance({ ...WHITEBOX_TEST_TRACK, walls: [] });
  clearance.add(3, 4.4, 0.8, 1.1, 14, 0);
  const camera = new PerspectiveCamera(62, 1.8);
  const eye = new Vector3(0, 2.6, 7),
    car = new Vector3();
  const intro = new LaunchCamera();
  camera.position.copy(eye);
  camera.lookAt(car);
  intro.begin(2.25);
  intro.show(camera, car, 1 / 60, clearance);
  expect(intro.active).toBe(false);
  expect(camera.position).toEqual(eye);
  expect(camera.fov).toBe(62);
  clearance.resolve(car, camera.position, car, 1 / 60);
  expect(camera.position).toEqual(eye);
});
it('returns to the live chase within 0.83 seconds plus one display frame', () => {
  for (const fps of [20, 60, 120]) {
    const base = new PerspectiveCamera(56, 1.8),
      car = new Vector3(50, 2, 18);
    base.position.set(44, 4.65, 21);
    base.lookAt(58, 2.82, 14);
    const intro = new LaunchCamera(),
      camera = base.clone();
    intro.begin(2.2);
    let n = 0;
    while (intro.active && n < fps * 2) {
      intro.restore(camera);
      camera.position.copy(base.position);
      camera.quaternion.copy(base.quaternion);
      intro.show(camera, car, 1 / fps);
      n++;
    }
    expect(n / fps).toBeGreaterThanOrEqual(0.83);
    expect(n / fps).toBeLessThanOrEqual(0.83 + 1 / fps);
    intro.restore(camera);
    expect(camera.fov).toBe(56);
    expect(camera.position.distanceTo(base.position)).toBeLessThan(0.09);
    expect(camera.quaternion.angleTo(base.quaternion)).toBeLessThan(0.02);
  }
});
it('follows the grade in elapsed time and restores the parked framing on recovery', () => {
  const grades: number[] = [];
  for (const fps of [20, 30, 60, 120]) {
    const lens = new NearChase(mountainPreset('r32'));
    for (let i = 0; i < fps; i++) lens.update(0.6, 1.8, 0.05, false, 1 / fps);
    expect(lens.grade).toBeGreaterThan(0.04);
    expect(lens.grade).toBeLessThan(0.05);
    for (let i = 0; i < fps; i++) lens.update(0.6, 1.8, 0, false, 1 / fps);
    grades.push(lens.grade);
    lens.reset();
    lens.update(0, 1.6, 0, false);
    expect(lens.grade).toBe(0);
    expect(lens.height).toBeCloseTo(0.78);
    lens.reset(0.014);
    lens.update(0, 1.6, 0.014, false);
    expect(lens.height).toBeCloseTo(1.4);
    lens.reset(-0.08);
    lens.update(0, 1.6, -0.08, false, 0, 1);
    expect(lens.height).toBeCloseTo(0.64);
  }
  expect(Math.max(...grades) - Math.min(...grades)).toBeLessThan(1e-9);
});
