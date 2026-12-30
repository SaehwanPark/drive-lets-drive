import { readFileSync } from 'node:fs';
import { Box3, Mesh, PerspectiveCamera, Scene, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { it, expect } from 'vitest';
import guide from '../assets/source/cars/evo/schwedenkreuz/contract.json';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { crankEvents, v4Pulse } from '../src/audio/motor/record-run';
import { ExhaustHarvest } from '../src/audio/motor/separate-ers';
import { schwedenkreuzDriver } from '../src/renderer/schwedenkreuz-driver';
import { rearViews } from '../src/renderer/skycrest-mirrors';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('evo')!.shell.path));
const model = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer, '');
const scene = new Scene().add(model.scene);
scene.updateMatrixWorld();
const part = (key: string) => scene.getObjectByName(key)!;
const point = (key: string) => part(key).getWorldPosition(new Vector3());
const wheel = part('Handwheel'),
  cabin = part('Cabin');
const drive = schwedenkreuzDriver(cabin, wheel);
const rest = {
  yawRateRadS: 0,
  steeringAngleRad: 0,
  brakingLightsOn: false,
  handbrakeActive: false,
  engineLoad: 0,
  engineRpm: 1750,
  gear: 1,
  simTimeSec: 0,
};

it('places the front machine, V4 and split exhaust at their own castings in each view', () => {
  expect(part('Coupe').userData.build).toBe('schwedenkreuz-2018');
  const listener = new EngineAnchors('evo');
  for (const [mode, camera] of [
    ['chase', 'Chase'],
    ['hood', 'Hood'],
    ['cockpit', 'Eye'],
  ] as const) {
    const pos = new Vector3(...guide.cameras[camera]);
    expect(point('Camera_' + camera).distanceTo(pos)).toBeLessThan(0.00001);
    for (const angle of [0, 1.04, Math.PI]) {
      listener.locate(mode, 'evo', angle);
      const front = point('FrontMGU');
      const mid = point('Crankcase');
      const centre = (id: string) =>
        new Box3().setFromObject(part(id), true).getCenter(new Vector3());
      for (const [v, x, z] of [
        [front, listener.x, listener.z],
        [mid, listener.bayX, listener.bayZ],
        [centre('OutletL1'), listener.endX - listener.lipX, listener.endZ - listener.lipZ],
        [centre('OutletR1'), listener.endX + listener.lipX, listener.endZ + listener.lipZ],
      ] as const) {
        v.sub(pos).applyAxisAngle(new Vector3(0, 1, 0), -angle);
        expect(v.x).toBeCloseTo(x, 5);
        expect(v.z).toBeCloseTo(z, 5);
      }
    }
  }
});

it('opens the leading diffuser and the upper rear plane on independent pins', () => {
  for (const [id, piece, angle, travel] of [
    ['DiffuserPivot', 'DiffuserEdge', -0.105, 0.105],
    ['DragPivot', 'MainPlane', -0.37, 0.335],
  ] as const) {
    const o = part(id);
    expect(part(piece).parent).toBe(o);
    expect(o.rotation.x).toBeCloseTo(angle, 5);
    expect(o.userData.openRadians).toBeCloseTo(travel, 5);
  }
});

