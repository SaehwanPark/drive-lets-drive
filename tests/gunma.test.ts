import { readFileSync } from 'node:fs';
import { Box3, Vector3, Raycaster } from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { expect, it } from 'vitest';
import { gunmaDriver } from '../src/renderer/gunma-driver';
import { setPointer } from '../src/renderer/cabin-dials';
import { passengerDoor } from '../src/renderer/passenger-door';
import { streetEngines } from '../src/shared/street-engines';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { EJ257 } from '../src/audio/motor/ej257';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('awd_rally')!.shell.path));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(bytes.buffer, '');
const p = (k: string) => scene.getObjectByName(k)!;
const position = (k: string) => p(k).getWorldPosition(new Vector3());
const bounds = (k: string) => {
  const part = p(k);
  part.updateWorldMatrix(true, false);
  return new Box3().setFromObject(part, true);
};
const center = (k: string) => bounds(k).getCenter(new Vector3());
const motion = gunmaDriver(p('Cabin'), p('Handwheel'));
const state = {
  engineRpm: 5100,
  gear: 2,
  simTimeSec: 0,
  speedKmh: 74,
  steeringAngleRad: 0,
  yawRateRadS: 0,
  handbrakeActive: false,
  brakingLightsOn: false,
  engineLoad: 0.94,
};

it('fits both arms of each split spoke to the 680 mm rolling envelope', () => {
  expect(p('Coupe').userData.build).toBe('gunma-2019');
  expect(position('Cabin').distanceTo(position('DriverEye'))).toBeLessThan(0.00001);
  for (const corner of ['FL', 'FR', 'RL', 'RR']) {
    const tyre = bounds('Tyre_' + corner);
    expect(tyre.max.y - tyre.min.y).toBeCloseTo(0.68, 4);
    for (let i = 0; i < 10; i++)
      for (const arm of ['Drive', 'Split']) {
        expect(tyre.containsBox(bounds(arm + i + corner))).toBe(true);
      }
  }
  expect(bounds('RaisedWing').min.y).toBeGreaterThan(position('DriverEye').y - 0.08);
});

it('uses one physical scatter emitter per three-piece brake and a separate centre stop', () => {
  for (const side of ['L', 'R']) {
    const pieces = p('Brake_' + side).children;
    expect(pieces).toHaveLength(3);
    const outer = pieces.filter((n) => /^(Brake_|OuterStop)/.test(n.name));
    expect(outer.map((n) => n.name)).toEqual(['OuterStop' + side]);
    for (const n of pieces) expect(n).toHaveProperty('material.name', 'Stop');
  }
  expect(p('HighStop')).toHaveProperty('material.name', 'Stop');
});

it('anchors the turbo four and averages its stepped pairs at the actual lips', () => {
  const spec = streetEngines.awd_rally,
    origin = new EngineAnchors(spec);
  origin.locate('chase', spec, 0);
  const chase = position('Camera_Chase');
  expect(origin.z).toBeCloseTo(center('Block').z - chase.z, 5);
  let end = 0,
    x = 0;
  for (const side of ['L', 'R']) {
    const a = 'Tip' + side + 'Inner',
      b = 'Tip' + side + 'Outer';
    expect(bounds(a).max.z - bounds(b).max.z).toBeCloseTo(0.034, 5);
    end += (bounds(a).max.z + bounds(b).max.z) * 0.25;
    x += (center(a).x + center(b).x) * 0.25;
  }
  expect(origin.endZ).toBeCloseTo(end - chase.z, 5);
  expect(origin.endX).toBeCloseTo(x, 5);
  origin.locate('cockpit', spec, 0);
  expect(origin.endX).toBeCloseTo(x - position('DriverEye').x, 5);
});

it('moves the front door with its trim and mirror, leaving the rear quarter on the shell', () => {
  const door = passengerDoor(p('Body'))!;
  const leaf = [
    'WindowFrontR',
    'InnerDoorR',
    'MirrorR',
    'WindowRearR',
    'CornerGlassR',
    'RearCardR',
  ];
  const start = leaf.map(center),
    pull = door.handle.clone();
  try {
    door.swing(1.06);
    expect(door.handle.x - pull.x).toBeGreaterThan(0.7);
    leaf.forEach((name, i) => {
      const delta = start[i]!.distanceTo(center(name));
      if (i < 3) expect(delta, name).toBeGreaterThan(0.075);
      else expect(delta, name).toBeLessThan(0.00001);
    });
  } finally {
    door.dispose();
  }
  expect(pull.distanceTo(door.handle)).toBeLessThan(0.00001);
});

