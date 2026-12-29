import * as THREE from 'three';
import { clamp01 } from '../shared/math';
import { beyondBend, openingEnd } from './haruna-opening';
import { faces } from '../shared/haruna-districts';
import type { Track } from '../shared/circuit/track';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';
import type { foliageMaps } from './circuit-leaves';
import type { Disposable } from './mesh-batch';
import { StripMesh } from './haruna-sweep';
import { RoadLayer, weather, attach } from './haruna-mesh';
import { azaleas, rain, footing } from './haruna-garden';
import { transform } from './haruna-bank';
import { clusters, peaks, footpath, roadside } from './haruna-planting';

export const landscapeNames = [
  'Summit',
  'Crag0',
  'Crag1',
  'Grass0',
  'Grass1',
  'Bole0',
  'Bole1',
  'Spray0',
  'Spray1',
  'Inn0',
  'Inn1',
  'Room0',
  'Room1',
] as const;
export type RidgePart = (typeof landscapeNames)[number];
type Pieces = Record<RidgePart, THREE.BufferGeometry>;

// Both ends share the same taper and the exact surveyed station. The rock
// behind the steel mesh joins the soil and casts a continuous shadow.
export function slopes(track: Track, parts: Pieces, surveyed = false) {
  const layer = new RoadLayer<RidgePart>();
  for (const [a, b, side] of faces) {
    // The next hairpin doubles back below this shoulder. Its old
    // triangular rock shell had no backfill on the descending side.
    if (surveyed && (beyondBend(track, a) || a === openingEnd)) continue;
    function height(i: number) {
      return (
        0.041 +
        clamp01(Math.min(i - a, b - i) / 5) *
          (0.86 + 0.126 * Math.cos(i * 0.172) + 0.084 * Math.sin(i * 0.71) + 0.054 * Math.cos(a))
      );
    }
    for (let i = a; i < b; i++) {
      const fit = transform(track, i, side);
      const u = height(i),
        v = height(i + 1);
      layer.add(
        (i * 31) % 17 < 8 ? 'Crag0' : 'Crag1',
        (x, y, z) => fit(x, y * (u + ((v - u) * z) / 3), z),
        0xffffff,
        0.94 + 0.096 * Math.sin(i * 0.34),
      );
    }
  }
  return layer.build(parts);
}

export function installRidge(
  parts: Pieces,
  track: Track,
  field: ReturnType<typeof relief>,
  stands: ReturnType<typeof grove>,
  scene: THREE.Scene,
  resources: Disposable[],
  maps: ReturnType<typeof foliageMaps>,
  surveyed = false,
) {
  const { groups, place } = clusters();
  if (!surveyed) peaks(track, place);
  const sites = footpath(track, field, place);
  const granite = new StripMesh();
  if (!surveyed) roadside(track, field, stands, place, sites);
  const base = { side: THREE.DoubleSide, vertexColors: true };
  const mineral = weather(false, surveyed ? 0.31 : 1);
  const stone = new THREE.MeshLambertMaterial({ ...base, map: mineral });
  const lit = new THREE.MeshLambertMaterial(base);
  const facade = new THREE.MeshStandardMaterial({
    ...base,
    map: mineral,
    bumpMap: mineral,
    bumpScale: 0.008,
    roughness: 0.76,
  });
  resources.push(facade);
  const leaves = new THREE.MeshLambertMaterial({ ...base, map: maps.birch, alphaTest: 0.29 });
  const lantern = new THREE.MeshBasicMaterial(base);
  if (!surveyed) {
    const bank = new THREE.Mesh(slopes(track, parts), stone);
    bank.castShadow = bank.receiveShadow = true;
    bank.name = 'Haruna landscape slope';
    scene.add(bank);
    resources.push(bank.geometry);
  }
  resources.push(mineral, lit, leaves, lantern);
  if (!surveyed) resources.push(stone);
  for (const [name, cells] of groups) {
    const geo = parts[name].clone();
    const inn = surveyed && name.startsWith('Inn');
    if (inn) rain(geo);
    const canopy = name.startsWith('Spray'),
      window = name.startsWith('Room');
    if (canopy) {
      const uv = geo.getAttribute('uv');
      for (let i = 0; i < uv.count; i++) uv.setY(i, 0.131 + 0.866 * uv.getY(i));
    }
    resources.push(geo);
    for (const batch of cells.values()) {
      const mesh = new THREE.InstancedMesh(
        geo,
        canopy ? leaves : window ? lantern : inn ? facade : lit,
        batch.length,
      );
      mesh.name = 'Haruna landscape ' + name;
      mesh.castShadow = !window;
      mesh.receiveShadow = !window;
      for (const [i, instance] of batch.entries()) {
        if (inn) {
          azaleas(instance.matrix, stands, field);
          footing(granite, instance.matrix, field);
        }
        mesh.setMatrixAt(i, instance.matrix);
        mesh.setColorAt(i, instance.tint);
      }
      scene.add(mesh);
      resources.push(mesh);
    }
  }
  if (surveyed) attach(scene, resources, 'granite foundations', granite.geometry(), stone);
  return (night: number) => {
    lantern.color.setScalar(0.065 + night * 1.29);
  };
}
