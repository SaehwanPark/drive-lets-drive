import { readFileSync } from 'node:fs';
import { Box3, type Mesh, type MeshStandardMaterial, Raycaster, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';
import guide from '../assets/source/cars/gt3/hoheacht/contract.json';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { motorSpec } from '../src/audio/motor/spec';
import { airBrake } from '../src/renderer/air-brake';
import { setPointer } from '../src/renderer/cabin-dials';
import { hoheachtTrim } from '../src/renderer/hoheacht-trim';
import { hoheachtDriver } from '../src/renderer/hoheacht-driver';
import { legendPreset } from '../src/shared/circuit/legends';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('gt3')!.shell.path));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(bytes.buffer, '');
const part = (id: string) => scene.getObjectByName(id)!;
const pos = (id: string) => part(id).getWorldPosition(new Vector3());
const box = (id: string) => new Box3().setFromObject(part(id), true);
const drive = hoheachtDriver(part('Cabin'), part('Handwheel'));
const base = {
  simTimeSec: 0,
  gear: 1,
  engineLoad: 0.85,
  engineRpm: 5100,
  steeringAngleRad: 0,
  brakingLightsOn: false,
  handbrakeActive: false,
  yawRateRadS: 0,
};
const car = legendPreset('gt3');

it('registers the close steel pair and all three views on the 992 shell', () => {
  expect(part('Coupe').userData).toMatchObject({ model: 'gt3', build: 'hoheacht-2026' });
  for (const [key, q] of Object.entries(guide.cameras))
    expect(pos('Camera_' + key).distanceTo(new Vector3(...q))).toBeLessThan(1e-5);
  expect(pos('DriverEye').distanceTo(pos('Camera_Eye'))).toBeLessThan(1e-5);
  const motor = motorSpec('gt3')!;
  const source = new EngineAnchors(motor);
  source.locate('chase', motor, 0);
  for (const [name, x] of [
    ['OutletL', -0.065],
    ['OutletR', 0.065],
  ] as const) {
    const lip = box(name);
    expect(lip.max.z - pos('Camera_Chase').z).toBeCloseTo(source.endZ, 5);
    expect(lip.getCenter(new Vector3()).x).toBeCloseTo(x, 5);
    expect(lip.getSize(new Vector3()).x).toBeCloseTo(0.106, 4);
  }
});

it.each(guide.wheels)(
  'connects the ten ribs, rotor and centre lock on $label',
  ({ label, center, radius, width }) => {
    const spin = part('Spin_' + label);
    const pivot = part('Steer_' + label);
    expect(spin.parent).toBe(pivot);
    expect(pos(spin.name).distanceTo(new Vector3(...center))).toBeLessThan(0.0001);
    expect(spin.children.filter((p) => p.name.startsWith('Rib' + label))).toHaveLength(10);
    expect(part('Calliper' + label).parent).toBe(pivot);
    expect(part('Rotor' + label).parent).toBe(spin);
    const rear = label.startsWith('R');
    expect(box('Rotor' + label).getSize(new Vector3()).y).toBeCloseTo(rear ? 0.39 : 0.41, 3);
    expect(!!part('AeroDisc' + label)).toBe(rear);
    const tyre = box('Tyre_' + label);
    expect(tyre.min.y).toBeCloseTo(-guide.ride, 4);
    expect(tyre.getSize(new Vector3()).x).toBeCloseTo(width, 4);
    expect(tyre.getSize(new Vector3()).z).toBeCloseTo(radius * 2, 4);
  },
);

it('brings both hydraulic rods to the clevis throughout braking and release', () => {
  const move = airBrake(scene, true)!;
  const pivot = part('FlapPivot');
  expect(box('UpperPlane').getSize(new Vector3()).x).toBeCloseTo(1.858, 3);
  for (const [speedKmh, dt, angle] of [
    [55, 0, 0],
    [56, 0.125, -0.26],
    [97, 0.125, -0.52],
    [50, 0.34, 0],
  ] as const) {
    move({ brakingLightsOn: true, speedKmh }, dt);
    expect(pivot.rotation.x).toBeCloseTo(angle, 5);
    for (const side of ['L', 'R']) {
      const rod = part('RamRod' + side);
      const tip = rod.localToWorld(
        new Vector3(0, 0, rod.userData.reach - rod.userData.endClearance),
      );
      expect(tip.distanceTo(pos('PushJoint' + side))).toBeCloseTo(0.0075, 6);
    }
  }
});

it('separates lacquer, fabric and brushed nap and releases the maps', () => {
  const material = (name: string) => (part(name) as Mesh).material as MeshStandardMaterial;
  const carbon = material('SharkFin'),
    cloth = material('InsertL'),
    grip = material('RaceTex0');
  const release = hoheachtTrim(part('Coupe'));
  expect(carbon.roughnessMap).toBe(carbon.map);
  expect(grip.map).toBe(material('Armrest').map);
  expect(new Set([carbon.map, cloth.map, grip.map, null]).size).toBe(4);
  release();
  for (const m of [carbon, cloth, grip]) expect(m.map).toBeNull();
  expect(carbon.roughnessMap).toBeNull();
});