it('keeps 180 mph at the end of the 225 degree travel and the tach at 8000', () => {
  for (const [k, span, scale] of [
    ['RoadSpeed', 180 * 1.609344, 280],
    ['EngineSpeed', 8000, 8000],
  ] as const) {
    for (const f of [0, 0.25, 0.4, 0.75, 1, 1.01, 0]) {
      setPointer(p(k), (f * span) / scale);
      expect(p(k).rotation.z).toBeCloseTo(Math.PI * (1 - 1.25 * Math.min(1, f)), 6);
    }
  }
});

it('leaves all 27 live glyph samples in front of the tilted LCD and visible at centre lock', () => {
  motion(true, state);
  scene.updateMatrixWorld();
  const ray = new Raycaster(),
    eye = position('DriverEye');
  const tray = p('ReadoutPlane');
  expect(tray.rotation.x).toBeCloseTo(-0.19, 5);
  for (const [k, y, w, h] of [
    ['GearWindow', -1, 14, 23],
    ['DisplayEngineSpeed', -27, 43.7, 16],
    ['DisplayRoadSpeed', 31, 39.6, 16.4],
  ] as const) {
    for (const a of [-0.5, 0, 0.5])
      for (const b of [-0.5, 0, 0.5]) {
        const to = tray.localToWorld(new Vector3((a * w) / 1000, (y + h * b) / 1000, 0.000336));
        ray.set(eye, to.clone().sub(eye).normalize());
        ray.far = to.distanceTo(eye) + 0.002;
        const hits = ray.intersectObjects(
          ['Column', 'DialMount', 'InnerTrim', 'GripR', 'GripL'].map(p),
        );
        expect(hits[0]?.object.name, k).toBe(k);
        expect(hits[0]!.distance).toBeGreaterThan(to.distanceTo(eye));
      }
  }
  motion(false);
});

function reach() {
  for (const side of ['L', 'R']) {
    for (const [name, end] of [
      ['Upper', 'Lower'],
      ['Lower', 'Cuff'],
    ] as const) {
      const arm = p(name + side);
      const tip = arm.localToWorld(new Vector3(0, 0, arm.userData.span));
      expect(tip.distanceTo(position(end + side)), name + side).toBeLessThan(0.00002);
    }
  }
}

it('raises the collar before moving beyond sixth and releases it only after leaving reverse', () => {
  const stick = p('Selector'),
    lock = p('ReverseRing'),
    initial = lock.position.y;
  motion(false);
  for (let j = 0; j <= 66; j++) {
    const v = { ...state, gear: j === 0 || j >= 34 ? 6 : -1, simTimeSec: j / 120 };
    motion(true, v);
    if (j === 10 || j === 45) {
      expect(lock.position.y - initial).toBeCloseTo(0.008, 5);
      expect(stick.rotation.x).toBeCloseTo(0, 5);
    }
    if (j === 10) expect(stick.rotation.z).toBeCloseTo(-0.174, 5);
    if (j === 33) {
      expect(stick.rotation.z).toBeCloseTo(-0.36, 5);
      expect(stick.rotation.x).toBeCloseTo(0.246, 5);
    }
  }
  expect(lock.position.y).toBeCloseTo(initial, 6);
  for (let gear = 0; gear <= 6; gear++) {
    motion(false);
    motion(true, { ...state, gear });
    expect(stick.rotation.x).toBeCloseTo(gear === 0 ? 0 : gear % 2 ? -0.256 : 0.246, 6);
    expect(stick.rotation.z).toBeCloseTo([0, 0.174, 0.174, 0, 0, -0.174, -0.174][gear]!, 6);
  }
  motion(false);
});

