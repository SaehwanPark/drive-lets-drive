import * as THREE from 'three';
import { access, arcCount, arenaAxis } from '../shared/circuit/gp-arena';
import type { Track, Station } from '../shared/circuit/track';
import { pitlane } from '../shared/venue-media.json';
import { modules, type Venue } from './venue-kit';
import { woodland } from './circuit-grove';
import { offset } from './circuit-location';
import type { CircuitReflection } from './circuit-reflection';
import { RoadLayer } from './haruna-mesh';
import { MeshBatch, type Disposable } from './mesh-batch';

const parts = [
  'Turret',
  'DrumGlass',
  'Watch',
  'Suite',
  'Boxes',
  'Strip',
  'Cantilever',
  'Underlight',
  'Bowl',
  'Stair',
  'Banks',
  'Visor',
  'Downlight',
  'Shroud',
  'Cheek',
] as const;
type Piece = (typeof parts)[number];
type Layer = RoadLayer<Piece>;
const fit =
  (p: Station, side = 0, rise = 0) =>
  (x: number, h: number, z: number) =>
    offset(p, x + side, h + rise, z);

export const pitModules = () => modules(pitlane, parts);

export const clearSeats: NonNullable<Venue['landscape']> = (track, _, stands) => {
  // Clear only the occupied footprint after planting, keeping the same
  // deterministic woodland everywhere else.
  const bays = Array.from({ length: arcCount }, (_, i) => arenaAxis(track, i));
  for (const kind of woodland)
    stands[kind] = stands[kind].filter(({ center: [x, , z], size }) => {
      const radius = 0.52 * size[0];
      if (Math.hypot(x - bays[0]!.x, z - bays[0]!.z) > 69 + radius) return true;
      return bays.every((p) => {
        const dx = x - p.x,
          dz = z - p.z;
        const r = dx * p.rx + dz * p.rz;
        return r < 34 - radius || r > 64 + radius || Math.abs(dx * p.rz - dz * p.rx) > 4 + radius;
      });
    });
};

function straight(
  track: Track,
  structure: Layer,
  panes: Layer,
  light: Layer,
  skyline?: CircuitReflection,
) {
  const { points } = track;
  for (let j = -17; j <= 43; j++) {
    const p = points[(points.length + 2 * j) % points.length]!;
    if (j >= -16 && j <= 37) {
      const seat = fit(p, 34.14);
      structure.add('Cantilever', seat);
      light.add('Underlight', seat, 0xffffff, j % 5 ? 0.39 : 0.15);
      skyline?.building(p, 34.39, 15.7, 0, 23.5, 0.42, 6.43);
    }
    if (j === -17 || j === 43) {
      // Level bearing around each drum, independent of road camber.
      const y = 10.49 - 36.47 * p.bank;
      const mount = fit({ ...p, bank: 0, grade: 0 }, -36.47, y);
      structure.add('Turret', mount);
      panes.add('DrumGlass', mount);
      light.add('Watch', mount, 0xffffff, 0.51);
      skyline?.building(p, -36.47, 17.6, 0, 15.91, 14.1, 15.91);
    }
    if (j >= -10 && j <= 21) {
      const above = fit(p, 0, 10.55);
      structure.add('Suite', above);
      panes.add('Boxes', above, (j + 10) % 7 < 3 ? 0xe9f1f4 : 0xffffff);
      if ((j + 10) % 7 < 4) light.add('Strip', above, 0xffffff, 0.42);
      skyline?.building(p, -34.97, 12.34, 0, 12.78, 3.61, 6.43);
    }
  }
}

function arena(track: Track, structure: Layer, light: Layer, skyline?: CircuitReflection) {
  const toe = new MeshBatch();
  for (let j = 0; j < arcCount; j++) {
    const p = arenaAxis(track, j);
    const place = fit(p);
    structure.add('Bowl', place);
    structure.add('Visor', place);
    structure.add(access(j) ? 'Stair' : 'Banks', place);
    if (access(j)) structure.add('Shroud', place);
    light.add('Downlight', place, 0xffffff, j % 3 ? 0.36 : 0.19);
    skyline?.building(p, 53.47, 12.5, 0, 19.2, 13.5, 5.7);
    // A maintenance path and stone shoulder outside the collision wall.
    // Pull the apron in at the up-track end as it approaches the fence.
    const a = arenaAxis(track, j - 0.5),
      b = arenaAxis(track, j + 0.5);
    const width = (k: number) => Math.max(34.5, 41.8 - k * 1.62);
    const strip = (color: number, r: number, h: number, s: number, k: number) => {
      const start = r || width(j),
        end = r || width(j + 1);
      toe.quad(color, offset(a, start, h), offset(b, end, h), offset(b, s, k), offset(a, s, k));
    };
    strip(j % 4 === 1 ? 0xa9967a : 0xb09f84, 0, -0.48, 42.39, 1.48);
    strip(0x938d7e, 42.39, 1.48, 42.51, 1.56);
    strip(0x535456, 42.51, 1.56, 44.53, 1.62);
    strip(0xc4c3b8, 42.67, 1.58, 42.78, 1.58);
    const front = (q: Station, r: number) => offset(q, r, -0.48);
    toe.quad(
      0x776f5e,
      front(a, width(j)),
      front(b, width(j + 1)),
      offset(b, width(j + 1), -5),
      offset(a, width(j), -5),
    );
  }
  for (const j of [-0.5, arcCount - 0.5]) structure.add('Cheek', fit(arenaAxis(track, j)));
  return toe.build();
}

export function installPits(
  track: Track,
  kit: Record<Piece, THREE.BufferGeometry>,
  scene: THREE.Scene,
  resources: Disposable[],
  skyline?: CircuitReflection,
) {
  const structure = new RoadLayer<Piece>(),
    glass = new RoadLayer<Piece>(),
    signs = new RoadLayer<Piece>();
  straight(track, structure, glass, signs, skyline);
  const stone = arena(track, structure, signs, skyline);
  const surface = { vertexColors: true, side: THREE.DoubleSide };
  const metal = new THREE.MeshStandardMaterial({ ...surface, metalness: 0.18, roughness: 0.57 });
  const lite = new THREE.MeshStandardMaterial({ ...surface, metalness: 0.54, roughness: 0.145 });
  const lamp = new THREE.MeshBasicMaterial(surface);
  const aggregate = new THREE.MeshLambertMaterial(surface);
  for (const [name, geo, mat] of [
    ['framing', structure.build(kit), metal],
    ['pit glass', glass.build(kit), lite],
    ['fittings', signs.build(kit), lamp],
    ['service path', stone, aggregate],
  ] as const) {
    const mesh = new THREE.Mesh(geo, mat);
    mesh.name = 'GP ' + name;
    mesh.castShadow = mesh.receiveShadow = mat !== lamp;
    scene.add(mesh);
    resources.push(geo, mat);
  }
}
