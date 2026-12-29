import { readFileSync } from 'node:fs';
import { Box3, Vector3, Raycaster, type Mesh } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { it, expect } from 'vitest';
import { saitamaDriver } from '../src/renderer/saitama-driver';
import { passengerDoor } from '../src/renderer/passenger-door';
import { streetEngines } from '../src/shared/street-engines';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { Collector } from '../src/audio/motor/collector';

const binary = Uint8Array.from(readFileSync('public/av/cars/ff_exec.glb'));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(binary.buffer, '');
const part = (s: string) => scene.getObjectByName(s)!;
const at = (s: string) => part(s).getWorldPosition(new Vector3());
const bounds = (s: string) => new Box3().setFromObject(part(s), true);
const centre = (s: string) => bounds(s).getCenter(new Vector3());
const pose = saitamaDriver(part('Cabin'), part('Handwheel'));
const state = {
  simTimeSec: 0,
  engineRpm: 4450,
  gear: 2,
  speedKmh: 77,
  engineLoad: 1,
  steeringAngleRad: 0,
  brakingLightsOn: false,
  yawRateRadS: 0,
};

it('places the frontal listener behind the CL9 four and both tips at the same depth', () => {
  expect(part('Coupe').userData.build).toBe('saitama-2003');
  expect(at('DriverEye').distanceTo(at('Camera_Eye'))).toBeLessThan(1e-6);
  const spec = streetEngines.ff_exec;
  const speaker = new EngineAnchors(spec);
  speaker.locate('chase', spec, 0);
  const lens = at('Camera_Chase');
  expect(speaker.z).toBeCloseTo(-1.27 - lens.z, 5);
  expect(speaker.endX).toBe(0);
  for (const k of ['L', 'R']) {
    expect(bounds('TipRoll' + k).max.z - lens.z).toBeCloseTo(speaker.endZ, 5);
    expect(centre('TipRoll' + k).x).toBeCloseTo(k === 'L' ? -0.59 : 0.59, 5);
  }
  speaker.locate('cockpit', spec, 0);
  expect(speaker.x).toBeCloseTo(-at('DriverEye').x, 5);
  expect(speaker.z).toBeLessThan(0);
  expect(speaker.endZ).toBeGreaterThan(0);
});

it('swings the passenger pull, front door and repeater housing clear of the fixed rear door', () => {
  const door = passengerDoor(part('Body'))!;
  const start = door.handle.clone();
  const front = centre('FrontDoorR'),
    rear = centre('RearDoorR'),
    glass = centre('MirrorR');
  expect(start.x).toBeGreaterThan(0.855);
  try {
    door.swing(0.81);
    expect(door.handle.x - start.x).toBeGreaterThan(0.51);
    expect(centre('FrontDoorR').x - front.x).toBeGreaterThan(0.31);
    expect(centre('MirrorR').distanceTo(glass)).toBeGreaterThan(0.149);
    expect(centre('RearDoorR').distanceTo(rear)).toBeLessThan(0.00001);
  } finally {
    door.dispose();
  }
  expect(door.handle.distanceTo(start)).toBeLessThan(0.00001);
});

it('keeps the gear window, both numerical strips and three mirrors in sight', () => {
  pose(true, state);
  scene.updateMatrixWorld(true);
  const eye = at('DriverEye');
  for (const key of ['MirrorL', 'MirrorR', 'MirrorCentre']) {
    const pane = part(key) as Mesh;
    const normal = new Vector3()
      .fromBufferAttribute(pane.geometry.getAttribute('normal'), 0)
      .transformDirection(pane.matrixWorld);
    expect(normal.dot(eye.clone().sub(centre(key)).normalize()), key).toBeGreaterThan(0.76);
  }
  expect(part('RoadSpeed').userData.limitFraction).toBeCloseTo(260 / 280);
  expect(at('EngineSpeed').x).toBeLessThan(at('RoadSpeed').x);
  const ray = new Raycaster();
  for (const name of ['GearWindow', 'DisplayEngineSpeed', 'DisplayRoadSpeed']) {
    const box = bounds(name),
      mid = box.getCenter(new Vector3());
    for (const x of [box.min.x, mid.x, box.max.x]) {
      const p = new Vector3(x, box.min.y, box.max.z);
      ray.set(eye, p.clone().sub(eye).normalize());
      ray.far = eye.distanceTo(p);
      expect(ray.intersectObject(part('Column')).map((i) => i.object.name)).toEqual([]);
    }
  }
});

