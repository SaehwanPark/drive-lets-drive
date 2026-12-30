import * as THREE from 'three';
import { ring } from '../shared/venue-media.json';
import { edge } from '../shared/circuit/ribbon';
import { SeededRng } from '../shared/math';
import type { Track, Station } from '../shared/circuit/track';
import { offset } from './circuit-location';
import { modules, type Venue } from './venue-kit';
import { RoadLayer } from './haruna-mesh';
import type { Disposable, Point } from './mesh-batch';
import type { Plant } from './circuit-grove';

const parts = [
  'Stay',
  'Cap',
  'Shelter',
  'Rib',
  'Needle',
  'Bole',
  'Leaf',
  'Fringe',
  'Truss',
] as const;
type Piece = (typeof parts)[number];
type Kit = Record<Piece, THREE.BufferGeometry>;
const properties = { side: THREE.DoubleSide, vertexColors: true };
function segment(north: boolean, s: number) {
  return north ? s >= 11632 && s < 12418 : (s >= 3307 && s < 4350) || (s >= 5254 && s < 5912);
}
// Follow the actual contact edge between both stations. Timber and metal sit
// just behind the wall. Only soft grass occupies the outside of the runoff.
export function verge(a: Station, b: Station, sign: number) {
  const r = edge(a, sign * 4),
    s = edge(b, sign * 4);
  return function place(x: number, y: number, z: number): Point {
    const u = offset(a, r + sign * x, y),
      v = offset(b, s + sign * x, y);
    return [
      u[0] + ((v[0] - u[0]) * z) / 3,
      u[1] + ((v[1] - u[1]) * z) / 3,
      u[2] + ((v[2] - u[2]) * z) / 3,
    ];
  };
}
function raceway(
  track: Track,
  kit: Kit,
  scene: THREE.Scene,
  owned: Disposable[],
  replacement?: Venue['rail'],
) {
  const north = track.id === 'north';
  const layer = new RoadLayer<Piece>();
  const rng = new SeededRng(6407);
  for (const [i, p] of track.points.entries()) {
    if (!segment(north, p.s)) continue;
    const q = track.points[i + 1]!;
    for (const sign of [-1, 1]) {
      const at = verge(p, q, sign);
      const finish = rng.range(0.74, 1.13);
      if (!replacement?.(i)) layer.add(north ? 'Stay' : 'Cap', at, 0xffffff, finish);
      const wind = 0.57 + 0.35 * Math.sin(p.s * 0.27 + sign);
      if (rng.next() < wind) {
        const cut = (north ? 0.65 : 1.21) * wind;
        layer.add(
          'Fringe',
          (x, h, z) => at(x - 0.24, h < 0 ? h : h * cut, z),
          north ? 0x93c4aa : 0xffefb7,
        );
      }
    }
  }
  const geo = layer.build(kit);
  const mat = new THREE.MeshStandardMaterial({
    ...properties,
    metalness: north ? 0.23 : 0,
    roughness: north ? 0.54 : 0.85,
  });
  const line = new THREE.Mesh(geo, mat);
  line.name = 'Eifel';
  line.castShadow = line.receiveShadow = true;
  scene.add(line);
  owned.push(geo, mat);
}

