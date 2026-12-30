import * as T from 'three';
import type { Canopy } from './haruna-canopy';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import {
  attribute,
  cameraPosition,
  dot,
  materialColor,
  max,
  mix,
  normalWorld,
  output,
  positionWorld,
  smoothstep as ramp,
  texture,
  uniform,
  vec3,
  vec4,
} from 'three/tsl';
import { openingEnd } from './haruna-opening';
import { cutFirst, cutMirror } from '../shared/haruna-section';
import { edge } from '../shared/circuit/ribbon';
import type { Track } from '../shared/circuit/track';
import { smoothstep } from '../shared/math';
import { offset } from './circuit-location';
import type { Disposable } from './mesh-batch';
import { retaining } from './haruna-contours';
import type { Hillside } from './haruna-earth';
import { transform } from './haruna-bank';
import { attach, RoadLayer } from './haruna-mesh';
import { StripMesh } from './haruna-sweep';
import { inset, hasDrain, seatDrain } from './haruna-drain';
import { terminals } from './haruna-terminal';
import { repeat, type WaysideKit } from './haruna-wayside';
import { routeLine } from './haruna-line';
import { weatherBeam } from './haruna-galvanized';
import { mineral } from './haruna-mineral';
import { linePoles, stringLines, type Placement } from './haruna-feeders';

export const roadParts = [
  'Beam',
  'Stanchion',
  'Splice',
  'Stud',
  'StudGlass',
  'Sump',
  'Grate',
  'Cover',
  'Convex',
  'Sleeves',
  'ArrowBack',
  'Arrow',
  'RouteBack',
  'RouteFace',
  'Pole',
] as const;
type Part = (typeof roadParts)[number];
export type RoadKit = Record<Part, T.BufferGeometry>;

export const supported = (i: number, side: number) =>
  !inset(i, side) && ((i >= 1940 && i < 1998) || retaining(i + 0.5, side) < 1.1);

