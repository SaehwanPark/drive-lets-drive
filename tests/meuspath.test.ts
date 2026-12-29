import { readFileSync } from 'node:fs';
import { Box3, type Mesh, type MeshStandardMaterial, Raycaster, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';
import guide from '../assets/source/cars/gt2/meuspath/contract.json';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { motorSpec } from '../src/audio/motor/spec';
import { VariableTurbines } from '../src/audio/motor/vtg';
import { setPointer } from '../src/renderer/cabin-dials';
import { finishGt2Carbon } from '../src/renderer/gt2-carbon';
import { meuspathDriver } from '../src/renderer/meuspath-driver';
import { legendPreset } from '../src/shared/circuit/legends';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('gt2')!.shell.path));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(bytes.buffer, '');
const p = (key: string) => scene.getObjectByName(key)!;
const pos = (key: string) => p(key).getWorldPosition(new Vector3());
const box = (key: string) => new Box3().setFromObject(p(key), true);
const fit = meuspathDriver(p('Cabin'), p('Handwheel'));
const base = {
  simTimeSec: 0,
  gear: 1,
  engineLoad: 0.54,
  steeringAngleRad: 0,
  brakingLightsOn: false,
  handbrakeActive: false,
  yawRateRadS: 0,
};
const car = legendPreset('gt2');
it('keeps the driving eye, axles and mirrored tips in the existing guide', () => {
  expect(p('Coupe').userData).toMatchObject({ model: 'gt2', build: 'meuspath-2021' });
  for (const [view, q] of Object.entries(guide.cameras)) {
    expect(pos('Camera_' + view).distanceTo(new Vector3(...q))).toBeLessThan(1e-5);
  }
  expect(pos('DriverEye').distanceTo(pos('Camera_Eye'))).toBeLessThan(1e-5);
  expect(p('FixedWing').parent).toBe(p('Coach'));
  expect(box('WingShell').getSize(new Vector3()).x).toBeGreaterThan(1.63);
  expect(p('DragPivot')).toBeUndefined();
  const motor = motorSpec('gt2')!;
  const source = new EngineAnchors(motor);
  source.locate('chase', motor, 0);
  expect(source.endZ + pos('Camera_Chase').z).toBeCloseTo(2.176, 5);
  for (const [i, k] of ['L', 'R'].entries()) {
    const lip = box('Tip' + k);
    expect(lip.max.z).toBeCloseTo(source.outlet, 4);
    const axis = pos('Tip' + k);
    expect(axis.x).toBeCloseTo((2 * i - 1) * 0.582, 5);
    expect(lip.getCenter(new Vector3()).x).toBeCloseTo(axis.x, 4);
    for (const name of ['Signal_F', 'Signal_R', 'Brake_', 'Head_'])
      expect((2 * i - 1) * pos(name + k).x).toBeGreaterThan(0.4);
  }
});
it.each(guide.wheels)(
  'keeps the $label ceramic disc on the spinner and its brake casting on the carrier',
  ({ label, center, radius, width }) => {
    const pivot = p('Steer_' + label),
      spinner = p('Spin_' + label);
    expect(pos(spinner.name).distanceTo(new Vector3(...center))).toBeLessThan(0.0001);
    expect(spinner.parent).toBe(pivot);
    expect(p('Monobloc' + label).parent).toBe(pivot);
    expect(p('Rotor' + label).parent).toBe(spinner);
    const rear = label[0] === 'R';
    expect(box('Rotor' + label).getSize(new Vector3()).y).toBeCloseTo(rear ? 0.39 : 0.41, 3);
    expect(!!p('AeroDisc' + label)).toBe(rear);
    expect(spinner.children.filter((c) => c.name.startsWith('Yoke' + label))).toHaveLength(7);
    const tire = box('Tyre_' + label).getSize(new Vector3());
    expect(tire.x).toBeCloseTo(width, 4);
    expect(tire.y * 0.5).toBeCloseTo(radius, 4);
  },
);
it('keeps resin maps local and releases both samplers together', () => {
  const wing = p('WingShell') as Mesh;
  const coat = wing.material as MeshStandardMaterial;
  const dispose = finishGt2Carbon(p('Coupe'))!;
  expect(coat.map?.image).toMatchObject({ width: 128, height: 128 });
  expect(coat.roughnessMap).toBe(coat.map);
  dispose();
  expect(coat.map).toBeNull();
  expect(coat.roughnessMap).toBeNull();
});
it('aligns the metric card and the titanium dial with the in-game limits', () => {
  const rpm = p('EngineSpeed'),
    speed = p('RoadSpeed');
  expect(car.drivetrain.maxRpm).toBe(7400);
  setPointer(rpm, 4000 / car.drivetrain.maxRpm);
  setPointer(speed, 0.5);
  expect(rpm.rotation.z).toBeCloseTo(Math.PI / 2, 5);
  expect(speed.rotation.z).toBeCloseTo((142 * Math.PI) / 180, 5);
  setPointer(rpm, 1);
  expect(rpm.rotation.z).toBeCloseTo((-24.75 * Math.PI) / 180, 5);
});
it('leaves the speed, PDK and rpm windows clear of the seated driver and wheel', () => {
  fit(true, base);
  scene.updateMatrixWorld();
  const eye = pos('DriverEye'),
    mount = p('DialMount'),
    ray = new Raycaster();
  expect(mount.rotation.x).toBeCloseTo(-0.19, 5);
  expect(p('Pilot').visible).toBe(true);
  expect(p('Hip').visible).toBe(false);
  for (const [key, x, y, w, h] of [
    ['GearWindow', 0, -1, 14, 23],
    ['DisplayRoadSpeed', 0, -23, 39.6, 16.4],
    ['DisplayEngineSpeed', 101, 6, 43.7, 16],
  ] as const) {
    for (const a of [-0.5, 0, 0.5])
      for (const b of [-0.5, 0, 0.5]) {
        const q = mount.localToWorld(new Vector3((x + w * a) / 1000, (y + h * b) / 1000, 0.000336));
        ray.set(eye, q.clone().sub(eye).normalize());
        ray.far = eye.distanceTo(q) + 0.002;
        const first = ray.intersectObjects(
          ['Column', 'DialMount', 'InnerTrim', 'GripR', 'GripL', 'LowerR', 'LowerL'].map(p),
        )[0]!;
        expect(first.object.name).toBe(key);
        expect(first.distance).toBeGreaterThan(q.distanceTo(eye));
      }
  }
  fit(false);
});
it('pulls only the proper paddle and keeps the selector in D across forward shifts', () => {
  fit(false);
  const parked = p('Selected').position.z;
  fit(false, base);
  const initial = pos('Knob');
  expect(p('Selected').position.z - parked).toBeCloseTo(0.084, 6);
  const next = (gear: number, simTimeSec: number) => {
    const frame = { ...base, gear, simTimeSec };
    fit.observeShift(frame);
    fit(true, frame);
  };
  next(2, 0.085);
  next(2, 0.132);
  expect(p('PaddleR').rotation.y).toBeLessThan(-0.14);
  expect(p('PaddleL').rotation.y).toBe(0);
  expect(p('FingerR0').position.z).toBeGreaterThan(0.007);
  expect(pos('Knob').distanceTo(initial)).toBeLessThan(1e-6);
  next(1, 0.29);
  next(1, 0.347);
  expect(p('PaddleL').rotation.y).toBeGreaterThan(0.14);
  expect(p('FingerL0').position.z).toBeGreaterThan(0.007);
  next(-1, 0);
  expect(p('Selected').position.z - parked).toBeCloseTo(0.028, 6);
  expect(Math.abs(p('PaddleL').rotation.y) + Math.abs(p('PaddleR').rotation.y)).toBe(0);
  fit(false);
  expect(p('Pilot').visible).toBe(false);
});
it('keeps sleeves attached to both wrists and at least one hand on the rim up to full lock', () => {
  let worst = 0,
    raised = 0;
  for (let i = -70; i <= 70; i++) {
    const steeringAngleRad = (i * Math.PI) / 360;
    fit(false, { ...base, steeringAngleRad });
    expect(p('Handwheel').rotation.z).toBeCloseTo(11.7 * steeringAngleRad, 5);
    let near = Infinity;
    for (const k of ['L', 'R']) {
      for (const [start, end] of [
        ['Upper', 'Lower'],
        ['Lower', 'Cuff'],
      ] as const) {
        const link = p(start + k);
        const to = link.localToWorld(new Vector3(0, 0, link.userData.span));
        worst = Math.max(worst, to.distanceTo(pos(end + k)));
      }
      near = Math.min(near, pos('Grip' + k).distanceTo(pos('Handwheel')));
    }
    raised = Math.max(raised, near);
  }
  expect(worst).toBeLessThan(0.00025);
  expect(raised).toBeLessThan(0.1701);
  fit(false);
});
it('keeps three firing events per turn and continuous pressure through a short PDK cut', () => {
  const sample = new VariableTurbines(48000);
  let x = 0,
    y = 0,
    power = 0,
    returnEnergy = 0,
    peak = 0;
  for (let i = 0; i < 38400; i++) {
    const cut = i >= 28800 && i < 31104;
    sample.sample(4000, cut ? 0 : 1, cut ? 0.13 : 1, cut ? 1 : 0);
    const angle = (2 * Math.PI * 200 * i) / 48000;
    const sum = sample.engine + sample.exhaust;
    if (i >= 4800 && i < 28800) {
      x += sum * Math.cos(angle);
      y += sum * Math.sin(angle);
      power += sum * sum;
    }
    if (cut) returnEnergy += sample.engine ** 2;
    peak = Math.max(peak, Math.abs(sum));
  }
  expect(peak).toBeLessThan(0.96);
  expect(Math.hypot(x, y) / 12000).toBeGreaterThan(0.17);
  expect(power / 24000).toBeGreaterThan(0.018);
  expect(returnEnergy / 2304).toBeGreaterThan(0.0008);
});
