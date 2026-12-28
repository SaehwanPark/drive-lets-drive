import { readFileSync } from 'node:fs';
import { Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';
import { skycrestDriver } from '../src/renderer/skycrest-driver';

it('fits the shipped sleeves to the rim, to the shifter and back to a parked car', async () => {
  const bytes = readFileSync('public/av/cars/r32.glb');
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(bytes).buffer, '');
  const cabin = scene.getObjectByName('Cabin')!;
  const part = (name: string) => cabin.getObjectByName(name)!;
  const centre = (name: string) => part(name).getWorldPosition(new Vector3());
  const wheel = part('Handwheel');
  const animate = skycrestDriver(cabin, wheel)!;
  expect(part('Occupant').visible).toBe(false);
  expect(part('Stowed').visible).toBe(true);

  const state = { steeringAngleRad: 0, gear: 1, simTimeSec: 8, speedKmh: 43, yawRateRadS: 0.3 };
  const arms = () => {
    for (const side of ['L', 'R']) {
      const elbow = centre('Forearm' + side);
      expect(elbow.distanceTo(centre('Sleeve' + side))).toBeCloseTo(0.268, 5);
      expect(elbow.distanceTo(centre('Palm' + side))).toBeCloseTo(0.228, 5);
    }
  };
  // Include each exchange of grips and the observed maximum at the apex.
  for (const sign of [1, -1]) {
    for (const radians of [0, 0.53, 1.015, 1.5, 1.985, 2.47, 2.739, 1.83, 0.71]) {
      state.steeringAngleRad = (sign * radians) / 12.4;
      animate(true, state);
      expect(part('Occupant').visible).toBe(true);
      expect(part('Stowed').visible).toBe(false);
      expect(part('HelmetPivot').visible).toBe(false);
      expect(wheel.rotation.z).toBeCloseTo(sign * radians);
      const nearest = Math.min(
        ...['GripL', 'GripR'].map((g) => centre(g).distanceTo(centre('Handwheel'))),
      );
      expect(nearest).toBeLessThan(1e-6);
      arms();
    }
  }
  state.steeringAngleRad = 0;
  state.gear = 2;
  animate(false, state);
  expect(part('HelmetPivot').visible).toBe(true);
  state.simTimeSec += 0.17;
  animate(true, state);
  arms();
  const contact = new Vector3(-0.178 * Math.cos(0.425), 0.178 * Math.sin(0.425), 0);
  part('GripL').localToWorld(contact);
  const knob = new Vector3(-0.352, -0.587, -0.32);
  expect(cabin.worldToLocal(contact).distanceTo(knob)).toBeLessThan(0.01);
  expect(centre('GripR').distanceTo(centre('Handwheel'))).toBeLessThan(1e-6);
  state.simTimeSec = 0;
  animate(true, state);
  expect(centre('GripL').distanceTo(centre('Handwheel'))).toBeLessThan(1e-6);
  animate(false);
  expect(part('Occupant').visible).toBe(false);
  expect(part('Stowed').visible).toBe(true);
});
