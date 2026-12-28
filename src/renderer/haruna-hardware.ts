import * as T from 'three';
import { cutFirst, cutLast, cutMirror } from '../shared/haruna-section';
import { edge } from '../shared/circuit/ribbon';
import type { Track } from '../shared/circuit/track';
import { smoothstep } from '../shared/math';
import { offset } from './circuit-location';
import type { Disposable } from './mesh-batch';
import { retaining } from './haruna-contours';
import type { Hillside } from './haruna-earth';
import { transform } from './haruna-bank';
import { attach, RoadLayer } from './haruna-mesh';
import { terminals } from './haruna-terminal';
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

export const inset = (i: number, side: number) => side < 0 && i >= 1968 && i < 1997;
export const supported = (i: number, side: number) =>
  !inset(i, side) && ((i >= 1940 && i < 1998) || retaining(i + 0.5, side) < 1.1);

export function fitSteel(
  kit: RoadKit,
  track: Track,
  hill: Hillside,
  scene: T.Scene,
  resources: Disposable[],
) {
  const steel = new RoadLayer<Part>(),
    post = new RoadLayer<Part>(),
    grate = new RoadLayer<Part>();
  const film = new RoadLayer<Part>(),
    stone = new RoadLayer<Part>();
  const poles = linePoles(track, hill);
  for (const { at } of poles) stone.add('Pole', at);

  const lamp = (i: number, side: number): Placement => {
    const p = track.points[i]!;
    return (x, h, z) => offset(p, edge(p, 4 * side) + x * side, h + p.grade * side * z, -side * z);
  };
  for (const side of [-1, 1]) {
    for (let i = cutFirst; i < cutLast; i++) {
      const along = transform(track, i, side);
      const damp = 0.94 + 0.09 * Math.sin(i * 1.913) + 0.05 * Math.sin(i * 0.221 + side);
      const running = supported(i, side);
      if (running) steel.add('Beam', along, 0xffffff, damp, i);
      const end = i === cutLast - 1;
      if (running || i % 5 === 3 || (i > cutFirst && supported(i - 1, side))) {
        const at = lamp(i, side);
        post.add('Stanchion', at, 0xffffff, damp);
        if (i % 2 === 0 && running) steel.add('Splice', along, 0xffffff, damp, i);
        if (end) post.add('Stanchion', lamp(cutLast, side));
      }
      if (i % 5 === 3) {
        const at = lamp(i, side);
        post.add('Stud', at);
        film.add('StudGlass', at);
      }
      if (retaining(i + 0.5, side) > 0.13 || inset(i, side)) {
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
  resources.push(rail);
  const coating = new T.MeshStandardMaterial({
    ...base,
    map: rail,
    metalness: 0.13,
    roughness: 0.43,
  });
  const zinc = new T.MeshStandardMaterial({
    ...base,
    map: enamel,
    metalness: 0.32,
    roughness: 0.51,
  });
  const cast = new T.MeshStandardMaterial({
    ...base,
    roughness: 0.9,
    map: grit,
    bumpMap: grit,
    bumpScale: 0.002,
  });
  const { anchor, ferrule } = terminals(track);
  attach(scene, resources, 'end anchor', anchor, cast.clone());
  attach(scene, resources, 'end ferrule', ferrule, zinc.clone());
  const lines = new T.MeshLambertMaterial(base);
  const retro = new T.MeshStandardMaterial({ ...base, roughness: 0.33 });
  attach(scene, resources, 'rolled steel', steel.build(kit), coating);
  attach(
    scene,
    resources,
    'fixtures',
    post.build(kit),
    new T.MeshStandardMaterial({ ...base, map: enamel, metalness: 0.19, roughness: 0.52 }),
  );
  attach(scene, resources, 'conduits', stone.build(kit), cast);
  attach(scene, resources, 'inlets', grate.build(kit), zinc);
  attach(scene, resources, 'reflectors', film.build(kit), retro);
  attach(scene, resources, 'wire', stringLines(poles), lines);
  const light = (night: number) => {
    retro.emissive.setRGB(0.012, 0.011, 0.009).multiplyScalar(smoothstep(0.05, 0.97, night));
  };
  return { light, face, poles, grit };
}