it('takes the monitor view from the tail, using a single feed under the wing', () => {
  const panel = part('ReturnImage');
  if (!(panel instanceof Mesh)) throw Error('Missing monitor');
  const material = panel.material,
    uv = panel.geometry.getAttribute('uv');
  const views = rearViews(cabin);
  const view = new PerspectiveCamera(64, 1.6, 0.075, 1400);
  view.position.copy(point('Cabin'));
  const origins = new Set<number>();
  const renderer = {
    backendName: 'WebGPU',
    renderTo(_: Scene, lens: PerspectiveCamera) {
      origins.add(Math.round(lens.position.x));
      expect(panel.visible).toBe(false);
      lens.updateMatrixWorld();
      expect(lens.position.distanceTo(point('TailCamera'))).toBeLessThan(0.00001);
      const direction = new Vector3(0, 0, 0).unproject(lens).sub(lens.position).normalize();
      expect(direction.z).toBeGreaterThan(0.99);
      expect(direction.y).toBeLessThan(0);
    },
  };
  try {
    for (const yaw of [0, 0.11]) {
      view.rotation.set(-0.123, yaw, 0, 'YXZ');
      views.render(renderer, scene, view);
    }
    expect(origins).toEqual(new Set([0]));
    expect(panel.material).not.toBe(material);
    const u = panel.geometry.getAttribute('uv'),
      p = panel.geometry.getAttribute('position');
    expect((p.getX(1) - p.getX(0)) * (u.getX(1) - u.getX(0))).toBeLessThan(0);
  } finally {
    views.dispose();
  }
  expect(panel.material).toBe(material);
  expect(panel.geometry.getAttribute('uv')).toBe(uv);
});

it('keeps a hand on the rubber or the edge of the box through each change of grip', () => {
  const seats = [
    new Vector3(0.136, 0, 0),
    new Vector3(-0.136, 0, 0),
    new Vector3(0, 0.082, 0.006),
    new Vector3(0, -0.086, 0.006),
  ];
  for (let i = -70; i <= 70; i++) {
    const steeringAngleRad = (i * Math.PI) / 360;
    drive(true, { ...rest, steeringAngleRad });
    expect(wheel.rotation.z).toBeCloseTo(steeringAngleRad * 9.8, 6);
    let contact = false;
    for (const side of ['L', 'R']) {
      for (const [name, next] of [
        ['Upper', 'Lower'],
        ['Lower', 'Cuff'],
      ]) {
        const limb = part(name + side);
        const tip = limb.localToWorld(new Vector3(0, 0, limb.userData.span));
        expect(tip.distanceTo(point(next + side))).toBeLessThan(0.00025);
      }
      const g = wheel.worldToLocal(point('Grip' + side));
      if (seats.some((pt) => pt.distanceTo(g) < 0.00025)) contact = true;
    }
    expect(contact).toBe(true);
    expect(point('GripL').distanceTo(point('GripR'))).toBeGreaterThan(0.15);
  }
  drive(false);
  expect(part('Pilot').visible).toBe(false);
});

it('pulls the correct paddle at a skipped redline frame, including with the hands reversed', () => {
  const lit = (name: string) =>
    Array.from({ length: 10 }, (_, i) => +part(name + i).visible).reduce((a, b) => a + b, 0);
  drive(false);
  drive.observeShift({ gear: 1, simTimeSec: 8, engineRpm: 8379 });
  drive.observeShift({ gear: 2, simTimeSec: 8.02, engineRpm: 7341 });
  const up = { ...rest, gear: 2, simTimeSec: 8.07, engineRpm: 7511 };
  drive(true, up);
  expect(lit('ShiftPulse')).toBe(10);
  expect(part('PaddleR').rotation.y).toBeCloseTo(-0.131);
  expect(part('FingerR0').position.z).toBeCloseTo(0.0071, 5);
  drive(true, { ...up, steeringAngleRad: Math.PI / 9.8 });
  expect(part('FingerL0').position.z).toBeCloseTo(0.0071, 5);
  expect(part('FingerR0').position.z).toBe(0);
  drive(true, { ...up, simTimeSec: 8.22, engineRpm: 7180 });
  expect(lit('ShiftPulse')).toBe(0);
  expect(lit('ShiftCell')).toBe(6);
  drive.observeShift({ gear: 1, simTimeSec: 8.33, engineRpm: 8154 });
  drive(true, { ...rest, simTimeSec: 8.4, engineRpm: 8304 });
  expect(part('PaddleL').rotation.y).toBeCloseTo(0.131);
  expect(lit('ShiftPulse')).toBe(0);
  drive(false);
  expect(part('PaddleL').rotation.y).toBe(0);
});

