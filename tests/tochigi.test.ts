import { readFileSync } from 'node:fs';
import { Box3, type Mesh, Raycaster, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { expect, it } from 'vitest';
import { tochigiDriver } from '../src/renderer/tochigi-driver';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { mountainPreset } from '../src/shared/mountain-cars';
import { lampLift } from '../src/renderer/lamp-lift';

const source = Uint8Array.from(readFileSync('public/av/cars/nsx.glb'));
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(source.buffer, '');
const node = (name: string) => scene.getObjectByName(name)!;
const p = (name: string) => node(name).getWorldPosition(new Vector3());
const live = tochigiDriver(node('Cabin'), node('Handwheel'));
const sample = {
  simTimeSec: 0,
  gear: 2,
  speedKmh: 88,
  engineRpm: 4800,
  engineLoad: 1,
  steeringAngleRad: 0,
  brakingLightsOn: false,
  yawRateRadS: 0,
};

it('uses the NA1 eye, paired cassette hinges and two symmetrically rolled tips', () => {
  expect(node('Coupe').userData.build).toBe('tochigi-1990');
  expect(p('Camera_Eye').distanceTo(p('DriverEye'))).toBeLessThan(1e-6);
  expect(p('Handwheel').sub(p('DriverEye')).z).toBeCloseTo(-0.433, 5);
  expect(node('RoadSpeed').userData.limitFraction).toBeCloseTo(180 / 320);
  expect(p('EngineSpeed').x).toBeLessThan(p('RoadSpeed').x);
  const move = lampLift(node('Body'), true)!;
  move(false, 0);
  const rise = ['L', 'R'].map((k) => p('Head_' + k).y);
  move(true, 0.38);
  const spec = mountainPreset('nsx').mountain!;
  const audio = new EngineAnchors(spec);
  audio.locate('chase', spec, 0);
  for (const [i, k] of ['L', 'R'].entries()) {
    expect(p('Head_' + k).y - rise[i]!).toBeGreaterThan(0.07);
    expect(node('Lift_' + k).rotation.x).toBeCloseTo(0.351);
    const outlet = new Box3().setFromObject(node('Rolled' + k), true);
    expect(outlet.getCenter(new Vector3()).x).toBeCloseTo((i === 0 ? -1 : 1) * 0.611, 4);
    expect(outlet.max.z - 0.016 - p('Camera_Chase').z).toBeCloseTo(audio.endZ, 4);
  }
  expect(audio.endX).toBe(0);
  move(false, 0.38);
  expect(p('Head_L').y).toBeCloseTo(rise[0]!, 6);
});

it('presents the reflective face of all three mirrors to the eye with the stalk behind the glass', () => {
  const eye = p('DriverEye');
  for (const label of ['MirrorL', 'MirrorR', 'MirrorCentre']) {
    const pane = node(label) as Mesh;
    const geometry = pane.geometry;
    const positions = geometry.getAttribute('position');
    const normals = geometry.getAttribute('normal');
    pane.updateWorldMatrix(true, false);
    let facing = 1;
    for (let i = 0; i < positions.count; i++) {
      const vertex = new Vector3().fromBufferAttribute(positions, i).applyMatrix4(pane.matrixWorld);
      const normal = new Vector3()
        .fromBufferAttribute(normals, i)
        .transformDirection(pane.matrixWorld);
      facing = Math.min(facing, normal.dot(eye.clone().sub(vertex).normalize()));
    }
    expect(facing).toBeGreaterThan(0.55);
  }
  const mirror = node('MirrorCentre');
  const centre = new Box3().setFromObject(mirror).getCenter(new Vector3());
  const sight = new Raycaster(eye, centre.sub(eye).normalize());
  expect(sight.intersectObjects([mirror, node('MirrorSupport')])[0]?.object).toBe(mirror);
});

function gap(s: string) {
  return Math.max(
    ...[
      ['Upper', 'Lower'],
      ['Lower', 'Cuff'],
    ].map(([joint, tip]) => {
      const link = node(joint! + s);
      return link.localToWorld(new Vector3(0, 0, link.userData.span)).distanceTo(p(tip! + s));
    }),
  );
}

it('keeps the left palm on the ball from second through neutral to third', () => {
  live(false);
  let gapMax = 0;
  for (let i = 0; i <= 204; i++) {
    const v = {
      ...sample,
      simTimeSec: i / 120,
      engineRpm: i < 140 ? 4800 + 20 * i : 5460,
      gear: i < 140 ? 2 : 3,
    };
    live.observeShift(v);
    live(true, v);
    gapMax = Math.max(gapMax, gap('L'), gap('R'));
    if (i < 140) expect(node('Selector').rotation.x).toBeCloseTo(0.412, 5);
    if (i >= 140 && i <= 155) expect(p('GripL').distanceTo(p('Knob'))).toBeLessThan(0.00001);
    if (i === 147) expect(Math.abs(node('Selector').rotation.x)).toBeLessThan(0.00001);
    expect(p('GripR').distanceTo(p('Handwheel'))).toBeCloseTo(0.173, 5);
  }
  expect(gapMax).toBeLessThan(0.00002);
  expect(node('Selector').rotation.z).toBeCloseTo(0);
  expect(node('Selector').rotation.x).toBeCloseTo(-0.412);
  expect(node('Hip').visible).toBe(false);
  expect(p('GripL').distanceTo(p('Handwheel'))).toBeCloseTo(0.173, 5);
});

it('covers both locks with a planted hand and recovers without a stale transfer', () => {
  let gapMax = 0;
  for (let i = -72; i <= 72; i++) {
    const steeringAngleRad = ((i / 72) * Math.PI * 35) / 180;
    live(false, { ...sample, simTimeSec: 3 + i / 120, steeringAngleRad });
    gapMax = Math.max(gapMax, gap('L'), gap('R'));
    expect(node('Handwheel').rotation.z).toBeCloseTo(steeringAngleRad * 12.1);
    const err = ['L', 'R'].map((side) =>
      Math.abs(p('Handwheel').distanceTo(p('Grip' + side)) - 0.173),
    );
    expect(Math.min(...err)).toBeLessThan(0.00002);
  }
  expect(gapMax).toBeLessThan(0.00002);
  expect(node('Hip').visible).toBe(true);
  live(false, { ...sample, gear: 1 });
  expect(node('Selector').rotation.x).toBeCloseTo(-0.412);
  expect(node('Selector').rotation.z).toBeCloseTo(0.313);
  live(false);
  expect(node('Pilot').visible).toBe(false);
});
