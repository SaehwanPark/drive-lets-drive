import { readFileSync } from 'node:fs';
import { Box3, Vector3, Raycaster } from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { expect, it } from 'vitest';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { M64 } from '../src/audio/motor/m64';
import { setPointer } from '../src/renderer/cabin-dials';
import { passengerDoor } from '../src/renderer/passenger-door';
import { weissachDriver, weissachSpoiler } from '../src/renderer/weissach-driver';
import { streetEngines } from '../src/shared/street-engines';
import { modelFor } from '../src/shared/vehicle-media';

const bytes = Uint8Array.from(readFileSync('public/' + modelFor('rr_classic')!.shell.path));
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
const motion = weissachDriver(p('Cabin'), p('Handwheel'));
const v = {
  engineRpm: 4300,
  gear: 2,
  simTimeSec: 0,
  speedKmh: 81,
  steeringAngleRad: 0,
  yawRateRadS: 0,
  handbrakeActive: false,
  brakingLightsOn: false,
  engineLoad: 0.79,
};

it('keeps Cup wheels within the old tyres and carries calipers on opposite sides of the axles', () => {
  expect(p('Coupe').userData.build).toBe('weissach-1992');
  expect(pos('Cabin').distanceTo(pos('DriverEye'))).toBeLessThan(0.00001);
  for (const s of ['L', 'R']) {
    for (const axle of ['F', 'R']) {
      const id = axle + s;
      const tire = box('Tyre_' + id);
      expect(tire.max.x - tire.min.x).toBeCloseTo(0.21, 4);
      expect(tire.max.y - tire.min.y).toBeCloseTo(0.66, 4);
      expect(tire.containsBox(box('Cup' + id))).toBe(true);
      for (let i = 0; i < 5; i++) expect(tire.containsBox(box('Nut' + i + id))).toBe(true);
      const disc = box('Drill02' + id);
      expect(disc.max.y - disc.min.y).toBeCloseTo(axle === 'F' ? 0.322 : 0.299, 2);
      expect(p('Bridge' + id).parent).toBe(p('Steer_' + id));
      expect(
        (centre('Bridge' + id).z - centre('Tyre_' + id).z) * (axle === 'F' ? -1 : 1),
      ).toBeGreaterThan(0.14);
    }
  }
});

it('swings the crank, locking wheel and red loop with the passenger door, leaving the quarter pane in place', () => {
  const door = passengerDoor(scene)!;
  const pull = door.handle.clone(),
    q = centre('QuarterR'),
    seat = centre('ShoulderRASkin0');
  const keys = ['WindowCrankR', 'LockGripR', 'ReleaseR', 'DoorCardR', 'MirrorGlassR'];
  const old = keys.map(centre);
  try {
    door.swing(1.08);
    expect(door.handle.x - pull.x).toBeGreaterThan(0.786);
    for (const [i, id] of keys.entries())
      expect(centre(id).distanceTo(old[i]!)).toBeGreaterThan(0.152);
    expect(centre('QuarterR').distanceTo(q)).toBeLessThan(0.00001);
    expect(centre('ShoulderRASkin0').distanceTo(seat)).toBeLessThan(0.00001);
  } finally {
    door.swing(0);
  }
  expect(door.handle.distanceTo(pull)).toBeLessThan(0.00001);
});

