import { readFileSync } from 'node:fs';
import { Box3, PerspectiveCamera, Raycaster, Vector2, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';
import { civicDriver } from '../src/renderer/civic-driver';
import { passengerDoor } from '../src/renderer/passenger-door';

async function car() {
  const bytes = readFileSync('public/av/cars/ff_compact.glb');
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(bytes).buffer, '');
  return scene.getObjectByName('Body')!;
}

it('moves the Civic hand onto the lever once and keeps both grips on the rim in a turn', async () => {
  const cabin = (await car()).getObjectByName('Cabin')!;
  const part = (name: string) => cabin.getObjectByName(name)!;
  const wheel = part('Handwheel');
  const pose = civicDriver(cabin, wheel);
  const driver = part('Occupant');
  const arm = part('GripR');
  const motion = {
    simTimeSec: 0,
    steeringAngleRad: 0,
    gear: 1,
    engineRpm: 5100,
    engineLoad: 0.9,
    speedKmh: 45,
    yawRateRadS: 0,
  };
  expect(driver.visible).toBe(false);
  pose(false, motion);
  expect(driver.visible && part('DriverBody').visible).toBe(true);
  pose(true, { ...motion, simTimeSec: 0.02, engineRpm: 5800 });
  pose(true, { ...motion, simTimeSec: 0.2, gear: 2, engineRpm: 3900 });
  expect(part('DriverBody').visible).toBe(false);
  const grip = arm.localToWorld(new Vector3(0.157, 0.049, 0.003));
  expect(grip.distanceTo(part('LeverTarget').getWorldPosition(new Vector3()))).toBeLessThan(1e-5);
  expect(part('GripL').position.length()).toBe(0);
  pose(true, { ...motion, simTimeSec: 0.47, gear: 2 });
  expect(arm.position.length()).toBe(0);
  const turn = { ...motion, steeringAngleRad: 0.2, engineRpm: 5900 };
  pose(true, { ...turn, simTimeSec: 0.51 });
  pose(true, { ...turn, simTimeSec: 0.69 });
  expect(arm.position.length()).toBe(0);
  expect(Math.abs(wheel.rotation.z)).toBeGreaterThan(0.5);
  pose(false);
  expect(driver.visible).toBe(false);
  expect(wheel.rotation.z).toBe(0);
});

it('clears all three Chestnut lenses at the original eye and closes the dash below the glass', async () => {
  const cabin = (await car()).getObjectByName('Cabin')!;
  const camera = new PerspectiveCamera(64, 1.6, 0.026, 70);
  camera.position.copy(cabin.getWorldPosition(new Vector3()));
  camera.rotation.x = -0.123;
  camera.updateMatrixWorld();
  cabin.updateWorldMatrix(true, true);
  const ray = new Raycaster();
  function hits(x: number, y: number) {
    ray.setFromCamera(new Vector2(x / 720 - 1, 1 - y / 450), camera);
    return ray.intersectObject(cabin, true);
  }
  // Broad northbound at z=233.43 in 1440 × 900. Include the red lens rim.
  for (const y of [56, 70, 104, 137]) {
    for (const x of [883, 894, 905]) expect(hits(x, y)).toHaveLength(0);
  }
  expect(hits(1090, 596).length).toBeGreaterThan(0);
});

it('swings the recessed handle and the mirror with the Civic passenger door, then closes it', async () => {
  const body = await car();
  const door = passengerDoor(body)!;
  const centre = (name: string) =>
    new Box3().setFromObject(body.getObjectByName(name)!, true).getCenter(new Vector3());
  const pull = door.handle.clone();
  const mirror = centre('DoorMirrorRSilver');
  const fixed = centre('DoorMirrorLSilver');
  expect(door.width).toBeGreaterThan(0.8);
  door.swing(0.9);
  expect(door.handle.x - pull.x).toBeGreaterThan(0.6);
  expect(centre('DoorMirrorRSilver').distanceTo(mirror)).toBeGreaterThan(0.05);
  expect(centre('DoorMirrorLSilver').distanceTo(fixed)).toBeLessThan(1e-6);
  door.dispose();
  expect(door.handle.distanceTo(pull)).toBeLessThan(1e-6);
});
