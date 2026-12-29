import { readFileSync } from 'node:fs';
import { Box3, Line3, Mesh, PerspectiveCamera, Raycaster, Scene, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { it, expect } from 'vitest';
import guide from '../assets/source/cars/one/galgenkopf/contract.json';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { camTeeth, gearCase, RearShift, v6Exhaust } from '../src/audio/motor/spur-drive';
import { galgenkopfDriver } from '../src/renderer/galgenkopf-driver';
import { rearViews } from '../src/renderer/skycrest-mirrors';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('one')!.shell.path));
const model = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes.buffer, '');
const scene = new Scene().add(model.scene);
scene.updateMatrixWorld();
const part = (key: string) => scene.getObjectByName(key)!;
const point = (key: string) => part(key).getWorldPosition(new Vector3());
const wheel = part('Handwheel'),
  cabin = part('Cabin');
const drive = galgenkopfDriver(cabin, wheel);
const rest = {
  yawRateRadS: 0,
  steeringAngleRad: 0,
  brakingLightsOn: false,
  handbrakeActive: false,
  engineLoad: 0,
  engineRpm: 1250,
  gear: 1,
  simTimeSec: 0,
};

it('places the two machines, V6 and large pipe at their own castings in each view', () => {
  expect(part('Coupe').userData.build).toBe('galgenkopf-2024');
  const listener = new EngineAnchors('one');
  for (const [mode, camera] of [
    ['chase', 'Chase'],
    ['hood', 'Hood'],
    ['cockpit', 'Eye'],
  ] as const) {
    const pos = new Vector3(...guide.cameras[camera]);
    expect(point('Camera_' + camera).distanceTo(pos)).toBeLessThan(0.00001);
    for (const angle of [0, 1.04, Math.PI]) {
      listener.locate(mode, 'one', angle);
      const front = point('FrontMotorL').lerp(point('FrontMotorR'), 0.5);
      const mid = point('IgniterL1').lerp(point('IgniterR1'), 0.5);
      for (const [v, x, z] of [
        [front, listener.x, listener.z],
        [mid, listener.bayX, listener.bayZ],
        [point('TipCentre'), listener.endX, listener.endZ],
      ] as const) {
        v.sub(pos).applyAxisAngle(new Vector3(0, 1, 0), -angle);
        expect(v.x).toBeCloseTo(x, 5);
        expect(v.z).toBeCloseTo(z, 5);
      }
    }
  }
});

it('keeps four visible louvres, the recessed lever and the wing on the active pivots', () => {
  for (const side of ['L', 'R']) {
    for (let j = 0; j < 5; j++) {
      const id = side + j;
      const pin = part('Vent' + id),
        vane = part('Vane' + id);
      expect(vane.parent).toBe(pin);
      expect(pin.rotation.x).toBeCloseTo(-0.49, 5);
      const box = new Box3().setFromObject(vane, true);
      if (j === 4) expect(box.max.y + guide.ride).toBeLessThan(0.723);
      else expect(box.max.x - box.min.x).toBeGreaterThan(0.264);
    }
  }
  expect(part('MainPlane').parent).toBe(part('DragPivot'));
  // A shallow ray over the turned front tyre previously reached the wipers.
  const ray = new Raycaster(
    new Vector3(-1, 0.711 - guide.ride, -1.43),
    new Vector3(1, 0.052, 0.585).normalize(),
  );
  expect(ray.intersectObject(part('LouvreReturnFL0'))[0]?.distance).toBeLessThan(0.51);
});

it('takes the monitor view from the tail, leaving the side glass on its own pair of views', () => {
  const panel = part('CameraPanel');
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
      origins.add(Math.sign(lens.position.x));
      expect(panel.visible).toBe(false);
      if (lens.position.x === 0) {
        expect(lens.position.distanceTo(point('TailCamera'))).toBeLessThan(0.00001);
        lens.updateMatrixWorld();
        const direction = new Vector3(0, 0, 0).unproject(lens).sub(lens.position).normalize();
        expect(direction.z).toBeGreaterThan(0.99);
        expect(direction.y).toBeLessThan(0);
      }
    },
  };
  try {
    for (const yaw of [0, 1.08, -1.08]) {
      view.rotation.set(-0.123, yaw, 0, 'YXZ');
      views.render(renderer, scene, view);
    }
    expect(origins).toEqual(new Set([-1, 0, 1]));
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

it('keeps at least one grip on the suede through both half turns and both wrists attached', () => {
  const lines: Line3[] = [];
  for (const s of [-1, 1])
    for (const [path, sign] of [
      ['gripPath', 1],
      ['returnPath', -1],
    ] as const) {
      const samples = wheel.userData[path] as number[];
      let last: Vector3 | undefined;
      for (let i = 0; i < samples.length; i += 4) {
        const v = new Vector3(samples[i]! * s, samples[i + 1]! * sign, samples[i + 2]!);
        if (last) lines.push(new Line3(last, v));
        last = v;
      }
    }
  const target = new Vector3();
  for (let i = -70; i <= 70; i++) {
    const steeringAngleRad = (i * Math.PI) / 360;
    drive(true, { ...rest, steeringAngleRad });
    expect(wheel.rotation.z).toBeCloseTo(steeringAngleRad * 10.8, 6);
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
      if (lines.some((line) => line.closestPointToPoint(g, true, target).distanceTo(g) < 0.00025))
        contact = true;
    }
    expect(contact).toBe(true);
    expect(point('GripL').distanceTo(point('GripR'))).toBeGreaterThan(0.1);
  }
  drive(false);
  expect(part('Pilot').visible).toBe(false);
});