it('raises the complete louvred surround above 80, holds it down to 15 and closes on rewind', () => {
  const f = p('Tailplane'),
    lift = weissachSpoiler(f),
    zero = pos('Tailplane'),
    base = centre('PlenumWell');
  const run = (speedKmh: number, simTimeSec: number, dt = 1.2) =>
    lift({ speedKmh, simTimeSec }, dt);
  run(80, 0);
  expect(f.rotation.x).toBeCloseTo(0);
  run(81, 1, 0.334);
  const partial = f.position.y;
  expect(partial).toBeGreaterThan(0);
  expect(partial).toBeLessThan(0.128);
  run(92, 1);
  expect(f.position.y).toBe(partial);
  run(94, 2);
  for (const key of ['IntakeLip', 'Slat0', 'Slat13', 'SlidingLinkL1', 'Pleats', 'GaiterR'])
    expect(f.getObjectByName(key)).toBeDefined();
  expect(pos('Tailplane').y - zero.y).toBeCloseTo(0.128 * Math.cos(0.542), 5);
  expect(pos('Tailplane').z - zero.z).toBeCloseTo(0.128 * Math.sin(0.542), 5);
  expect(centre('PlenumWell').distanceTo(base)).toBeLessThan(0.00001);
  run(15, 3);
  expect(f.rotation.x).toBeCloseTo(-0.307, 5);
  run(14, 4);
  expect(pos('Tailplane').distanceTo(zero)).toBeLessThan(0.00001);
  run(96, 5);
  run(60, 0);
  expect(f.position.y).toBeCloseTo(0);
  lift();
});