function connected() {
  for (const side of ['L', 'R']) {
    for (const [base, tip] of [
      ['Upper', 'Lower'],
      ['Lower', 'Cuff'],
    ] as const) {
      const link = part(base + side);
      const end = link.localToWorld(new Vector3(0, 0, link.userData.span));
      expect(end.distanceTo(at(tip + side))).toBeLessThan(0.00002);
    }
  }
}

it('tracks all six slots and reverse, and carries the ball in the right glove on the 2–3', () => {
  for (let g = -1; g <= 6; g++) {
    pose(false);
    pose(false, { ...state, gear: g });
    const stick = part('Selector');
    expect(Math.sign(stick.rotation.x)).toBe(g === 0 ? 0 : g < 0 || g % 2 ? -1 : 1);
    expect(stick.rotation.z).toBeCloseTo(
      [-0.411, 0, 0.216, 0.216, 0, 0, -0.216, -0.216][g + 1]!,
      5,
    );
  }
  pose(false);
  for (let i = 0; i <= 122; i++) {
    const change = i >= 63;
    const sample = {
      ...state,
      simTimeSec: i / 120,
      engineRpm: change ? 3980 : 4540 + 20 * i,
      gear: change ? 3 : 2,
    };
    pose.observeShift(sample);
    pose(true, sample);
    connected();
    if (i >= 63 && i <= 81) expect(at('GripR').distanceTo(at('Knob'))).toBeLessThan(1e-5);
    expect(at('GripL').distanceTo(at('Handwheel'))).toBeCloseTo(0.169, 5);
    if (i < 63) expect(part('Selector').rotation.z).toBeCloseTo(0.216, 5);
  }
  expect(at('GripR').distanceTo(at('Handwheel'))).toBeCloseTo(0.169, 5);
});

it('keeps one glove on the leather at either lock and hides the driver at rest', () => {
  pose(false);
  for (let i = 0; i <= 108; i++) {
    const steer = ((i / 54 - 1) * 35 * Math.PI) / 180;
    pose(false, { ...state, simTimeSec: i / 120, steeringAngleRad: steer });
    connected();
    expect(part('Handwheel').rotation.z).toBeCloseTo(14.4 * steer, 5);
    const gap = ['L', 'R'].map((k) => Math.abs(at('Handwheel').distanceTo(at('Grip' + k)) - 0.169));
    expect(Math.min(...gap)).toBeLessThan(0.00001);
    expect(part('Hip').visible).toBe(true);
  }
  pose(false);
  expect(part('Pilot').visible).toBe(false);
});

it('resolves the 120 Hz firing order in both pressure signals and relaxes after lift', () => {
  const motor = new Collector(48000);
  const front = new Float32Array(24000),
    rear = new Float32Array(24000);
  let quiet = 0,
    hot = 0;
  for (let i = -12000; i < 48000; i++) {
    motor.sample(3600, i < 24000 ? 0.86 : 0);
    if (i < 0) continue;
    if (i < 24000) {
      front[i] = motor.engine;
      rear[i] = motor.exhaust;
      hot += motor.exhaust ** 2;
    }
    if (i >= 36000) quiet += motor.exhaust ** 2;
  }
  const energy = (a: Float32Array, hz: number) => {
    let re = 0,
      im = 0;
    for (let i = 0; i < a.length; i++) {
      const phase = (i * hz * Math.PI) / 24000;
      re += a[i]! * Math.cos(phase);
      im += a[i]! * Math.sin(phase);
    }
    return Math.hypot(re, im) / a.length;
  };
  for (const signal of [front, rear]) {
    expect(energy(signal, 120)).toBeGreaterThan(energy(signal, 102) * 8);
    expect(energy(signal, 120)).toBeGreaterThan(0.004);
  }
  expect(quiet * 2).toBeLessThan(hot * 0.42);
});
