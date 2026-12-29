import { readFileSync } from 'node:fs';
import { Box3, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';
import { mountainPreset } from '../src/shared/mountain-cars';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { lancerDriver } from '../src/renderer/lancer-driver';
import { passengerDoor } from '../src/renderer/passenger-door';

const source = Uint8Array.from(readFileSync('public/av/cars/evo6.glb'));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(source.buffer, '');
const at = (key: string) => scene.getObjectByName(key)!;
const pos = (key: string) => at(key).getWorldPosition(new Vector3());
const driver = lancerDriver(at('Cabin'), at('Handwheel'));
const state = {
  simTimeSec: 0,
  speedKmh: 92,
  gear: 2,
  brakingLightsOn: false,
  engineRpm: 4800,
  engineLoad: 1,
  steeringAngleRad: 0,
  yawRateRadS: 0,
};

it('registers the CP9A cockpit, physical speed stop and exhaust against the driving asset', () => {
  expect(at('Coupe').userData.build).toBe('lancer-1999');
  const spec = mountainPreset('evo6').mountain!;
  const sound = new EngineAnchors(spec);
  const eye = pos('DriverEye');
  expect(eye.x).toBeCloseTo(0.348, 5);
  expect(eye.distanceTo(pos('Camera_Eye'))).toBeLessThan(0.000001);
  expect(pos('Handwheel').sub(eye).z).toBeCloseTo(-0.405, 5);
  expect(at('EngineSpeed').userData.windowX).toBeCloseTo(-69, 4);
  expect(at('RoadSpeed').userData.windowX).toBeCloseTo(68, 4);
  expect(at('RoadSpeed').userData.limitFraction).toBeCloseTo(180 / 320, 5);
  at('Finisher').updateWorldMatrix(true, false);
  const tip = new Box3().setFromObject(at('Finisher'), true);
  expect(tip.getSize(new Vector3()).x).toBeCloseTo(0.091, 4);
  sound.locate('chase', spec, 0);
  expect(tip.max.z - pos('Camera_Chase').z).toBeCloseTo(sound.endZ, 5);
  expect(tip.getCenter(new Vector3()).x).toBeCloseTo(sound.endX, 5);
  const door = passengerDoor(at('Body'))!;
  const closed = door.handle.clone();
  door.swing(0.986);
  expect(door.handle.x - closed.x).toBeGreaterThan(0.68);
  expect(eye.distanceTo(pos('DriverEye'))).toBeLessThan(0.000001);
  door.dispose();
  expect(door.handle.distanceTo(closed)).toBeLessThan(0.00001);
});

function error(key: string) {
  const upper = at('Upper' + key),
    lower = at('Lower' + key);
  return Math.max(
    upper.localToWorld(new Vector3(0, 0, upper.userData.span)).distanceTo(pos('Lower' + key)),
    lower.localToWorld(new Vector3(0, 0, lower.userData.span)).distanceTo(pos('Cuff' + key)),
  );
}

it('keeps the right glove on the rim through a prepared 2–3 and the left on the moving ball', () => {
  driver(false);
  let miss = 0;
  for (let i = 0; i <= 169; i++) {
    const shifted = i >= 108;
    const v = {
      ...state,
      simTimeSec: i / 120,
      engineRpm: shifted ? 5060 : 4800 + 20 * i,
      gear: shifted ? 3 : 2,
    };
    driver.observeShift(v);
    driver(true, v);
    miss = Math.max(miss, error('L'), error('R'));
    expect(pos('GripR').distanceTo(pos('Handwheel'))).toBeCloseTo(0.171, 5);
    if (i < 108) expect(at('Selector').rotation.x).toBeCloseTo(0.17);
    if (i >= 108 && i <= 123) expect(pos('GripL').distanceTo(pos('Knob'))).toBeLessThan(0.00001);
    if (i === 114) expect(Math.abs(at('Selector').rotation.x)).toBeLessThan(0.001);
  }
  expect(at('Selector').rotation.x).toBeCloseTo(-0.17, 5);
  expect(at('Selector').rotation.z).toBeCloseTo(0, 5);
  expect(pos('GripL').distanceTo(pos('Handwheel'))).toBeCloseTo(0.171, 5);
  expect(miss).toBeLessThan(0.00002);
  expect(at('Hip').visible).toBe(false);
});

it('cancels on a restart and alternates grips without stretching either sleeve', () => {
  let miss = 0,
    off = 0;
  for (let i = -70; i <= 70; i++) {
    const steeringAngleRad = i / 114;
    driver(false, { ...state, simTimeSec: 2 + i / 120, steeringAngleRad });
    expect(at('Handwheel').rotation.z).toBeCloseTo(11.4 * steeringAngleRad);
    miss = Math.max(miss, error('L'), error('R'));
    const rim = pos('Handwheel');
    off = Math.max(
      off,
      Math.min(...['L', 'R'].map((key) => Math.abs(pos('Grip' + key).distanceTo(rim) - 0.171))),
    );
  }
  expect(miss).toBeLessThan(0.00002);
  expect(off).toBeLessThan(0.00002);
  expect(at('Hip').visible).toBe(true);
  driver(false, { ...state, gear: 1 });
  expect(at('Selector').rotation.x).toBeCloseTo(-0.17, 5);
  expect(pos('GripL').distanceTo(pos('Knob'))).toBeGreaterThan(0.26);
  driver(false);
  expect(at('Pilot').visible).toBe(false);
});
