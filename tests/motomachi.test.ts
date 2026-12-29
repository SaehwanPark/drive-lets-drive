import { readFileSync } from 'node:fs';
import { Box3, Vector3, Raycaster } from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { expect, it } from 'vitest';
import { motomachiDriver, motomachiSkirt } from '../src/renderer/motomachi-driver';
import { passengerDoor } from '../src/renderer/passenger-door';
import { streetEngines } from '../src/shared/street-engines';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { JZ } from '../src/audio/motor/jz';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('fr_grand')!.shell.path));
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
const motion = motomachiDriver(p('Cabin'), p('Handwheel'));
const state = {
  engineRpm: 5450,
  gear: 2,
  simTimeSec: 0,
  speedKmh: 76,
  steeringAngleRad: 0,
  yawRateRadS: 0,
  brakingLightsOn: false,
  engineLoad: 0.94,
};

it('measures the JZA80 engine, single tail and standard lens on the packed body', () => {
  expect(p('Coupe').userData.build).toBe('motomachi-1993');
  const spec = streetEngines.fr_grand,
    anchors = new EngineAnchors(spec);
  anchors.locate('chase', spec, 0);
  const lens = position('Camera_Chase');
  expect(anchors.z).toBeCloseTo(center('CamChest').z - lens.z, 5);
  expect(anchors.endZ).toBeCloseTo(bounds('SingleExit').max.z - lens.z, 5);
  expect(anchors.endX).toBeCloseTo(center('SingleExit').x, 5);
  expect(bounds('SingleExit').max.z).toBeLessThan(center('Registration').z);
  expect(bounds('Hoop').max.y).toBeGreaterThan(bounds('StopBar').max.y);
  anchors.locate('cockpit', spec, 0);
  expect(anchors.endX).toBeCloseTo(center('SingleExit').x - position('DriverEye').x, 5);
});

it('keeps the 70–90 band latched and the fixed air seal clear of the moving lip', () => {
  const slide = p('AirDam'),
    deploy = motomachiSkirt(slide);
  const rest = bounds('DamLeaf').min.y,
    seal = center('LowerValance');
  let time = 0;
  const drive = (speedKmh: number, seconds = 1) => {
    deploy({ speedKmh, simTimeSec: (time += seconds) }, seconds);
    return rest - bounds('DamLeaf').min.y;
  };
  expect(drive(90)).toBe(0);
  expect(drive(91, 0.2)).toBeGreaterThan(0);
  expect(drive(80)).toBeCloseTo(0.054, 5);
  expect(drive(70)).toBeCloseTo(0.054, 5);
  expect(bounds('DamLeaf').min.y - bounds('Tyre_FL').min.y).toBeGreaterThan(0.14);
  expect(drive(69)).toBeCloseTo(0, 6);
  expect(center('LowerValance').distanceTo(seal)).toBe(0);
  drive(141);
  deploy();
  expect(bounds('DamLeaf').min.y).toBeCloseTo(rest, 5);
});

it('hinges the glass, door pull and mirror while the brake intake stays put', () => {
  const door = passengerDoor(p('Body'))!;
  const keys = ['MirrorR', 'DoorGlass1R', 'PocketLiningR', 'Fixed1R', 'SideDuctR'];
  const before = keys.map(center),
    handle = door.handle.clone();
  try {
    door.swing(0.926);
    expect(door.handle.x - handle.x).toBeGreaterThan(0.96);
    for (const [i, k] of keys.entries()) {
      const d = before[i]!.distanceTo(center(k));
      if (i < 3) expect(d, k).toBeGreaterThan(0.13);
      else expect(d, k).toBeLessThan(0.00001);
    }
  } finally {
    door.dispose();
  }
  expect(door.handle.distanceTo(handle)).toBeLessThan(0.00001);
});

