import { readFileSync } from 'node:fs';
import { Box3, Raycaster, Vector3, type Mesh } from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { expect, it } from 'vitest';
import { silviaDriver } from '../src/renderer/silvia-driver';
import { passengerDoor } from '../src/renderer/passenger-door';
import { streetEngines } from '../src/shared/street-engines';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { SR20 } from '../src/audio/motor/sr20';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('fr_coupe')!.shell.path));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(bytes.buffer, '');
const p = (name: string) => scene.getObjectByName(name)!;
const at = (name: string) => p(name).getWorldPosition(new Vector3());
const box = (name: string) => new Box3().setFromObject(p(name), true);
const centre = (name: string) => box(name).getCenter(new Vector3());
const motion = silviaDriver(p('Cabin'), p('Handwheel'));
const straight = {
  steeringAngleRad: 0,
  engineRpm: 5000,
  speedKmh: 87,
  simTimeSec: 0,
  engineLoad: 0.95,
  brakingLightsOn: false,
  gear: 2,
  yawRateRadS: 0,
};

it('measures both S15 tips in the chase frame and keeps the wing over the stop', () => {
  expect(p('Coupe').userData.build).toBe('silvia-1999');
  const spec = streetEngines.fr_coupe,
    ears = new EngineAnchors(spec);
  ears.locate('chase', spec, 0);
  const listener = at('Camera_Chase');
  expect(ears.z).toBeCloseTo(centre('CamChest').z - listener.z, 5);
  expect(ears.endX).toBeCloseTo((centre('TipInner').x + centre('TipOuter').x) / 2, 5);
  expect(ears.endZ).toBeCloseTo(box('TipInner').max.z - listener.z, 5);
  expect(box('BumperRear').max.z - box('TipOuter').max.z).toBeCloseTo(0.035, 5);
  expect(box('Aerofoil').max.y).toBeGreaterThan(box('TriangleStop').max.y);
  expect(box('TriangleStop').min.y).toBeGreaterThan(box('Boot').max.y);
  ears.locate('cockpit', spec, 0);
  expect(ears.x).toBeCloseTo(-at('DriverEye').x);
  expect(ears.endX).toBeLessThan(0);
});

it('moves the long door and its mirror independently from the fixed quarter light', () => {
  const door = passengerDoor(p('Body'))!;
  const start = door.handle.clone(),
    glass = centre('FramelessR'),
    mirror = centre('MirrorR'),
    quarter = centre('QuarterLightR');
  try {
    door.swing(0.82);
    expect(door.handle.x - start.x).toBeGreaterThan(0.72);
    expect(centre('FramelessR').distanceTo(glass)).toBeGreaterThan(0.49);
    expect(centre('MirrorR').distanceTo(mirror)).toBeGreaterThan(0.195);
    expect(centre('QuarterLightR').distanceTo(quarter)).toBeLessThan(1e-6);
  } finally {
    door.dispose();
  }
  expect(door.handle.distanceTo(start)).toBeLessThan(1e-6);
});

it('places the load pod, calibrated 180 and 9000 scales, and all live readouts in sight', () => {
  motion(true, straight);
  scene.updateMatrixWorld(true);
  expect(at('DriverEye').distanceTo(at('Camera_Eye'))).toBeLessThan(1e-6);
  expect(at('LoadPointer').x).toBeLessThan(at('RoadSpeed').x);
  expect(at('RoadSpeed').x).toBeLessThan(at('EngineSpeed').x);
  expect(p('RoadSpeed').userData.limitFraction).toBeCloseTo(180 / 320);
  expect(p('EngineSpeed').userData.sweep).toBeCloseTo((4.165 * 8000) / 9000);
  const eye = at('DriverEye'),
    ray = new Raycaster();
  for (const key of ['GearWindow', 'DisplayEngineSpeed', 'DisplayRoadSpeed']) {
    const b = box(key),
      q = centre(key);
    for (const x of [b.min.x, q.x, b.max.x])
      for (const y of [b.min.y, q.y, b.max.y]) {
        const edge = new Vector3(x, y, b.max.z);
        ray.set(eye, edge.clone().sub(eye).normalize());
        ray.far = eye.distanceTo(edge);
        expect(
          ray.intersectObject(p('Column')).map((h) => h.object.name),
          key,
        ).toEqual([]);
      }
  }
  for (const k of ['MirrorL', 'MirrorCentre', 'MirrorR']) {
    const pane = p(k) as Mesh;
    const n = new Vector3()
      .fromBufferAttribute(pane.geometry.getAttribute('normal'), 0)
      .transformDirection(pane.matrixWorld);
    expect(eye.clone().sub(centre(k)).normalize().dot(n)).toBeGreaterThan(0.767);
  }
});

