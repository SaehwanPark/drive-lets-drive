import { readFileSync } from 'node:fs';
import { type Mesh, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';
import { skycrestDriver } from '../src/renderer/skycrest-driver';
import { SkycrestShift } from '../src/renderer/skycrest-shift';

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

  const state = {
    steeringAngleRad: 0,
    gear: 1,
    simTimeSec: 8,
    speedKmh: 43,
    yawRateRadS: 0.3,
    engineRpm: 5000,
    engineLoad: 0,
    brakingLightsOn: false,
  };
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
  // A pull and a push share one shaft. Through the entry taper and
  // either direction of steering, the supporting hand stays closed.
  const glove = (side: string) => {
    const mesh = part('Surface_Grip' + side + '_Glove_back') as Mesh;
    return mesh.morphTargetInfluences![0]!;
  };
  for (const bend of [0, 0.5, 1]) {
    for (const angle of [0.39, 0.7, 1.09, 1.48, 1.87, 2.26, 2.73, 1.48, 0.7, -0.7]) {
      state.steeringAngleRad = angle / 12.4;
      animate(true, state, bend);
      expect(Math.min(glove('L'), glove('R'))).toBe(0);
      const displacements = ['GripL', 'GripR'].map((g) =>
        centre(g).distanceTo(centre('Handwheel')),
      );
      expect(Math.min(...displacements)).toBeLessThan(1e-6);
      if (bend === 1) {
        expect(Math.max(...displacements)).toBeLessThan(0.002);
        if (angle === 0.7) expect(glove('L')).toBe(1);
        if (angle === 1.48 || angle === -0.7) expect(glove('R')).toBe(1);
      }
      arms();
    }
  }
  const knob = new Vector3(-0.352, -0.587, -0.32);
  function gap() {
    const contact = new Vector3(-0.178 * Math.cos(0.425), 0.178 * Math.sin(0.425), 0);
    part('GripL').localToWorld(contact);
    return cabin.worldToLocal(contact).distanceTo(knob);
  }
  const left = () => part('GripL').position.length();
  function pose(seconds: number, rpm: number, angle: number, gear = state.gear) {
    state.simTimeSec += seconds;
    state.steeringAngleRad = angle / 12.4;
    state.gear = gear;
    state.engineRpm = rpm;
    animate(true, state);
    arms();
    expect(part('GripR').position.length()).toBe(0);
    expect(part('GripR').rotation.z).toBeCloseTo(angle);
    expect(glove('R')).toBe(0);
  }

  // The old gear stays on screen through the approach. Do not close
  // around the knob on an RPM prediction, even immediately before the edge.
  state.engineLoad = 1;
  pose(0.1, 6100, 0.2);
  pose(0.15, 6600, 0.15);
  expect(left()).toBeGreaterThan(0.05);
  pose(0.2, 7250, 0.06);
  expect(left()).toBeGreaterThan(0.25);
  expect(gap()).toBeGreaterThan(0.01);
  expect(glove('L')).toBeGreaterThan(0.5);
  pose(1 / 120, 7282, 0.05, 2);
  expect(gap()).toBeLessThan(0.01);
  expect(glove('L')).toBe(0);
  pose(0.13, 4750, 0.02);
  expect(left()).toBeLessThan(0.25);
  pose(0.12, 4720, 0);
  expect(left()).toBe(0);
  expect(glove('L')).toBe(0);

  // Brake into the bend. The shift and part of the return may happen
  // between draws, while the right hand is still pushing the shaft.
  state.brakingLightsOn = true;
  state.engineLoad = 0;
  pose(0.2, 3800, 0.39);
  pose(0.25, 3500, 0.57);
  expect(left()).toBeGreaterThan(0.15);
  pose(0.2, 3302, 0.73);
  expect(gap()).toBeGreaterThan(0.01);
  expect(glove('L')).toBeGreaterThan(0.5);
  state.gear = 1;
  state.simTimeSec += 1 / 120;
  state.engineRpm = 3297;
  animate.observeShift(state);
  pose(1 / 60, 3590, 0.745);
  expect(gap()).toBeLessThan(0.01);
  expect(glove('L')).toBe(0);
  pose(0.16, 5100, 0.862);
  expect(left()).toBeLessThan(0.1);
  state.steeringAngleRad = 1.12 / 12.4;
  state.simTimeSec += 0.02;
  animate(true, state);
  expect(left()).toBe(0);
  expect(glove('L')).toBe(0);

  // No preparation, no late stroke. Rewind and stow clear the same history.
  state.simTimeSec = 0;
  pose(0, 5000, 0);
  pose(1 / 120, 5000, 0, 2);
  pose(0.17, 3900, 0);
  expect(left()).toBe(0);
  animate(false, state);
  expect(part('HelmetPivot').visible).toBe(true);
  animate(false);
  expect(part('Occupant').visible).toBe(false);
  expect(part('Stowed').visible).toBe(true);
});

it('withdraws an unconfirmed hand without replaying a surprise shift', () => {
  const shift = new SkycrestShift();
  const state = {
    gear: 2,
    speedKmh: 50,
    engineRpm: 3800,
    simTimeSec: 0,
    engineLoad: 0,
    brakingLightsOn: true,
  };
  const read = (dt: number, rpm: number, gear = state.gear) => {
    state.simTimeSec += dt;
    state.engineRpm = rpm;
    state.gear = gear;
    return shift.read(state, 1);
  };
  expect(read(0, 3800)).toBe(0);
  const ready = read(0.25, 3350);
  expect(ready).toBeGreaterThan(0.8);
  expect(ready).toBeLessThan(1);
  expect(read(0, 3350)).toBe(ready);
  state.brakingLightsOn = false;
  const canceled = read(0.04, 3340);
  expect(canceled).toBeLessThan(ready);
  expect(read(0.01, 3299, 1)).toBeLessThan(canceled);
  expect(read(0.17, 5100)).toBe(0);

  // A manual upshift during a downshift cue cannot confirm that cue.
  state.brakingLightsOn = true;
  read(0.1, 3700, 2);
  read(0.25, 3600);
  expect(read(0.24, 3302)).toBeCloseTo(ready);
  expect(read(0.01, 3300, 3)).toBeLessThan(ready);
  expect(read(0.17, 2250)).toBe(0);
});

it('does not start a late reach when a coasting downshift is followed by braking', () => {
  const shift = new SkycrestShift();
  const state = {
    gear: 3,
    speedKmh: 72,
    engineRpm: 3305,
    simTimeSec: 0,
    engineLoad: 0,
    brakingLightsOn: false,
  };
  expect(shift.read(state, 1)).toBe(0);
  // The automatic downshift can happen without a brake cue. The driver
  // first hits the brake while the engine is settling in the new gear.
  state.gear = 2;
  state.engineRpm = 3297;
  state.simTimeSec = 1 / 120;
  expect(shift.read(state, 1)).toBe(0);
  state.brakingLightsOn = true;
  for (let tick = 2; tick <= 27; tick++) {
    state.simTimeSec = tick / 120;
    state.engineRpm = 3860 - 18 * tick;
    expect(shift.read(state, 1)).toBe(0);
  }
  state.brakingLightsOn = false;
  state.simTimeSec = 0.3;
  expect(shift.read(state, 1)).toBe(0);
});
