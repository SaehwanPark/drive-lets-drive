import { readFileSync } from 'node:fs';
import { type Mesh, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';
import { imprezaDriver } from '../src/renderer/impreza-driver';
import { passengerDoor } from '../src/renderer/passenger-door';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { mountainPreset } from '../src/shared/mountain-cars';

const data = Uint8Array.from(readFileSync('public/av/cars/gc8.glb'));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(data.buffer, '');
const at = (name: string) => scene.getObjectByName(name)!;
const point = (name: string) => at(name).getWorldPosition(new Vector3());

it('uses the GC8 outlet and right eye with a live door hinge and left tach', () => {
  expect(at('Coupe').userData.build).toBe('impreza-1999');
  expect(at('Cabin').position.length()).toBeLessThan(1e-6);
  const eye = point('DriverEye');
  expect(eye.distanceTo(point('Camera_Eye'))).toBeLessThan(1e-6);
  expect(eye.x).toBeCloseTo(0.335, 5);
  expect(point('Handwheel').sub(eye).y).toBeCloseTo(-0.344, 5);
  expect(point('Camera_Chase').z).toBeCloseTo(4.525, 5);
  const install = new EngineAnchors(mountainPreset('gc8').mountain!);
  const outlet = at('Chrome_edge') as Mesh;
  outlet.updateWorldMatrix(true, false);
  outlet.geometry.computeBoundingBox();
  const bounds = outlet.geometry.boundingBox!.clone().applyMatrix4(outlet.matrixWorld);
  expect(bounds.getCenter(new Vector3()).x).toBeCloseTo(install.outletX, 5);
  expect(bounds.max.z).toBeCloseTo(install.outlet, 5);
  expect(bounds.getSize(new Vector3()).x).toBeCloseTo(0.093, 5);
  expect(at('RoadSpeed').userData.limitFraction).toBeCloseTo(180 / 320, 5);
  for (const dial of ['EngineSpeed', 'RoadSpeed']) {
    const p = at(dial);
    expect(p.position.length()).toBeLessThan(0.00001);
    expect(p.userData.windowX).toBe(dial === 'EngineSpeed' ? -60 : 60);
    expect(p.userData.windowY).toBeCloseTo(-7.6);
    expect(at('DialMount').worldToLocal(point(dial)).x).toBeCloseTo(p.userData.windowX * 0.001, 5);
  }
  const door = passengerDoor(at('Body'))!;
  const shut = door.handle.clone();
  const glass = point('DoorHingeR');
  door.swing(0.91);
  expect(door.handle.x).toBeGreaterThan(shut.x + 0.7);
  expect(eye.distanceTo(point('DriverEye'))).toBeLessThan(1e-6);
  expect(glass.distanceTo(point('DoorHingeR'))).toBeLessThan(1e-6);
  door.dispose();
  expect(shut.distanceTo(door.handle)).toBeLessThan(0.00001);
});

const move = imprezaDriver(at('Cabin'), at('Handwheel'));
const v = {
  simTimeSec: 0,
  gear: 1,
  engineRpm: 5120,
  engineLoad: 0.93,
  speedKmh: 40,
  brakingLightsOn: false,
  steeringAngleRad: 0,
  yawRateRadS: 0,
};
const distance = () => point('GripL').distanceTo(point('Knob'));
const lengths = () =>
  ['L', 'R'].flatMap((side) => [
    point('Shoulder' + side).distanceTo(point('Elbow' + side)),
    point('Elbow' + side).distanceTo(point('Wrist' + side)),
  ]);

it('moves across the slot only on confirmed shifts and returns the elbow to the rim', () => {
  move(false);
  const fixed = lengths();
  for (let i = 0; i < 24; i++) move(true, { ...v, simTimeSec: i / 50, engineRpm: 5120 + 80 * i });
  const first = point('Knob');
  expect(at('Hip').visible).toBe(false);
  expect(distance()).toBeLessThan(0.13);
  expect(distance()).toBeGreaterThan(0.025);
  for (const t of [0.48, 0.52, 0.55, 0.6]) {
    const step = { ...v, simTimeSec: t, gear: 2, engineRpm: 4150 };
    move.observeShift(step);
    move(true, step);
    expect(distance()).toBeLessThan(0.00001);
    expect(point('GripR').distanceTo(point('Handwheel'))).toBeCloseTo(0.174, 5);
    lengths().forEach((value, i) => expect(value).toBeCloseTo(fixed[i]!, 5));
  }
  expect(point('Knob').z - first.z).toBeGreaterThan(0.068);
  move(false, { ...v, simTimeSec: 0.86, gear: 2 });
  expect(at('Hip').visible).toBe(true);
  expect(distance()).toBeGreaterThan(0.3);
});

it('keeps both grips available on lift, sudden downshift, full lock and recovery', () => {
  move(false);
  const fixed = lengths();
  for (let i = 0; i < 22; i++) move(true, { ...v, simTimeSec: i / 50, engineRpm: 5120 + 80 * i });
  const first = point('Knob');
  for (let i = 22; i <= 34; i++)
    move(true, { ...v, engineLoad: 0, simTimeSec: i / 50, engineRpm: 6790 - (i - 21) * 28 });
  expect(point('Knob').distanceTo(first)).toBeLessThan(0.00001);
  for (const [i, steer] of [0, 0.31, -0.18, 0.61, -0.61, 0.01].entries()) {
    move(true, {
      ...v,
      simTimeSec: i === 5 ? 0.01 : 0.71 + i * 0.1,
      steeringAngleRad: steer,
      gear: i === 0 ? 3 : 2,
    });
    expect(at('Handwheel').rotation.z).toBeCloseTo(steer * 11.8, 5);
    expect(distance()).toBeGreaterThan(0.2);
    lengths().forEach((value, j) => expect(value).toBeCloseTo(fixed[j]!, 5));
  }
  move(false);
  expect(at('Pilot').visible).toBe(false);
  expect(at('Selector').rotation.x).toBe(0);
});