type Site = NonNullable<Venue['landscape']>;
function hills(kit: Kit, replacement?: Venue['rail'], historic = false): Site {
  return (track, field, stands, scene, owned, maps) => {
    const north = track.id === 'north';
    const center = track.points[north ? 3757 : 1212]!;
    const rng = new SeededRng(2594);
    const grove: Plant[] = [];
    // Partition the existing stands before the reflection and ground shade
    // passes consume them. Keep the roots and do not widen a tree's envelope.
    for (const kind of ['beech', 'fir', 'spruce', 'birch'] as const) {
      const keep: Plant[] = [];
      for (const t of stands[kind]) {
        const [x, , z] = t.center;
        const d = Math.hypot(x - center.x, z - center.z);
        if (d > 305) {
          keep.push(t);
          continue;
        }
        const band = Math.cos(0.017 * z + x * 0.061) + Math.sin(z * 0.043);
        if (!north && d < 155 && band < 0.89) continue;
        const fill = Math.min(1, (305 - d) / 98);
        const size = t.size[1] * (1 + fill * (north ? 0.19 + 0.13 * band : -0.31));
        const tree: Plant = {
          ...t,
          size: [t.size[0], size, t.size[2]],
          color: north ? (band > 0.3 ? 0x608371 : 0x4b635b) : band > 1 ? 0xc2b06a : 0x99af59,
        };
        if (north && kind !== 'spruce') grove.push(tree);
        else keep.push(tree);
      }
      stands[kind] = keep;
    }
    stands.spruce.push(...grove);
    const groups = new Map<Piece, THREE.Matrix4[]>();
    let replaced = false;
    function plant(name: Piece, at: Point, scale: number, yaw: number) {
      if (replaced) return;
      const instances = groups.get(name) ?? [];
      instances.push(
        new THREE.Matrix4()
          .makeRotationY(yaw)
          .scale(new THREE.Vector3(scale, scale, scale))
          .setPosition(...at),
      );
      groups.set(name, instances);
    }
    for (const [i, p] of track.points.entries()) {
      if (!segment(north, p.s)) continue;
      replaced = replacement?.(i) ?? false;
      for (const sign of [-1, 1]) {
        const wall = edge(p, 4 * sign);
        const ground = (distance: number, radius: number) => {
          const [x, , z] = offset(p, wall + sign * distance, 0);
          const y = field.ground(x, z);
          if (!Number.isFinite(y) || field.closest(x, z).d < radius + 0.62) return;
          return [x, y, z] as const;
        };
        const a = Math.atan2(-p.rz, p.rx);
        if (
          sign === 1 &&
          (north ? i === 3778 || i === 3721 : i === 1190 || i === 1267 || i === 1735)
        ) {
          const base = ground(5.3, 3.41);
          if (base) plant('Shelter', base, 1, a);
        }
        if (!north && Math.sin(0.075 * p.s + sign) > 0.77 && i % 2 === 0) {
          const base = ground(5.12, 1.5);
          if (base) plant('Truss', base, rng.range(0.85, 1.22), a + rng.range(-0.25, 0.25));
        }
        const band = Math.cos(0.043 * p.s + sign) + 0.65 * Math.cos(0.161 * p.s + sign);
        if (i % 2 !== 0 || band < (north ? -0.62 : 0.94)) continue;
        const scale = rng.range(0.76, 1.26);
        const base = ground(rng.range(7.2, 14), 5.84 * scale);
        if (!base) continue;
        const yaw = rng.next() * 6.28;
        if (historic && !replaced && p.s >= 3307 && p.s < 3505) {
          // Low, irregular field trees below the Rassrück climb. Keep
          // the timber rail and the same approved root positions.
          const w = scale * 5.4;
          stands.birch.push({
            center: [base[0], base[1] - 0.18, base[2]],
            size: [w, scale * (7.6 + Math.cos(i)), w],
            yaw,
            color: band > 1.2 ? 0x84925c : 0x6b8457,
          });
          continue;
        }
        for (const k of (north ? ['Rib', 'Needle'] : ['Bole', 'Leaf']) as Piece[])
          plant(k, base, scale, yaw);
      }
    }
    const leaves = new THREE.MeshLambertMaterial({
      ...properties,
      map: north ? maps.spruce : maps.birch,
      alphaTest: 0.32,
    });
    const bark = new THREE.MeshLambertMaterial(properties);
    owned.push(leaves, bark);
    for (const [name, placements] of groups) {
      const geo = kit[name].clone(),
        canopy = name === 'Needle' || name === 'Leaf';
      if (canopy) {
        const uv = geo.getAttribute('uv');
        for (let j = 0; j < uv.count; j++) uv.setY(j, 0.131 + 0.866 * uv.getY(j));
      }
      const o = new THREE.InstancedMesh(geo, canopy ? leaves : bark, placements.length);
      o.name = 'Eifel ' + name;
      o.castShadow = o.receiveShadow = true;
      for (const [i, m] of placements.entries()) o.setMatrixAt(i, m);
      scene.add(o);
      owned.push(o, geo);
    }
  };
}

export async function eifel(track?: Track): Promise<Venue> {
  const file = await modules(ring, parts);
  let next: Venue | undefined;
  if (track?.id === 'north')
    next = await import('./foxhole').then((m) => m.foxhole(track)).catch(() => undefined);
  if (track?.id === 'north')
    next = await import('./nordschleife').then((m) => m.northCourse(track, next)).catch(() => next);
  if (track?.id === 'south')
    next = await import('./muellenbach').then((m) => m.muellenbach(track)).catch(() => undefined);
  if (track?.id === 'south')
    next = await import('./sued').then((m) => m.southCourse(track, next)).catch(() => next);
  const trees = hills(file.pieces, next?.rail, !!next?.southFacilities && !!next.forest);
  return {
    ...next,
    landscape: (...args) => {
      trees(...args);
      next?.landscape?.(...args);
    },
    install: (course, scene, owned, skyline) => {
      raceway(course, file.pieces, scene, owned, next?.rail);
      next?.install(course, scene, owned, skyline);
    },
    dispose: () => {
      next?.dispose();
      file.dispose();
    },
  };
}
