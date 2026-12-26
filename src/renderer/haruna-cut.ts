import * as THREE from 'three';
import { cutFirst, cutLast, cutMirror, escarpmentSide } from '../shared/haruna-section';
import { edge } from '../shared/circuit/ribbon';
import type { Track } from '../shared/circuit/track';
import { offset } from './circuit-location';
import type { Disposable } from './mesh-batch';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';
import type { foliageMaps } from './circuit-leaves';
import type { Modules } from './haruna-kit';
import { larch, rim, buried } from './haruna-spur';
import { meadow, bluff, stand } from './haruna-meadow';
import { eastSlope, margin } from './haruna-hills';
import { transform, cutHeight, plantBend, mantle } from './haruna-bank';
import { RoadLayer, attach, weather } from './haruna-mesh';

const steep = false;
const cliff = false;
export const landform = (x: number, z: number, y: number) =>
  buried(x, z, cliff ? bluff(x, z, y) : y);

export function installBend(
  parts: Modules,
  track: Track,
  field: ReturnType<typeof relief>,
  stands: ReturnType<typeof grove>,
  scene: THREE.Scene,
  resources: Disposable[],
  maps: ReturnType<typeof foliageMaps>,
) {
  const { geo: slope, ground } = eastSlope(rim, stands);
  (cliff ? stand : meadow)(field, stands);
  margin(track, stands, steep);
  const rail = new RoadLayer(),
    shell = new RoadLayer(),
    frame = new RoadLayer(),
    strip = new RoadLayer(),
    bark = new RoadLayer(),
    canopy = new RoadLayer();
  for (let i = cutFirst; i < cutLast; i++) {
    for (const side of [-1, 1]) {
      const fit = transform(track, i, side);
      rail.add('Rail', fit);
      if (escarpmentSide(i) !== side) continue;
      shell.add('Drain', fit);
      const a = cutHeight(i),
        b = cutHeight(i + 1);
      shell.add(
        (i * 7) % 13 < 6 ? 'Cut0' : 'Cut1',
        (x, y, z) => fit(x, y * (a + (b - a) * (z / 3)), z),
        0xffffff,
        0.88 + 0.14 * Math.sin(0.7 * i),
      );
    }
  }
  plantBend(track, bark, canopy, steep);
  const p = track.points[cutMirror]!;
  for (const part of ['Frame', 'Reflector'] as const) {
    (part === 'Frame' ? frame : strip).add(part, (x, h, z) => offset(p, edge(p, 4) + x, h, z));
  }
  const stone = weather(false),
    paint = weather(true);
  resources.push(stone, paint);
  const base = { side: THREE.DoubleSide, vertexColors: true };
  const add = (name: string, g: THREE.BufferGeometry, m: THREE.Material, cast = true) =>
    attach(scene, resources, name, g, m, cast);
  add(
    'rail',
    rail.build(parts),
    new THREE.MeshStandardMaterial({ ...base, map: paint, metalness: 0.19, roughness: 0.43 }),
    false,
  );
  add(
    'face',
    shell.build(parts),
    new THREE.MeshStandardMaterial({ ...base, map: stone, roughness: 0.89 }),
  );
  add(
    'frame',
    frame.build(parts),
    new THREE.MeshStandardMaterial({ ...base, roughness: 0.41, metalness: 0.25 }),
  );
  const retro = new THREE.MeshBasicMaterial(base);
  add('film', strip.build(parts), retro, false);
  add('roots', bark.build(parts), new THREE.MeshLambertMaterial({ ...base, map: stone }));
  add(
    'leaves',
    canopy.build(parts),
    new THREE.MeshLambertMaterial({
      ...base,
      map: steep ? maps.spruce : maps.birch,
      alphaTest: 0.29,
    }),
  );
  const bank = mantle(track, field, steep).build();
  bank.setIndex(Array.from({ length: bank.getAttribute('position').count }, (_, i) => i));
  const { houses, lights: lit } = larch(stands, ground);
  add('terrace', houses.build(), new THREE.MeshLambertMaterial(base), false);
  const rooms = new THREE.MeshBasicMaterial(base);
  add('lights', lit.build(), rooms, false);
  function light(night: number) {
    rooms.color.setScalar(0.026 + night * 0.92);
    retro.color.setScalar(0.86 + night * 0.5);
  }
  return { land: [slope, bank], light };
}
