import { readFileSync } from 'node:fs';
import { Box3, Mesh, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';
import { truenoDriver } from '../src/renderer/trueno-driver';
import { passengerDoor } from '../src/renderer/passenger-door';
import { lampLift } from '../src/renderer/lamp-lift';

const bytes = Uint8Array.from(readFileSync('public/av/cars/ae86.glb'));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(bytes.buffer, '');
const part = (key: string) => scene.getObjectByName(key)!;
const centre = (key: string) => part(key).getWorldPosition(new Vector3());

it('fits the real packed Trueno to its current right eye, beam pivots and mechanical outlets', () => {
  expect(part('Coupe').userData.build).toBe('trueno-1983');
  expect(centre('DriverEye').x).toBeCloseTo(0.316);
  // Real V transitions transport Cabin to a group already at the eye.
  expect(part('Cabin').parent).toBe(part('DriverEye'));
  expect(part('Cabin').position.length()).toBeLessThan(1e-6);
  expect(centre('Handwheel').sub(centre('DriverEye')).x).toBeCloseTo(0, 6);
  expect(centre('Camera_Eye').distanceTo(centre('DriverEye'))).toBeLessThan(0.00001);
  expect(centre('Camera_Chase').z).toBeCloseTo(4.4525);
  expect(part('RoadSpeed').userData.limitFraction).toBe(0.75);
  expect(part('EngineSpeed').userData.limitFraction).toBeUndefined();
  const lift = lampLift(part('Body'), true)!;
  lift(false, 1);
  const low = centre('Head_L').y;
  lift(true, 1);
  expect(centre('Head_L').y - low).toBeGreaterThan(0.13);
  expect(centre('Head_L').y).toBeCloseTo(centre('Head_R').y);
  lift(false, 1);
  expect(centre('Head_L').y).toBeCloseTo(low);
  let discs = 0;
  scene.traverse((item) => {
    if (item instanceof Mesh && item.material.name === 'Ground') {
      discs++;
      expect(item.geometry.hasAttribute('uv')).toBe(true);
    }
  });
  expect(discs).toBe(6);
  const door = passengerDoor(part('Body'))!;
  const silver = () => new Box3().setFromObject(part('MirrorSilverR')).getCenter(new Vector3());
  const handle = door.handle.clone(),
    q = silver();
  door.swing(0.92);
  expect(door.handle.x - handle.x).toBeGreaterThan(0.8);
  expect(silver().distanceTo(q)).toBeGreaterThan(0.06);
  door.dispose();
  expect(door.handle.distanceTo(handle)).toBeLessThan(1e-6);
});

const pose = truenoDriver(part('Cabin'), part('Handwheel'));
const state = {
  simTimeSec: 0,
  gear: 1,
  speedKmh: 39,
  steeringAngleRad: 0,
  engineLoad: 0.9,
  engineRpm: 5060,
  brakingLightsOn: false,
  yawRateRadS: 0,
};
const gap = () => centre('GripL').distanceTo(centre('Knob'));
const lengths = () =>
  ['L', 'R'].flatMap((s) => [
    centre('Upper' + s).distanceTo(centre('Fore' + s)),
    centre('Fore' + s).distanceTo(centre('Wrist' + s)),
  ]);

it('follows a five-speed 1–2 pull, with the right hand on the rim and one shoulder span', () => {
  pose(false);
  expect(part('Pilot').visible).toBe(false);
  const rest = lengths();
  for (let i = 0; i <= 22; i++)
    pose(true, { ...state, simTimeSec: i * 0.02, engineRpm: 5060 + 79 * i });
  expect(part('Hip').visible).toBe(false);
  expect(gap()).toBeGreaterThan(0.036);
  expect(gap()).toBeLessThan(0.111);
  const first = centre('Knob');
  for (const t of [0.46, 0.49, 0.53, 0.56]) {
    const now = { ...state, simTimeSec: t, gear: 2, engineRpm: 3950 };
    pose.observeShift(now);
    pose(true, now);
    expect(gap()).toBeLessThan(1e-5);
    expect(centre('GripR').distanceTo(centre('Handwheel'))).toBeCloseTo(0.181, 5);
    lengths().forEach((v, i) => expect(v).toBeCloseTo(rest[i]!, 5));
  }
  expect(centre('Knob').z - first.z).toBeGreaterThan(0.055);
  pose(false, { ...state, simTimeSec: 0.785, gear: 2, engineRpm: 4240 });
  expect(gap()).toBeGreaterThan(0.25);
  expect(part('Hip').visible).toBe(true);
});

it('withdraws on lift and leaves no late grab after sudden changes, rewind or opposite locks', () => {
  pose(false);
  for (let i = 0; i <= 18; i++)
    pose(true, { ...state, simTimeSec: i * 0.02, engineRpm: 5060 + 79 * i });
  const near = gap();
  for (let i = 19; i <= 31; i++)
    pose(true, { ...state, simTimeSec: i * 0.02, engineRpm: 6570 - 22 * i, engineLoad: 0 });
  expect(gap()).toBeGreaterThan(near + 0.08);
  for (const t of [0.65, 0.69, 0.75, 0.84, 0.12]) {
    pose(true, { ...state, simTimeSec: t, gear: 2 });
    expect(gap()).toBeGreaterThan(0.25);
  }
  const rest = lengths();
  for (const steer of [-0.61, -0.21, 0.16, 0.61]) {
    pose(true, { ...state, simTimeSec: 0.93 + steer, steeringAngleRad: steer });
    expect(Math.abs(part('Handwheel').rotation.z)).toBeCloseTo(Math.abs(steer * 14.1));
    lengths().forEach((v, i) => expect(v).toBeCloseTo(rest[i]!, 5));
  }
  pose(false);
  expect(part('Selector').rotation.x).toBe(0);
});