it('pulls the correct paddle at a skipped redline frame, including with the hands reversed', () => {
  const lit = (name: string) =>
    Array.from({ length: 12 }, (_, i) => +part(name + i).visible).reduce((a, b) => a + b, 0);
  drive(false);
  drive.observeShift({ gear: 1, simTimeSec: 8, engineRpm: 10204 });
  drive.observeShift({ gear: 2, simTimeSec: 8.02, engineRpm: 7341 });
  const up = { ...rest, gear: 2, simTimeSec: 8.07, engineRpm: 7511 };
  drive(true, up);
  expect(lit('ShiftPulse')).toBe(12);
  expect(part('PaddleR').rotation.y).toBeCloseTo(-0.156);
  expect(part('FingerR0').position.z).toBeCloseTo(0.0082, 5);
  drive(true, { ...up, steeringAngleRad: Math.PI / 10.8 });
  expect(part('FingerL0').position.z).toBeCloseTo(0.0082, 5);
  expect(part('FingerR0').position.z).toBe(0);
  drive(true, { ...up, simTimeSec: 8.22, engineRpm: 7950 });
  expect(lit('ShiftPulse')).toBe(0);
  expect(lit('ShiftCell')).toBe(6);
  drive.observeShift({ gear: 1, simTimeSec: 8.33, engineRpm: 9483 });
  drive(true, { ...rest, simTimeSec: 8.4, engineRpm: 9125 });
  expect(part('PaddleL').rotation.y).toBeCloseTo(0.156);
  expect(lit('ShiftPulse')).toBe(0);
  drive(false);
  expect(part('PaddleL').rotation.y).toBe(0);
});

it('separates engine, crank and front drive from compressor draw and recovery on the two fixed screens', () => {
  const dial = part('DialMount');
  expect(dial.userData.fixedLCD).toBe(true);
  expect(dial.parent).toBe(cabin);
  const pos = point('DialMount');
  const hybrid = {
    engineKW: 211,
    frontKW: 180,
    crankKW: 30,
    compressorKW: 18,
    generatorKW: 0,
    ventRad: 0,
    outputKW: 421,
    governor: 1,
  };
  const electric = {
    motorRpm: 22000,
    motorKW: 210,
    regenKW: 0,
    serviceN: 0,
    regenN: 0,
    frictionN: 0,
    energyKWh: 6.3,
    capacityKWh: 8.4,
    deliveredKWh: 2.1,
    recoveredKWh: 0,
    lossesKWh: 0,
    opening: 1,
    wingRad: 0.035,
  };
  const track = {
    boost: 0.75,
    cylinders: 6,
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
  drive(true, { ...rest, steeringAngleRad: 0.12, engineRpm: 8800, track });
  expect(point('DialMount').distanceTo(pos)).toBeLessThan(0.00001);
  for (const [name, q] of [
    ['RPMRamp', 0.8],
    ['StateOfCharge', 0.75],
    ['Combustion', 0.5],
    ['AxlePower', 0.75],
    ['CrankDrive', 0.25],
    ['CompressorDraw', 0.2],
    ['FlapTravel', 1],
  ] as const) {
    expect(part(name).scale.x).toBeCloseTo(q, 5);
    expect(part(name).visible).toBe(true);
  }
  expect(part('DRSOn').visible).toBe(true);
  expect(part('ExhaustRecovery').visible).toBe(false);
  drive(true, {
    ...rest,
    track: { ...track, hybrid: { ...hybrid, generatorKW: 45, compressorKW: 0 } },
  });
  expect(part('CompressorDraw').visible).toBe(false);
  expect(part('ExhaustRecovery').scale.x).toBeCloseTo(0.5);
  drive(true, {
    ...rest,
    brakingLightsOn: true,
    track: {
      ...track,
      electric: { ...electric, opening: 0.23, regenKW: 144, motorKW: 0 },
      hybrid: { ...hybrid, compressorKW: 0, crankKW: 0, frontKW: 0, engineKW: 0, outputKW: 0 },
    },
  });
  expect(part('BrakeRecovery').scale.x).toBeCloseTo(0.6);
  expect(part('DRSOff').visible).toBe(true);
  expect(part('FlapTravel').scale.x).toBeCloseTo(0.23);
  for (const name of ['Combustion', 'AxlePower', 'CrankDrive', 'CompressorDraw', 'ExhaustRecovery'])
    expect(part(name).visible).toBe(false);
  drive(false);
  expect(part('BrakeRecovery').visible).toBe(false);
});

it('keeps the six pulses per cycle distinct from the cam mesh and unloads only an actual change', () => {
  const { sine, cosine } = v6Exhaust();
  const power = sine.map((y, i) => Math.hypot(y, cosine[i]!));
  expect(power[0]).toBe(0);
  expect(power.indexOf(Math.max(...power))).toBe(6);
  expect(Math.abs(cosine[9]!)).toBeGreaterThan(0.01);
  const cam = gearCase();
  expect(cam[camTeeth]).toBeGreaterThan(cam[camTeeth - 6]!);
  expect(cam[camTeeth + 6]).toBeGreaterThan(0);
  const change = new RearShift();
  change.update(2, 1);
  expect(change.unload).toBe(0);
  change.update(3, 1.1);
  expect(change.unload).toBe(1);
  change.update(3, 1.22);
  expect(change.unload).toBeCloseTo(0);
  change.update(2, 1.32);
  expect(change.blip).toBe(1);
  change.update(1, 3.3);
  expect(change.blip).toBe(0);
  change.update(2, 1);
  expect(change.unload).toBe(0);
});
