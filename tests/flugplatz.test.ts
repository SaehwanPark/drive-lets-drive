import { readFileSync } from 'node:fs';
import { Box3, FrontSide, Mesh, Raycaster, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { it, expect } from 'vitest';
import guide from '../assets/source/cars/idr/flugplatz/contract.json';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { meshOrder, MotorLoad } from '../src/audio/motor/twin-motor';
import { flugplatzDriver, powerRow } from '../src/renderer/flugplatz-driver';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('idr')!.shell.path));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(bytes.buffer, '');
scene.updateMatrixWorld();
const part = (key: string) => scene.getObjectByName(key)!;
const point = (key: string) => part(key).getWorldPosition(new Vector3());
const wheel = part('Handwheel');
const drive = flugplatzDriver(part('Cabin'), wheel);
const rest = {
  yawRateRadS: 0,
  steeringAngleRad: 0,
  brakingLightsOn: false,
  handbrakeActive: false,
  engineLoad: 0,
};

it('places both sound sources at the ID-X motor castings for all three views', () => {
  expect(part('Coupe').userData.build).toBe('flugplatz-2019');
  const listener = new EngineAnchors('idr');
  for (const [mode, camera] of [
    ['chase', 'Chase'],
    ['hood', 'Hood'],
    ['cockpit', 'Eye'],
  ] as const) {
    const pos = new Vector3(...guide.cameras[camera]);
    expect(point('Camera_' + camera).distanceTo(pos)).toBeLessThan(0.00001);
    listener.locate(mode, 'idr', 0);
    const f = point('MotorF').sub(pos),
      r = point('MotorR').sub(pos);
    expect(listener.x).toBeCloseTo(f.x, 5);
    expect(listener.z).toBeCloseTo(f.z, 5);
    expect(listener.endX).toBeCloseTo(r.x, 5);
    expect(listener.endZ).toBeCloseTo(r.z, 5);
  }
});

it('presents the nose and both corners to the single-sided showroom shader', () => {
  for (const s of [-1, 1]) {
    const k = s > 0 ? 'R' : 'L';
    const probe = (id: string, origin: Vector3, direction: Vector3) => {
      const mesh = part(id);
      if (!(mesh instanceof Mesh)) throw Error(id);
      expect(mesh.material.side).toBe(FrontSide);
      expect(new Raycaster(origin, direction).intersectObject(mesh).length).toBeGreaterThan(0);
    };
    probe('BridgeSkin' + k, new Vector3(s * 0.34, 0.306 - guide.ride, -3), new Vector3(0, 0, 1));
    probe('Skirt' + k, new Vector3(s * 1.45, 0.231 - guide.ride, -2.004), new Vector3(-s, 0, 0));
  }
});

it('moves the upper plane on the game pivot and keeps the outer tyre covers on their hubs', () => {
  const pivot = part('DragPivot'),
    foil = part('MainPlane');
  expect(foil.parent).toBe(pivot);
  expect(pivot.rotation.x).toBeCloseTo(-0.37, 5);
  const top = () => new Box3().setFromObject(foil, true).max.y;
  const y = top();
  pivot.rotation.x = -0.035;
  pivot.updateWorldMatrix(true, true);
  expect(y - top()).toBeGreaterThan(0.06);
  pivot.rotation.x = -0.37;
  pivot.updateWorldMatrix(true, true);
  for (const { label, center } of guide.wheels) {
    const hub = part('Spin_' + label);
    expect(hub.getObjectByName('Seal_' + label)).toBeDefined();
    expect(hub.getWorldPosition(new Vector3()).distanceTo(new Vector3(...center))).toBeLessThan(
      0.00001,
    );
  }
});

