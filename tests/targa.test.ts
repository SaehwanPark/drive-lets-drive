import { readFileSync } from 'node:fs';
import { Box3, Vector3, Raycaster } from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { expect, it } from 'vitest';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { MA103 } from '../src/audio/motor/ma103';
import { setPointer } from '../src/renderer/cabin-dials';
import { passengerDoor } from '../src/renderer/passenger-door';
import { targaDriver, targaSpoiler } from '../src/renderer/targa-driver';
import { streetEngines } from '../src/shared/street-engines';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('rr_targa')!.shell.path));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(bytes.buffer, '');
const p = (name: string) => scene.getObjectByName(name)!;
const pos = (name: string) => p(name).getWorldPosition(new Vector3());
function box(name: string) {
  const node = p(name);
  node.updateWorldMatrix(true, false);
  return new Box3().setFromObject(node, true);
}
const centre = (name: string) => box(name).getCenter(new Vector3());
const motion = targaDriver(p('Cabin'), p('Handwheel'));
const v = {
  engineRpm: 4300,
  gear: 2,
  simTimeSec: 0,
  speedKmh: 81,
  steeringAngleRad: 0,
  yawRateRadS: 0,
  handbrakeActive: false,
  tcsActive: false,
  brakingLightsOn: false,
  engineLoad: 0.79,
};

it('combines a separate hoop and glass with the narrower rolling envelopes', () => {
  expect(p('Coupe').userData.build).toBe('targa-2015');
  expect(pos('Cabin').distanceTo(pos('DriverEye'))).toBeLessThan(0.00001);
  for (const k of ['L', 'R']) {
    expect(box('SatinBridge' + k).max.y).toBeGreaterThan(pos('DriverEye').y + 0.15);
    expect(box('Canopy' + k).max.z).toBeCloseTo(1.706, 3);
    expect(p('Brake_' + k).getObjectByName('OuterStop' + k)).toBeDefined();
    for (const axle of ['F', 'R']) {
      const id = axle + k,
        tyre = box('Tyre_' + id);
      expect(tyre.max.y - tyre.min.y).toBeCloseTo(0.66, 4);
      expect(tyre.max.x - tyre.min.x).toBeCloseTo(0.21, 4);
      const disc = box('TrackOuter' + id);
      expect(disc.max.y - disc.min.y).toBeCloseTo(axle === 'F' ? 0.34 : 0.33, 2);
      expect(p('FixedBridge' + id).parent).toBe(p('Steer_' + id));
      for (let i = 0; i < 5; i++)
        for (let j = 0; j < 2; j++) expect(tyre.containsBox(box('Ray' + i + j + id))).toBe(true);
    }
  }
});

it('carries the convex pane and trim on the moving door while the rear glass stays put', () => {
  const door = passengerDoor(p('Body'))!;
  const pull = door.handle.clone(),
    glass = centre('CanopyR'),
    strip = centre('SatinBridgeR');
  const leaf = ['MirrorGlassR', 'CardPadR', 'WindowSlotR', 'ReleaseR'];
  const start = leaf.map(centre);
  try {
    door.swing(1.055);
    expect(door.handle.x - pull.x).toBeGreaterThan(0.74);
    for (const [i, key] of leaf.entries())
      expect(centre(key).distanceTo(start[i]!)).toBeGreaterThan(0.17);
    expect(centre('CanopyR').distanceTo(glass)).toBeLessThan(0.00001);
    expect(centre('SatinBridgeR').distanceTo(strip)).toBeLessThan(0.00001);
  } finally {
    door.dispose();
  }
  expect(door.handle.distanceTo(pull)).toBeLessThan(0.00001);
});