export function fitSteel(
  kit: RoadKit,
  path: WaysideKit,
  track: Track,
  hill: Hillside,
  scene: T.Scene,
  resources: Disposable[],
  canopy?: Canopy,
) {
  const bedding = new StripMesh();
  const steel = new RoadLayer<Part>(),
    post = new RoadLayer<Part>(),
    grate = new RoadLayer<Part>();
  const film = new RoadLayer<Part>(),
    stone = new RoadLayer<Part>();
  const poles = linePoles(track, hill, true);

  const lamp = (i: number, side: number): Placement => {
    const p = track.points[i]!;
    return (x, h, z) => offset(p, edge(p, 4 * side) + x * side, h + p.grade * side * z, -side * z);
  };
  for (const side of [-1, 1]) {
    for (let i = cutFirst; i < openingEnd; i++) {
      const along = transform(track, i, side);
      const damp = 0.94 + 0.09 * Math.sin(i * 1.913) + 0.05 * Math.sin(i * 0.221 + side);
      const running = supported(i, side);
      if (running) steel.add('Beam', along, 0xffffff, damp, i);
      const end = i === openingEnd - 1;
      if (running || i % 5 === 3 || (i > cutFirst && supported(i - 1, side))) {
        const at = lamp(i, side);
        post.add('Stanchion', at, 0xffffff, damp);
        if (i % 2 === 0 && running) steel.add('Splice', along, 0xffffff, damp, i);
        if (end) post.add('Stanchion', lamp(openingEnd, side));
      }
      if (i % 5 === 3) {
        const at = lamp(i, side);
        post.add('Stud', at);
        film.add('StudGlass', at);
      }
      if (hasDrain(i, side)) {
        seatDrain(bedding, along, i, side);
        const flush: Placement = (x, h, z) => along(x, h * 0.56, z);
        stone.add('Sump', flush, 0xffffff, damp, i);
        if (i % 4 === 1 || i % 12 === 6) grate.add('Grate', flush, 0xffffff, 1, i);
        else stone.add('Cover', flush, 0xffffff, damp, i);
      }
    }
  }
  // The pane is seated separately in haruna-convex at this same station.
  const mirror = lamp(cutMirror, 1);
  post.add('Convex', mirror);
  film.add('Sleeves', mirror);
  for (const delta of [-7, -4, 4, 7]) {
    const at = lamp(cutMirror + delta, 1);
    const aim: Placement = (u, v, w) => at(u, v, -Math.sign(delta) * w);
    post.add('ArrowBack', aim);
    film.add('Arrow', aim);
  }
  const shield = lamp(1953, 1);
  post.add('RouteBack', shield);
  film.add('RouteFace', shield);

  const base = { vertexColors: true, side: T.DoubleSide };
  const enamel = mineral(resources, 'paint'),
    face = mineral(resources, 'face');
  const grit = mineral(resources, 'grit');
  const rail = weatherBeam();
  resources.push(rail.paint, rail.response);
  const coating = new MeshStandardNodeMaterial({
    ...base,
    map: rail.paint,
    metalness: 0.13,
    roughness: 0.43,
  });
  const standard = (opts: T.MeshStandardMaterialParameters) =>
    canopy?.surface(opts) ?? new T.MeshStandardMaterial(opts);
  const zinc = standard({
    ...base,
    map: enamel,
    metalness: 0.32,
    roughness: 0.51,
  });
  const cast = standard({
    ...base,
    roughness: 0.9,
    map: grit,
    bumpMap: grit,
    bumpScale: 0.002,
  });
  const { anchor, ferrule } = terminals(track);
  attach(scene, resources, 'end anchor', anchor, cast.clone());
  attach(scene, resources, 'end ferrule', ferrule, zinc.clone());
  const poleGroup = repeat(scene, resources);
  for (const { at, local } of poles) {
    if (local) stone.add('Pole', at);
    else poleGroup.place('power', kit.Pole, cast, at);
  }
  poleGroup.finish();
  const lines = new T.MeshLambertMaterial(base);
  const retro = new MeshStandardNodeMaterial({ ...base, roughness: 0.33 });
  const fixtures = new MeshStandardNodeMaterial({
    ...base,
    map: enamel,
    metalness: 0.19,
    roughness: 0.52,
  });
  const { illuminate, power, rolled } = sheeting(retro, canopy);
  if (canopy) {
    // Reflect from upward faces of the rough concrete and brighter
    // galvanised bars. The sides of the lip and vertical poles stay dark.
    const top = ramp(0.45, 0.94, normalWorld.y);
    if (cast instanceof MeshStandardNodeMaterial)
      cast.emissiveNode = materialColor.rgb.mul(canopy.roadReturn(top.mul(0.44)));
    if (zinc instanceof MeshStandardNodeMaterial)
      zinc.emissiveNode = materialColor.rgb.mul(canopy.roadReturn(top.mul(0.71)));
  }
  canopy?.shade(coating);
  canopy?.shade(fixtures);
  // Posts retain the original highlight roll-off. Only the folded
  // sheet has press-height UVs. Fade its response with the dipped pair.
  fixtures.outputNode = rolled;
  const finish = texture(rail.response);
  coating.roughnessNode = mix(0.43, finish.r, power);
  const gain = mix(1, finish.g.mul(1.2), power);
  coating.outputNode = vec4(rolled.rgb.mul(gain), rolled.a);
  routeLine(track, kit, path, scene, resources, coating, fixtures, retro, lines);
  attach(scene, resources, 'rolled steel', steel.build(kit), coating);
  attach(scene, resources, 'fixtures', post.build(kit), fixtures);
  attach(scene, resources, 'drain foundation', bedding.geometry(), cast.clone());
  attach(scene, resources, 'conduits', stone.build(kit), cast);
  attach(scene, resources, 'inlets', grate.build(kit), zinc);
  attach(scene, resources, 'reflectors', film.build(kit), retro);
  attach(scene, resources, 'wire', stringLines(poles), lines);
  const light = (night: number) => {
    retro.emissive.setRGB(0.012, 0.011, 0.009).multiplyScalar(smoothstep(0.05, 0.97, night));
  };
  return { light, face, poles, grit, illuminate, power };
}

// Only the observer close to the projector sees the intense return from
// a glass bead. At the top of a bend much less of the stray light reaches
// a tall shield than a low amber stud. Follow the dipped lights and the
// car's attitude, including in a mirror or reflected by a panel.
function sheeting(film: MeshStandardNodeMaterial, canopy?: Canopy) {
  const lamp = uniform(new T.Vector3()),
    index = uniform(new T.Vector3());
  const up = uniform(new T.Vector3()),
    power = uniform(0);
  const path = positionWorld.sub(lamp);
  const ray = path.normalize();
  const viewer = positionWorld.sub(cameraPosition).normalize();
  const eye = ramp(0.945, 0.9997, dot(viewer, ray));
  const beam = ramp(0.741, 0.985, dot(index, ray));
  const toe = ramp(-0.043, 0.166, dot(ray, up)).oneMinus();
  const falloff = ramp(19, 97, path.length()).oneMinus();
  const tint = attribute('color', 'vec3').mul(vec3(1, 0.876, 0.664));
  const gain = beam.mul(toe).mul(eye).mul(falloff).mul(power).mul(2.36);
  film.emissiveNode = tint.mul(gain).add(uniform(film.emissive));
  // Folded, weathered enamel diffuses the hot centre of the beam.
  // Retain the upper and lower ridge when they are both lit at once.
  const peak = max(output.r, max(output.g, output.b));
  const roll = peak.mul(power).mul(0.763).add(1);
  const rolled = vec4(output.rgb.div(roll), output.a);
  function illuminate(point: T.Vector3, axis: T.Quaternion, value: number) {
    canopy?.dipped(point, axis, value);
    lamp.value.copy(point);
    index.value.set(0, 0, -1).applyQuaternion(axis);
    up.value.set(0, 1, 0).applyQuaternion(axis);
    power.value = value;
  }
  return { illuminate, power, rolled };
}
