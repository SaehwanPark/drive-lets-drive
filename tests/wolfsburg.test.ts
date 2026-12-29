import { readFileSync } from 'node:fs';
import { Box3, Vector3, Raycaster } from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { expect, it } from 'vitest';
import { wolfsburgDriver } from '../src/renderer/wolfsburg-driver';
import { setPointer } from '../src/renderer/cabin-dials';
import { passengerDoor } from '../src/renderer/passenger-door';
import { streetEngines } from '../src/shared/street-engines';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { EA888 } from '../src/audio/motor/ea888';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('awd_hatch')!.shell.path));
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
const motion = wolfsburgDriver(p('Cabin'), p('Handwheel'));
const state = {
  engineRpm: 5100,
  gear: 2,
  simTimeSec: 0,
  speedKmh: 74,
  steeringAngleRad: 0,
  yawRateRadS: 0,
  brakingLightsOn: false,
  engineLoad: 0.94,
};

it('keeps the eye offset on one mount and seats all five milled faces inside each tyre', () => {
  expect(p('Coupe').userData.build).toBe('wolfsburg-2016');
  expect(p('Cabin').parent?.name).toBe('DriverEye');
  expect(position('Cabin').distanceTo(position('DriverEye'))).toBeLessThan(1e-6);
  expect(p('DriverSurround').parent?.name).toBe('Cabin');
  for (const wheel of ['FL', 'FR', 'RL', 'RR']) {
    const tire = bounds('Tyre_' + wheel);
    expect(tire.max.y - tire.min.y).toBeCloseTo(0.66, 4);
    for (let i = 0; i < 5; i++) expect(tire.containsBox(bounds('Milled' + i + wheel))).toBe(true);
  }
});

it('places the four lips a step apart and centres the emission between the two pairs', () => {
  const spec = streetEngines.awd_hatch,
    anchors = new EngineAnchors(spec);
  anchors.locate('chase', spec, 0);
  const lens = position('Camera_Chase');
  expect(anchors.z).toBeCloseTo(center('Block').z - lens.z, 5);
  let z = 0,
    x = 0;
  for (const side of ['L', 'R']) {
    const a = 'Rolled0' + side,
      b = 'Rolled1' + side;
    expect(bounds(a).max.z - bounds(b).max.z).toBeCloseTo(0.034, 4);
    z += (bounds(a).max.z + bounds(b).max.z) / 4;
    x += (center(a).x + center(b).x) / 4;
  }
  expect(anchors.endZ).toBeCloseTo(z - lens.z, 5);
  expect(anchors.endX).toBeCloseTo(x, 5);
  anchors.locate('cockpit', spec, 0);
  expect(anchors.endX).toBeCloseTo(x - position('DriverEye').x, 5);
});

it('swings only the front right leaf with its glass, trim and mirror', () => {
  const door = passengerDoor(p('Body'))!;
  const keys = ['FrontGlassR', 'CardFrontR', 'MirrorR', 'BackGlassR', 'FlashWing0R'];
  const before = keys.map(center),
    handle = door.handle.clone();
  try {
    door.swing(0.926);
    expect(door.handle.x - handle.x).toBeGreaterThan(0.65);
    for (const [i, k] of keys.entries()) {
      const d = before[i]!.distanceTo(center(k));
      if (i < 3) expect(d, k).toBeGreaterThan(0.08);
      else expect(d, k).toBeLessThan(0.00001);
    }
  } finally {
    door.dispose();
  }
  expect(door.handle.distanceTo(handle)).toBeLessThan(0.00001);
});

it('reads 80 mph at noon, compresses the upper scale and stops at 200', () => {
  const pivot = p('RoadSpeed');
  for (const [mph, units] of [
    [0, 1.25],
    [40, 0.875],
    [80, 0.5],
    [140, 0.125],
    [200, -0.25],
    [230, -0.25],
    [0, 1.25],
  ] as const) {
    setPointer(pivot, (mph * 1.609344) / 280);
    expect(pivot.rotation.z).toBeCloseTo(Math.PI * units, 6);
  }
});