const hybrid = {
  engineKW: 411,
  frontKW: 161.809725,
  crankKW: 0,
  compressorKW: 0,
  generatorKW: 20,
  ventRad: 0,
  outputKW: 572.809725,
  governor: 1,
};
const electric = {
  motorRpm: 18000,
  motorKW: 161.809725,
  regenKW: 0,
  serviceN: 0,
  regenN: 0,
  frictionN: 0,
  energyKWh: 4.5,
  capacityKWh: 6,
  deliveredKWh: 1.5,
  recoveredKWh: 0,
  lossesKWh: 0,
  opening: 1,
  wingRad: 0.035,
};
const track = {
  boost: 0.81,
  cylinders: 4,
  frontDownN: 0,
  rearDownN: 0,
  dragN: 0,
  axleFrontNm: 0,
  axleRearNm: 0,
  absMask: 0,
  angularLimits: 0,
  hybrid,
  electric,
};
it('isolates the turbine from axle recovery and carries all three lanes around with the LCD', () => {
  const mount = part('DialMount');
  expect(mount.parent).toBe(wheel);
  expect(mount.userData.movingLCD).toBe(true);
  const pos = point('DialMount');
  drive(true, { ...rest, steeringAngleRad: 0.145, track });
  expect(pos.distanceTo(point('DialMount'))).toBeGreaterThan(0.02);
  for (const [key, n] of [
    ['Reserve', 0.75],
    ['Traction', 0.5],
    ['Turbine', 0.4],
  ] as const) {
    expect(part('Level' + key).visible).toBe(true);
    expect(part('Level' + key).scale.y).toBeCloseTo(n, 5);
  }
  expect(part('LevelHarvest').visible).toBe(false);
  expect(part('DRSOn').visible).toBe(true);
  expect(part('RequestR').rotation.y).toBeLessThan(0);
  expect(part('SideLEDR1').visible).toBe(true);
  expect(part('SideLEDR2').visible).toBe(false);
  drive(true, {
    ...rest,
    brakingLightsOn: true,
    track: {
      ...track,
      electric: { ...electric, motorKW: 0, regenKW: 288, opening: 0.67 },
      hybrid: { ...hybrid, frontKW: 0, generatorKW: 0 },
    },
  });
  expect(part('LevelHarvest').scale.y).toBeCloseTo(0.8, 5);
  expect(part('SideLEDL2').visible).toBe(true);
  expect(part('ShoeL').rotation.x).toBe(part('ServicePedal').rotation.x);
  expect(part('ShoeL').rotation.x).toBeLessThan(0);
  for (const id of ['DRSOn', 'LevelTraction', 'LevelTurbine', 'Hip'])
    expect(part(id).visible).toBe(false);
  drive(false);
  expect(part('LevelHarvest').visible).toBe(false);
});
it('retains off-order V4 pressure and releases gas independently of electrical speed', () => {
  const { sine, cosine } = v4Pulse();
  expect(crankEvents).toHaveLength(4);
  expect(sine[0]).toBe(0);
  const power = (n: number) => Math.hypot(sine[n]!, cosine[n]!);
  expect(power(3)).toBeGreaterThan(0.1);
  expect(power(8)).toBeGreaterThan(power(4));
  const p = new ExhaustHarvest();
  p.read(hybrid, electric, 1, 15);
  expect(p.spindle).toBe(300);
  const pitch = p.turbine;
  p.read({ ...hybrid, generatorKW: 50, frontKW: 0 }, { ...electric, regenKW: 90 }, 0.45, 15.02);
  expect(p.spindle).toBe(300);
  expect(p.brake).toBe(0.5);
  expect(p.assist).toBe(0);
  expect(p.turbine).toBeGreaterThan(pitch);
  expect(p.turbine).toBeGreaterThan(120000 / 60);
  expect(p.release).toBeCloseTo(0.55, 5);
  p.read(hybrid, electric, 0, 0);
  expect(p.release).toBe(0);
});