it('reads four thousand and 160 at noon, stopping the pointers at the physical scale limits', () => {
  for (const [key, top, limit, mid, end] of [
    ['EngineSpeed', 9000, 8000, 4000, -45],
    ['RoadSpeed', 320, 300, 160, -36],
  ] as const) {
    const dial = p(key);
    for (const [value, angle] of [
      [mid, 90],
      [limit, end],
      [top, end],
    ] as const) {
      setPointer(dial, value / top);
      expect(dial.rotation.z).toBeCloseTo((angle * Math.PI) / 180, 6);
    }
    setPointer(dial, 0);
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
    ['RoadWell', 124, 5, 39.6, 16.4],
    ['EngagedWell', 0, -1, 14, 23],
    ['EngineWell', 124, 32, 43.7, 16],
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

it('keeps 104 mm of throw in the three forward lanes and selects reverse beyond first', () => {
  const clutch = p('ClutchPedal'),
    rest = clutch.rotation.x;
  const at = (gear: number, time: number) => motion(false, { ...v, gear, simTimeSec: time });
  const gate = (gear: number) => {
    motion(false);
    at(gear, 0);
    return pos('Knob');
  };
  const neutral = gate(0);
  expect(neutral.x).toBeCloseTo(-0.01, 5);
  for (const gear of [1, 3, 5]) {
    const front = gate(gear),
      back = gate(gear + 1);
    expect(front.z - neutral.z).toBeCloseTo(-0.052, 5);
    expect(back.z - neutral.z).toBeCloseTo(0.052, 5);
    expect(front.x).toBeCloseTo(back.x, 5);
  }
  let touch = 0;
  for (let i = 1; i < 83; i++) {
    at(-1, i * 0.01);
    if (i === 25) {
      expect(pos('Knob').z).toBeCloseTo(neutral.z, 5);
      expect(clutch.rotation.x).toBeLessThan(rest - 0.21);
    }
    if (pos('Knob').distanceTo(pos('GripR')) < 0.003) touch++;
    arms();
  }
  expect(touch).toBeGreaterThan(16);
  expect(pos('Knob').x).toBeLessThan(neutral.x - 0.05);
  expect(pos('Knob').z).toBeCloseTo(neutral.z - 0.052, 5);
  expect(clutch.rotation.x).toBe(rest);
  motion(false);
});

it('retains one glove on the rim and the cuff joints through full lock', () => {
  motion(false);
  for (let i = -45; i <= 45; i++) {
    const steeringAngleRad = ((i / 45) * 35 * Math.PI) / 180;
    motion(true, { ...v, steeringAngleRad, simTimeSec: (i + 45) / 60 });
    expect(p('Handwheel').rotation.z).toBeCloseTo(steeringAngleRad * 13.6, 6);
    const gaps = ['GripL', 'GripR'].map((k) => pos(k).distanceTo(pos('Handwheel')));
    expect(Math.min(...gaps)).toBeCloseTo(0.186, 5);
    arms();
  }
  motion(false);
});

it('advances the two-handed clock only in simulation time and rocks the pedals about floor hinges', () => {
  const gas = p('AcceleratorPedal'),
    foot = p('ServicePedal');
  const footAt = pos('ServicePedal'),
    idle = gas.rotation.x;
  motion(true, { ...v, simTimeSec: 300, handbrakeActive: true });
  expect(p('Hip').visible).toBe(false);
  expect(p('Minute').rotation.z).toBeCloseTo(0);
  expect(p('Hour').rotation.z).toBeCloseTo(2 * Math.PI * (0.25 - 555 / 720));
  expect(p('ParkWarning').visible).toBe(true);
  expect(gas.rotation.x).toBeLessThan(idle);
  motion(false, { ...v, simTimeSec: 300.05, brakingLightsOn: true });
  expect(p('Hip').visible).toBe(true);
  expect(p('ParkWarning').visible).toBe(false);
  expect(foot.rotation.x).toBeLessThan(-0.29);
  expect(footAt.distanceTo(pos('ServicePedal'))).toBeLessThan(0.00001);
  motion(false);
});

it('places the exhaust on the single angled right lip and the block between the rear heads', () => {
  const spec = streetEngines.rr_classic;
  const a = new EngineAnchors(spec);
  expect(a.block).toBeCloseTo(centre('LowerCase').z, 5);
  expect(a.outletX).toBeCloseTo(centre('RolledTip').x, 5);
  expect(a.outlet).toBeCloseTo(centre('RolledTip').z, 2);
  expect(box('RolledTip').max.z).toBeLessThan(2.16);
  a.locate('chase', spec, 0);
  expect(a.z).toBeCloseTo(a.block - pos('Camera_Chase').z, 5);
  expect(a.endZ).toBeCloseTo(2.015 - pos('Camera_Chase').z, 5);
  a.locate('cockpit', spec, 0);
  expect(a.endX).toBeCloseTo(0.603 - pos('DriverEye').x, 5);
  expect(a.z).toBeCloseTo(a.block - pos('DriverEye').z, 5);
});

it('retains the blower under lift and separates heat-exchanger arrival from the three firings per revolution', () => {
  const rate = 48000;
  function read(rpm: number, load: number) {
    const engine = new M64(rate);
    let ac = 0,
      dc = 0,
      pc = 0,
      ps = 0,
      b = 0,
      t = 0,
      peak = 0,
      fc = 0,
      fs = 0;
    for (let i = 0; i < rate; i++) {
      engine.sample(rpm, load);
      if (i < rate / 2) continue;
      const a = (2 * Math.PI * i * rpm) / (60 * rate);
      const e = engine.engine,
        s = engine.exhaust;
      b += e * e;
      t += s * s;
      ac += e * s;
      dc += s;
      pc += s * Math.cos(3 * a);
      ps += s * Math.sin(3 * a);
      fc += e * Math.cos(12 * 1.6 * a);
      fs += e * Math.sin(12 * 1.6 * a);
      peak = Math.max(peak, Math.abs(e), Math.abs(s));
    }
    return {
      b,
      t,
      peak,
      correlation: ac / Math.sqrt(b * t),
      dc: (dc * 2) / rate,
      fan: (Math.hypot(fc, fs) * 4) / rate,
      fire: (Math.hypot(pc, ps) * 4) / rate,
    };
  }
  const pull = read(3600, 0.92),
    coast = read(3600, 0),
    fast = read(6400, 0.9);
  expect(pull.fire).toBeGreaterThan(0.035);
  expect(fast.fire).toBeGreaterThan(0.04);
  expect(Math.abs(pull.correlation)).toBeLessThan(0.81);
  expect(coast.fan).toBeGreaterThan(0.007);
  expect(pull.b).toBeGreaterThan(3 * coast.b);
  expect(pull.t).toBeGreaterThan(3 * coast.t);
  expect(fast.peak).toBeLessThan(0.33);
  expect(Math.abs(fast.dc)).toBeLessThan(0.001);
});
