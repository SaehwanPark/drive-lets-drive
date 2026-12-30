import * as THREE from 'three';
import { access, arcCount, arenaAxis } from '../shared/circuit/gp-arena';
import type { Track, Station } from '../shared/circuit/track';
import { pitlane } from '../shared/venue-media.json';
import { modules } from './venue-kit';
import { woodland, type grove } from './circuit-grove';
import { offset } from './circuit-location';
import type { CircuitReflection } from './circuit-reflection';
import { RoadLayer } from './haruna-mesh';
import { shoulder, raked } from './gp-shoulder';
import type { Disposable } from './mesh-batch';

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

// Share the cantilever frame with the outward-facing concourse on the
// Schikane skyline. Its origin is the support line in pitlane.py.
export const canopyFrame = (p: Station, j: number) =>
  j >= -16 && j <= 37 ? fit(p, 34.14) : undefined;

export const pitModules = () => modules(pitlane, parts);

export const clearSeats = (track: Track, stands: ReturnType<typeof grove>) => {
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
    const seat = canopyFrame(p, j);
    if (seat) {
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
  for (let j = 0; j < arcCount; j++) {
    const p = arenaAxis(track, j);
    const place = fit(p);
    structure.add('Bowl', place);
    structure.add('Visor', place);
    structure.add(access(j) ? 'Stair' : 'Banks', place);
    if (access(j)) structure.add('Shroud', place);
    light.add('Downlight', place, 0xffffff, j % 3 ? 0.36 : 0.19);
    skyline?.building(p, 53.47, 12.5, 0, 19.2, 13.5, 5.7);
  }
  for (const j of [-0.5, arcCount - 0.5]) structure.add('Cheek', fit(arenaAxis(track, j)));
  return shoulder(track);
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
  const gravel = raked();
  resources.push(gravel);
  const aggregate = new THREE.MeshLambertMaterial({ ...surface, map: gravel });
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