it('keeps the three live windows open below the raised tachometer at straight ahead', () => {
  motion(false);
  expect(position('EngineSpeed').y).toBeGreaterThan(position('RoadSpeed').y);
  expect(p('RoadSpeed').userData.limitFraction).toBe(180 / 320);
  const eye = position('DriverEye'),
    ray = new Raycaster();
  for (const k of ['NumberSlot0', 'NumberSlot1', 'NumberSlot2']) {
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

it('moves the right glove through the inclined RZ gate, lifts reverse and resets', () => {
  const ring = p('LiftRing');
  const base = ring.position.y;
  for (let g = -1; g < 7; g++) {
    motion(false);
    motion(false, { ...state, gear: g });
    expect(ring.position.y - base).toBeCloseTo(g < 0 ? 0.013 : 0, 6);
    expect(p('Selector').rotation.z).toBeCloseTo(
      [-0.429, 0, 0.224, 0.224, 0, 0, -0.224, -0.224][g + 1]!,
      5,
    );
    expect(Math.sign(p('Selector').rotation.x)).toBe(!g ? 0 : g > 0 && g % 2 ? -1 : 1);
  }
  motion(false);
  for (let i = 0; i < 115; i++) {
    const v = {
      ...state,
      gear: i < 60 ? 2 : 3,
      engineRpm: i < 60 ? 5200 + 25 * i : 4510,
      simTimeSec: i / 120,
    };
    motion.observeShift(v);
    motion(true, v);
    reach();
    if (i >= 60 && i <= 80)
      expect(position('GripR').distanceTo(position('Knob'))).toBeLessThan(0.00001);
    expect(position('GripL').distanceTo(position('Handwheel'))).toBeCloseTo(0.177, 5);
  }
  expect(p('Hip').visible).toBe(false);
  expect(position('GripR').distanceTo(position('Handwheel'))).toBeCloseTo(0.177, 5);
  motion(false);
});

it('maintains one contact throughout the supported 35 degree lock in either direction', () => {
  for (let i = -67; i <= 67; i++) {
    const angle = (i * 35 * Math.PI) / (67 * 180);
    motion(false, { ...state, steeringAngleRad: angle, simTimeSec: (i + 67) / 120 });
    reach();
    expect(p('Handwheel').rotation.z).toBeCloseTo(12.7 * angle, 5);
    const r = ['GripL', 'GripR'].map((k) => position(k).distanceTo(position('Handwheel')));
    expect(Math.min(...r)).toBeCloseTo(0.177, 5);
  }
  motion(false);
  expect(p('Pilot').visible).toBe(false);
});

it('preserves the 120 degree firing interval, splits manifold flow and releases the inlet at 48 kHz', () => {
  const a = new JZ(48000),
    b = new JZ(48000);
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
  for (const rpm of [3600, 4800]) {
    const block: number[] = [],
      pipe: number[] = [];
    for (let i = -12000; i < 24000; i++) {
      a.sample(rpm, 0.86, 0.84, 0);
      b.sample(rpm, 0.86, 0.84, 0);
      if (i >= 0) {
        block.push(a.engine);
        pipe.push(a.exhaust);
      }
    }
    for (const row of [block, pipe]) {
      const main = tone(row, rpm / 20);
      expect(main).toBeGreaterThan(0.03);
      expect(main).toBeGreaterThan(tone(row, rpm / 30) * 4);
      expect(row.every((v) => Number.isFinite(v) && Math.abs(v) < 0.268)).toBe(true);
    }
    if (rpm === 3600) expect(tone(pipe, 270)).toBeGreaterThan(0.007);
    else expect(tone(pipe, 360)).toBeLessThan(0.006);
  }
  let change = 0;
  for (let i = 0; i < 4800; i++) {
    a.sample(3400, 0.08, 0.184, 0.76);
    b.sample(3400, 0.08, 0.184, 0);
    change += Math.abs(a.engine - b.engine);
  }
  expect(change / 4800).toBeGreaterThan(0.013);
  expect(a.exhaust).toBe(b.exhaust);
});