it('builds charge and lights the shift strip from the sample without changing its load', () => {
  const v = { ...state, engineLoad: 0.86, engineRpm: 6700, handbrakeActive: true };
  for (let i = 0; i < 60; i++) motion(true, Object.freeze({ ...v, simTimeSec: i / 120 }));
  const boost = p('ChargePointer');
  expect(boost.rotation.z).toBeLessThan(0.52);
  expect(p('Load6').visible).toBe(true);
  expect(p('Load7').visible).toBe(false);
  expect(p('ShiftBar').visible).toBe(true);
  expect(p('BrakeGrip').rotation.x).toBeCloseTo(0.28, 6);
  for (let i = 60; i < 90; i++) motion(false, { ...state, simTimeSec: i / 120, engineLoad: 0 });
  expect(boost.rotation.z).toBeGreaterThan(3.59);
  expect(p('ShiftBar').visible).toBe(false);
  expect(p('BrakeGrip').rotation.x).toBe(0);
  motion(false);
});

const palm = Math.hypot(0.1745, 1.0355 - 1.0086164835, -0.351 + 0.344);
it('tracks the knob in second to third while keeping the left hand on the rim', () => {
  for (let i = 0; i < 115; i++) {
    const v = {
      ...state,
      gear: i < 60 ? 2 : 3,
      engineRpm: i < 60 ? 5250 + 25 * i : 4350,
      simTimeSec: i / 120,
    };
    motion.observeShift(v);
    motion(true, v);
    reach();
    if (i >= 60 && i <= 80)
      expect(position('GripR').distanceTo(position('Knob'))).toBeLessThan(0.00001);
    expect(position('GripL').distanceTo(position('Handwheel'))).toBeCloseTo(palm, 5);
  }
  expect(p('Hip').visible).toBe(false);
  expect(position('GripR').distanceTo(position('Handwheel'))).toBeCloseTo(palm, 5);
  motion(false);
});

it('feeds through the 12.1 ratio without moving both hands off the rim', () => {
  for (let i = -70; i <= 70; i++) {
    const angle = (i * Math.PI) / 360;
    motion(false, { ...state, steeringAngleRad: angle, simTimeSec: (i + 70) / 120 });
    reach();
    expect(p('Handwheel').rotation.z).toBeCloseTo(12.1 * angle, 5);
    const gaps = ['GripL', 'GripR'].map((k) => position(k).distanceTo(position('Handwheel')));
    expect(Math.min(...gaps)).toBeCloseTo(palm, 5);
  }
  motion(false);
  expect(p('Pilot').visible).toBe(false);
});

it('keeps the firing order strong at the head, with unequal-runner sidebands confined mainly to the tail', () => {
  const a = new EJ257(48000),
    b = new EJ257(48000),
    head: number[] = [],
    tail: number[] = [];
  for (let i = 0; i < 36000; i++) {
    for (const synth of [a, b]) synth.sample(3600, 0.86, 0.84, 0);
    if (i < 1200) expect(a.exhaust).toBe(0);
    if (i >= 12000) {
      head.push(a.engine);
      tail.push(a.exhaust);
    }
  }
  function tone(row: number[], hz: number) {
    let x = 0,
      y = 0;
    for (const [i, v] of row.entries()) {
      const angle = (2 * Math.PI * hz * i) / 48000;
      x += v * Math.sin(angle);
      y += v * Math.cos(angle);
    }
    return Math.hypot(x, y) / row.length;
  }
  for (const row of [head, tail]) {
    expect(tone(row, 120)).toBeGreaterThan(0.029);
    expect(row.every((v) => Number.isFinite(v) && Math.abs(v) < 0.255)).toBe(true);
  }
  for (const side of [90, 150]) {
    expect(tone(tail, side)).toBeGreaterThan(0.015);
    expect(tone(head, side)).toBeLessThan(0.003);
  }
  let relief = 0;
  for (let j = 0; j < 4800; j++) {
    a.sample(3400, 0.08, 0.184, 0.76);
    b.sample(3400, 0.08, 0.184, 0);
    relief += Math.abs(a.engine - b.engine);
  }
  expect(relief / 4800).toBeGreaterThan(0.012);
  expect(a.exhaust).toBe(b.exhaust);
});