it('keeps the three live windows in view between the hub and flat-bottom rim', () => {
  motion(false);
  const eye = position('DriverEye'),
    ray = new Raycaster();
  for (const k of ['GearWindow', 'DisplayEngineSpeed', 'DisplayRoadSpeed']) {
    const b = bounds(k),
      c = center(k);
    for (const x of [b.min.x, c.x, b.max.x])
      for (const y of [b.min.y, c.y, b.max.y]) {
        const to = new Vector3(x, y, b.max.z);
        ray.set(eye, to.clone().sub(eye).normalize());
        ray.far = to.distanceTo(eye);
        expect(
          ray.intersectObject(p('Column')).map((h) => h.object.name),
          k,
        ).toEqual([]);
      }
  }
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

it('depresses reverse before crossing first, selects six forward gears and resets', () => {
  const lever = p('Selector'),
    base = lever.position.y;
  motion(false);
  for (let i = 0; i < 42; i++) {
    motion(true, { ...state, gear: i === 0 ? 1 : -1, simTimeSec: i / 120 });
    if (i === 10) {
      expect(lever.position.y - base).toBeCloseTo(-0.011, 6);
      expect(lever.rotation.z).toBeCloseTo(0.214, 6);
      expect(lever.rotation.x).toBeCloseTo(0, 6);
    }
  }
  expect(lever.rotation.z).toBeCloseTo(0.432, 6);
  expect(lever.rotation.x).toBeLessThan(0);
  for (let gear = 0; gear <= 6; gear++) {
    motion(false);
    motion(false, { ...state, gear });
    expect(lever.position.y).toBeCloseTo(base, 6);
    expect(lever.rotation.z).toBeCloseTo([0, 0.214, 0.214, 0, 0, -0.214, -0.214][gear]!, 6);
    expect(Math.sign(lever.rotation.x)).toBe(gear === 0 ? 0 : gear % 2 ? -1 : 1);
  }
  motion(false);
  expect(lever.rotation.z).toBe(0);
  expect(lever.rotation.x).toBe(0);
});

const palm = Math.hypot(0.173, 0.036, 0.011);
it('tracks the knob in second to third while keeping the left hand on the rim', () => {
  for (let i = 0; i < 115; i++) {
    const v = {
      ...state,
      gear: i < 60 ? 2 : 3,
      engineRpm: i < 60 ? 4900 + 25 * i : 4350,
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

it('feeds through the 12.8 ratio without moving both hands off the rim', () => {
  for (let i = -70; i <= 70; i++) {
    const angle = (i * Math.PI) / 360;
    motion(false, { ...state, steeringAngleRad: angle, simTimeSec: (i + 70) / 120 });
    reach();
    expect(p('Handwheel').rotation.z).toBeCloseTo(12.8 * angle, 5);
    const gaps = ['GripL', 'GripR'].map((k) => position(k).distanceTo(position('Handwheel')));
    expect(Math.min(...gaps)).toBeCloseTo(palm, 5);
  }
  motion(false);
  expect(p('Pilot').visible).toBe(false);
});

it('delays the rear pair, follows the 180-degree firing interval and vents into the inlet only', () => {
  const a = new EA888(48000),
    b = new EA888(48000);
  const tone = (data: number[], hz: number) => {
    let x = 0,
      y = 0;
    for (const [i, v] of data.entries()) {
      const t = (2 * Math.PI * i * hz) / 48000;
      x += Math.sin(t) * v;
      y += Math.cos(t) * v;
    }
    return Math.hypot(x, y) / data.length;
  };
  for (const rpm of [3600, 5400]) {
    const block: number[] = [],
      pipe: number[] = [];
    for (let i = -12000; i < 24000; i++) {
      a.sample(rpm, 0.86, 0.84, 0);
      b.sample(rpm, 0.86, 0.84, 0);
      if (rpm === 3600 && i < -11661) expect(a.exhaust).toBe(0);
      if (i >= 0) {
        block.push(a.engine);
        pipe.push(a.exhaust);
      }
    }
    for (const row of [block, pipe]) {
      const main = tone(row, rpm / 30);
      expect(main).toBeGreaterThan(0.028);
      expect(main).toBeGreaterThan(tone(row, rpm / 60) * 4);
      expect(row.every((v) => Number.isFinite(v) && Math.abs(v) < 0.266)).toBe(true);
    }
  }
  let change = 0;
  for (let i = 0; i < 4800; i++) {
    a.sample(3400, 0.08, 0.184, 0.76);
    b.sample(3400, 0.08, 0.184, 0);
    change += Math.abs(a.engine - b.engine);
  }
  expect(change / 4800).toBeGreaterThan(0.01);
  expect(a.exhaust).toBe(b.exhaust);
});