it('deploys above 120, stays out through 80 and resets on a new drive', () => {
  const pin = p('Tailplane'),
    spoiler = targaSpoiler(pin),
    y = pin.position.y;
  const shoe = centre('WingShoeR'),
    tip = centre('AerodynamicLip');
  const advance = (simTimeSec: number, speedKmh: number, seconds = 1) =>
    spoiler({ simTimeSec, speedKmh }, seconds);
  advance(1, 120);
  expect(pin.position.y).toBe(y);
  advance(1.4, 121, 0.4);
  const partial = pin.position.y;
  expect(partial).toBeGreaterThan(y);
  advance(1.4, 121, 0.4);
  expect(pin.position.y).toBe(partial);
  advance(2.4, 100);
  expect(pin.rotation.x).toBeCloseTo(-0.292, 5);
  expect(centre('AerodynamicLip').y - tip.y).toBeGreaterThan(0.073);
  expect(centre('WingShoeR').distanceTo(shoe)).toBeLessThan(0.00001);
  advance(3.4, 80);
  expect(pin.position.y).toBeGreaterThan(partial);
  advance(4.4, 79);
  expect(pin.position.y).toBe(y);
  advance(5.4, 130);
  advance(0, 99);
  expect(pin.position.y).toBe(y);
  spoiler();
});

it('keeps 200 mph and 9000 rpm as the printed end stops', () => {
  for (const [name, span, units, limit] of [
    ['EngineSpeed', 267, 8000, 9000],
    ['RoadSpeed', 197, 320, 200 * 1.609344],
  ] as const)
    for (const fraction of [0, 0.3, 0.7, 1, 0.115]) {
      setPointer(p(name), fraction);
      expect(p(name).rotation.z).toBeCloseTo(
        ((225 - (span * fraction * units) / limit) * Math.PI) / 180,
        6,
      );
    }
});

it('leaves all three digital apertures clear under the steering rim in the driving position', () => {
  motion(true, v);
  scene.updateMatrixWorld();
  const eye = pos('DriverEye'),
    ray = new Raycaster(),
    plate = p('DialMount');
  expect(plate.rotation.x).toBeCloseTo(-0.19, 5);
  for (const [key, x, y, w, h] of [
    ['RoadWell', 0, -23, 39.6, 16.4],
    ['EngagedWell', 0, -1, 14, 23],
    ['EngineWell', 110, 9, 43.7, 16],
  ] as const) {
    for (const a of [-0.5, 0, 0.5])
      for (const b of [-0.5, 0, 0.5]) {
        const point = plate.localToWorld(
          new Vector3((x + w * a) / 1000, (y + h * b) / 1000, 0.000336),
        );
        ray.set(eye, point.clone().sub(eye).normalize());
        ray.far = point.distanceTo(eye) + 0.002;
        const hit = ray.intersectObjects(
          ['Column', 'DialMount', 'InnerTrim', 'GripL', 'GripR'].map(p),
        )[0]!;
        expect(hit.object.name).toBe(key);
        expect(hit.distance).toBeGreaterThan(eye.distanceTo(point));
      }
  }
  motion(false);
});

function arms() {
  for (const side of ['L', 'R'])
    for (const [a, b] of [
      ['Upper', 'Lower'],
      ['Lower', 'Cuff'],
    ] as const) {
      const arm = p(a + side);
      const end = arm.localToWorld(new Vector3(0, 0, arm.userData.span));
      expect(end.distanceTo(pos(b + side)), a + side).toBeLessThan(0.00002);
    }
}

it('uses the far left forward gate for reverse, shifting through neutral with clutch travel', () => {
  motion(false);
  const clutch = p('ClutchPedal'),
    rest = clutch.position.z,
    lever = p('Selector');
  motion(false, { ...v, gear: 6 });
  expect(lever.rotation.z).toBeLessThan(0);
  let touch = 0;
  for (let i = 1; i < 82; i++) {
    motion(false, { ...v, gear: -1, simTimeSec: i * 0.01 });
    if (i === 24) {
      expect(lever.rotation.x).toBeCloseTo(0, 5);
      expect(clutch.position.z).toBeLessThan(rest - 0.03);
    }
    if (pos('Knob').distanceTo(pos('GripR')) < 0.003) touch++;
    arms();
  }
  expect(touch).toBeGreaterThan(12);
  expect(lever.rotation.z).toBeGreaterThan(0.31);
  expect(lever.rotation.x).toBeLessThan(0);
  expect(clutch.position.z).toBe(rest);
  motion(false);
});