it('follows either upright without releasing both hands as the yoke crosses half turns', () => {
  for (let i = -70; i <= 70; i++) {
    const steeringAngleRad = (i * Math.PI) / 360;
    drive(true, { ...rest, steeringAngleRad });
    expect(wheel.rotation.z).toBeCloseTo(steeringAngleRad * 9.2, 6);
    expect(part('Hip').visible).toBe(false);
    let seated = 0;
    for (const side of ['L', 'R']) {
      for (const [name, next] of [
        ['Upper', 'Lower'],
        ['Lower', 'Cuff'],
      ] as const) {
        const link = part(name + side);
        const tip = link.localToWorld(new Vector3(0, 0, link.userData.span));
        expect(tip.distanceTo(point(next + side))).toBeLessThan(0.00025);
      }
      const grip = wheel.worldToLocal(point('Grip' + side));
      if (Math.hypot(Math.abs(grip.x) - 0.139, grip.y, grip.z) < 0.00025) seated++;
    }
    expect(seated).toBeGreaterThan(0);
  }
  drive(false, rest);
  expect(part('Helmet').parent?.visible).toBe(true);
  drive(false);
  expect(part('Pilot').visible).toBe(false);
});

it('keeps the three moving LCD windows clear of controls, hands and cuffs', () => {
  const eye = point('Camera_Eye');
  const obstacles = ['Column', 'InnerTrim', 'GripL', 'GripR', 'LowerL', 'LowerR'].map(part);
  const ray = new Raycaster();
  for (const t of [0, -0.31, 0.31]) {
    drive(true, { ...rest, steeringAngleRad: t / 9.2 });
    scene.updateMatrixWorld();
    for (const [x, y, w, h] of [
      [-7, 14, 53, 29],
      [43, 14, 21, 29],
      [-5, -19, 58.5, 20],
    ] as const)
      for (const a of [-0.5, 0, 0.5])
        for (const b of [-0.5, 0.5]) {
          const p = part('DialMount').localToWorld(
            new Vector3((x + w * a) / 1000, (y + h * b) / 1000, 0.000336),
          );
          ray.set(eye, p.clone().sub(eye).normalize());
          ray.far = eye.distanceTo(p) + 0.006;
          const hit = ray.intersectObjects(obstacles)[0];
          expect(hit?.object.name).toBe('PanelLCD');
          expect(hit!.distance).toBeGreaterThan(eye.distanceTo(p));
        }
  }
  drive(false);
});

it('gives one row to net output or recovery and resets both meters when parked', () => {
  const set = powerRow(wheel);
  const state = { motorKW: 380, regenKW: 0, energyKWh: 132, capacityKWh: 165, opening: 1 };
  const mask = (name: string) =>
    Array.from({ length: 10 }, (_, j) => +part(name + j).visible).join('');
  set(state);
  expect(mask('Draw')).toBe('1111111100');
  expect(mask('Harvest')).toBe('0000000000');
  expect(part('DRSOn').visible).toBe(true);
  expect(part('StateOfCharge').scale.x).toBeCloseTo(0.8);
  set({ ...state, opening: 0.3, motorKW: 0, regenKW: 148 });
  expect(mask('Draw')).toBe('0000000000');
  expect(mask('Harvest')).toBe('0000011111');
  expect(part('DRSOn').visible).toBe(false);
  expect(part('FlapTravel').scale.x).toBeCloseTo(0.3);
  set();
  expect(mask('Harvest')).toBe('0000000000');
  expect(part('FlapTravel').visible || part('StateOfCharge').visible).toBe(false);
});

it('separates recovery and free rolling without changing shaft pitch on DRS', () => {
  const drive = new MotorLoad();
  const state = { motorRpm: 6000, motorKW: 280, regenKW: 0, opening: 0 };
  drive.update(state, 25);
  expect(drive.spin * meshOrder[0]).toBeCloseTo(2000);
  expect(drive.spin * meshOrder[1]).toBeCloseTo(642.857, 3);
  expect(drive.load).toBeGreaterThan(0.8);
  const closed = drive.wake;
  drive.update({ ...state, opening: 1, motorKW: 0 }, 25);
  expect(drive.spin).toBe(100);
  expect(drive.wake).toBeCloseTo(0.8 * closed);
  expect(drive.coast).toBe(1);
  drive.update({ ...state, motorKW: 0, regenKW: 80 }, 25);
  expect(drive.harvesting).toBeCloseTo(0.5);
  expect(drive.load).toBe(0);
  drive.update({ ...state, motorKW: 0, motorRpm: 0 }, 0);
  expect(drive.roll).toBe(0);
  expect(drive.spin).toBe(0);
});