function sleeves() {
  for (const k of ['L', 'R']) {
    for (const [first, last] of [
      ['Upper', 'Lower'],
      ['Lower', 'Cuff'],
    ] as const) {
      const piece = p(first + k);
      const edge = piece.localToWorld(new Vector3(0, 0, piece.userData.span));
      expect(edge.distanceTo(at(last + k)), first + k).toBeLessThan(0.000021);
    }
  }
}

it('locates reverse below the last lane and seats the right glove on the ball through the 2–3 shift', () => {
  for (let gear = -1; gear <= 6; gear++) {
    motion(false);
    motion(false, { ...straight, gear });
    expect(p('Selector').rotation.z).toBeCloseTo(
      [-0.394, 0, 0.203, 0.203, 0, 0, -0.203, -0.203][gear + 1]!,
      5,
    );
    expect(Math.sign(p('Selector').rotation.x)).toBe(
      gear === 0 ? 0 : gear > 0 && gear % 2 ? -1 : 1,
    );
  }
  motion(false);
  for (let i = 0; i < 116; i++) {
    const v = {
      ...straight,
      simTimeSec: i / 120,
      gear: i < 60 ? 2 : 3,
      engineRpm: i < 60 ? 5200 + 25 * i : 4600,
    };
    motion.observeShift(v);
    motion(true, v);
    sleeves();
    if (i < 60) expect(p('Selector').rotation.z).toBeCloseTo(0.203, 5);
    if (i >= 60 && i <= 78) expect(at('GripR').distanceTo(at('Knob'))).toBeLessThan(0.00002);
    expect(at('GripL').distanceTo(at('Handwheel'))).toBeCloseTo(0.157, 5);
  }
  expect(at('GripR').distanceTo(at('Handwheel'))).toBeCloseTo(0.157, 5);
  expect(p('Hip').visible).toBe(false);
});

it('keeps one contact at both steering locks and clears the pilot for display', () => {
  motion(false);
  for (let i = -54; i <= 54; i++) {
    const angle = ((i / 54) * 35 * Math.PI) / 180;
    motion(false, { ...straight, steeringAngleRad: angle, simTimeSec: (54 + i) / 120 });
    sleeves();
    expect(p('Handwheel').rotation.z).toBeCloseTo(angle * 12.2, 5);
    expect(
      Math.min(...['GripL', 'GripR'].map((k) => at(k).distanceTo(at('Handwheel')))),
    ).toBeCloseTo(0.157, 5);
  }
  motion(false);
  expect(p('Pilot').visible).toBe(false);
});

it('retains the four-cylinder pulse and releases charge independently of the tail at 48 kHz', () => {
  const a = new SR20(48000),
    b = new SR20(48000);
  const block: number[] = [],
    tail: number[] = [];
  for (let i = -12000; i < 24000; i++) {
    a.sample(3600, 0.86, 0.68, 0);
    b.sample(3600, 0.86, 0.68, 0);
    if (i >= 0) {
      block.push(a.engine);
      tail.push(a.exhaust);
    }
  }
  const level = (v: number[], hz: number) => {
    let x = 0,
      y = 0;
    for (const [i, s] of v.entries()) {
      const t = (2 * Math.PI * hz * i) / 48000;
      x += s * Math.cos(t);
      y += s * Math.sin(t);
    }
    return Math.hypot(x, y) / v.length;
  };
  for (const row of [block, tail]) {
    expect(level(row, 120)).toBeGreaterThan(0.03);
    expect(level(row, 120)).toBeGreaterThan(level(row, 180) * 6);
    expect(row.every((s) => Number.isFinite(s) && Math.abs(s) < 0.26)).toBe(true);
  }
  let release = 0;
  for (let i = 0; i < 4800; i++) {
    a.sample(3200, 0.06, 0.165, 0.71);
    b.sample(3200, 0.06, 0.165, 0);
    release += Math.abs(a.engine - b.engine);
  }
  expect(release / 4800).toBeGreaterThan(0.012);
  expect(a.exhaust).toBe(b.exhaust);
});