it('tracks the adjacent upshift and shows the same brief signal on a repeated frame', () => {
  drive(false);
  const park = part('Selected').position.z;
  const { upshiftRpm, maxRpm } = car.drivetrain;
  const frame = (t: number, gear: number, rpm: number) => {
    const state = { ...base, simTimeSec: t, gear, engineRpm: rpm };
    drive.observeShift(state);
    drive(true, state);
  };
  frame(0, 3, 5100);
  expect(part('Selected').position.z - park).toBeCloseTo(0.042, 6);
  expect(part('ShiftGoldR').visible).toBe(false);
  frame(0.12, 3, 8010);
  expect(part('ShiftGoldL').scale.y).toBeCloseTo((8010 - 5100) / (upshiftRpm - 5100), 5);
  frame(0.153, 4, upshiftRpm);
  frame(0.2, 4, 6320);
  expect(part('ShiftBlueR').visible).toBe(true);
  expect(part('ShiftGoldL').visible).toBe(false);
  expect(part('PaddleR').rotation.y).toBeLessThan(-0.14);
  expect(part('FingerR0').position.z).toBeGreaterThan(0.007);
  expect(part('PaddleL').rotation.y).toBe(0);
  frame(0.27, 4, 6350);
  expect(part('ShiftBlueL').visible).toBe(false);
  frame(0.41, 3, 7310);
  frame(0.46, 3, 7420);
  expect(part('PaddleL').rotation.y).toBeGreaterThan(0.14);
  expect(part('FingerL0').position.z).toBeGreaterThan(0.007);
  frame(1, 7, maxRpm);
  expect(part('ShiftGoldL').visible || part('ShiftBlueL').visible).toBe(false);
  frame(0, -1, maxRpm);
  expect(part('ShiftGoldR').visible || part('ShiftBlueR').visible).toBe(false);
  expect(part('Selected').position.z - park).toBeCloseTo(0.014, 6);
  expect(Math.abs(part('PaddleL').rotation.y) + Math.abs(part('PaddleR').rotation.y)).toBe(0);
  const needle = part('EngineSpeed');
  setPointer(needle, 5000 / maxRpm);
  expect(needle.rotation.z).toBeCloseTo(Math.PI / 2, 5);
  setPointer(needle, 1);
  expect(needle.rotation.z).toBeCloseTo((-2 * Math.PI) / 180, 5);
  drive(false);
});

it('keeps the central gear and two side displays clear at straight ahead', () => {
  drive(true, base);
  scene.updateMatrixWorld();
  expect(part('Hip').visible).toBe(false);
  const eye = pos('DriverEye');
  const ray = new Raycaster();
  const obstacles = ['Column', 'DialMount', 'InnerTrim', 'GripR', 'GripL', 'LowerR', 'LowerL'].map(
    part,
  );
  for (const [window, x, y, w, h] of [
    ['GearWindow', 0, -1, 14, 23],
    ['DisplayRoadSpeed', -85, 2, 39.6, 16.4],
    ['DisplayEngineSpeed', 85, 2, 43.7, 16],
  ] as const) {
    for (const u of [-0.5, 0, 0.5])
      for (const v of [-0.5, 0, 0.5]) {
        const target = part('DialMount').localToWorld(
          new Vector3((x + u * w) / 1000, (y + v * h) / 1000, 0.000336),
        );
        ray.set(eye, target.clone().sub(eye).normalize());
        ray.far = eye.distanceTo(target) + 0.002;
        const first = ray.intersectObjects(obstacles)[0]!;
        expect(first.object.name).toBe(window);
        expect(first.distance).toBeGreaterThan(eye.distanceTo(target));
      }
  }
  drive(false);
});

it('keeps both sleeves on the cuffs across the full 11.4 steering ratio', () => {
  for (let i = -70; i <= 70; i++) {
    const steeringAngleRad = (i * Math.PI) / 360;
    drive(false, { ...base, steeringAngleRad });
    expect(part('Handwheel').rotation.z).toBeCloseTo(11.4 * steeringAngleRad, 5);
    let closest = Infinity;
    for (const side of ['L', 'R']) {
      for (const [start, end] of [
        ['Upper', 'Lower'],
        ['Lower', 'Cuff'],
      ] as const) {
        const link = part(start + side);
        const tip = link.localToWorld(new Vector3(0, 0, link.userData.span));
        expect(tip.distanceTo(pos(end + side))).toBeLessThan(0.00025);
      }
      closest = Math.min(closest, pos('Grip' + side).distanceTo(pos('Handwheel')));
    }
    expect(closest).toBeLessThan(0.1701);
  }
  drive(false);
});

it('holds the 992 cue when the PDK crossed 8840 between observed frames', () => {
  drive(false);
  const frame = (tick: number, gear: number, engineRpm: number) => {
    const state = { ...base, simTimeSec: tick / 120, gear, engineRpm };
    drive.observeShift(state);
    drive(true, state);
    return part('ShiftBlueR').visible;
  };
  // The third shift on the first drive and the second after dark.
  expect(frame(981, 3, 8831)).toBe(false);
  expect(frame(987, 4, 7974)).toBe(true);
  expect(frame(993, 4, 7357)).toBe(true);
  expect(frame(999, 4, 7164)).toBe(false);
  expect(frame(450, 2, 8798)).toBe(false);
  expect(frame(456, 3, 7982)).toBe(true);
  expect(frame(540, 2, 6342)).toBe(false);
  expect(frame(546, 3, 5660)).toBe(false);
  expect(frame(561, 3, 8837)).toBe(false);
  expect(frame(567, 2, 8713)).toBe(false);
  expect(frame(580, 2, 8830)).toBe(false);
  expect(frame(759, 3, 7011)).toBe(false);
  drive(false);
});