it('retains one glove on the rim and the cuff joints through full lock', () => {
  motion(false);
  for (let i = -45; i <= 45; i++) {
    const steeringAngleRad = ((i / 45) * 35 * Math.PI) / 180;
    motion(true, { ...v, steeringAngleRad, simTimeSec: (i + 45) / 60 });
    expect(p('Handwheel').rotation.z).toBeCloseTo(steeringAngleRad * 13.2, 6);
    const gaps = ['GripL', 'GripR'].map((k) => pos(k).distanceTo(pos('Handwheel')));
    expect(Math.min(...gaps)).toBeCloseTo(0.182, 5);
    arms();
  }
  motion(false);
});

it('turns the stopwatch with sim time and operates the low parking switch', () => {
  const start = p('AcceleratorPedal').rotation.x;
  motion(true, { ...v, simTimeSec: 75, handbrakeActive: true, tcsActive: true });
  expect(p('Second').rotation.z).toBeCloseTo(0, 6);
  expect(p('Minute').rotation.z).toBeCloseTo(2 * Math.PI * (0.25 - 75 / 3600), 5);
  expect(p('ParkingLED').visible && p('Traction').visible).toBe(true);
  expect(p('ParkingBrake').rotation.x).toBeGreaterThan(0.19);
  expect(p('AcceleratorPedal').rotation.x).toBeLessThan(start);
  expect(p('Hip').visible).toBe(false);
  motion(false);
  expect(p('Pilot').visible || p('Alarm').visible).toBe(false);
});

it('locates both rear heads and all four tips relative to the close chase and driver', () => {
  const spec = streetEngines.rr_targa;
  const source = new EngineAnchors(spec);
  const mean = (names: string[], f: (k: string) => number) =>
    names.reduce((sum, k) => sum + f(k), 0) / names.length;
  const ends = ['RimEndL0', 'RimEndL1', 'RimEndR0', 'RimEndR1'];
  const heads = ['Head0L', 'Head1L', 'Head2L', 'Head0R', 'Head1R', 'Head2R'];
  expect(source.outlet).toBeCloseTo(
    mean(ends, (k) => box(k).max.z),
    4,
  );
  expect(source.outletX).toBeCloseTo(
    mean(ends, (k) => centre(k).x),
    5,
  );
  expect(source.block).toBeCloseTo(
    mean(heads, (k) => centre(k).z),
    5,
  );
  source.locate('chase', spec, 0);
  expect(source.endZ).toBeCloseTo(source.outlet - pos('Camera_Chase').z, 5);
  source.locate('cockpit', spec, 0);
  expect(source.z).toBeCloseTo(source.block - pos('DriverEye').z, 5);
  expect(source.endX).toBeCloseTo(-pos('DriverEye').x, 5);
});

it('fires three times per revolution, with delayed exhaust and a separate intake rising under load', () => {
  const rate = 48000,
    motor = new MA103(rate);
  let first = -1;
  for (let i = 0; i < 1800; i++) {
    motor.sample(920, 0);
    if (first < 0 && motor.exhaust !== 0) first = i;
  }
  expect(first).toBeGreaterThan(rate / 46 + 128);
  expect(first).toBeLessThan(rate / 46 + 205);
  function sample(load: number) {
    let e = 0,
      t = 0,
      fund = 0,
      quad = 0,
      dc = 0,
      peak = 0;
    for (let i = 0; i < rate; i++) {
      motor.sample(3600, load);
      if (i < rate / 2) continue;
      e += motor.engine ** 2;
      t += motor.exhaust ** 2;
      peak = Math.max(peak, Math.abs(motor.engine), Math.abs(motor.exhaust));
      dc += motor.exhaust;
      const a = (2 * Math.PI * 180 * i) / rate;
      fund += Math.sin(a) * motor.exhaust;
      quad += Math.cos(a) * motor.exhaust;
    }
    return { e, t, pressure: (Math.hypot(fund, quad) * 4) / rate, dc: (dc * 2) / rate, peak };
  }
  const pull = sample(0.92),
    coast = sample(0);
  expect(pull.peak).toBeLessThan(0.4);
  expect(pull.pressure).toBeGreaterThan(0.017);
  expect(Math.abs(pull.dc)).toBeLessThan(0.001);
  expect(pull.e).toBeGreaterThan(3 * coast.e);
  expect(pull.t).toBeGreaterThan(3 * coast.t);
});
